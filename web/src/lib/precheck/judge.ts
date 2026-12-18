/**
 * The judge step in the browser, with the user's own Anthropic API key. Same prompt, batching, verify,
 * re-judge, second look and severity rules as the Python pipeline (precheck/agent/graph.py); same model
 * the recorded runs use.
 *
 * The order follows the core's graph: every batch is judged; the quotes are verified; a batch where more
 * than a third of the claims lost a quote is judged once more; then claims judged unsupported or needing
 * another reference get a second look, with the passages a clause by clause search of the label adds.
 *
 * The key is passed in from React state for these requests only. It is never written to storage,
 * cookies, logs or URLs. The SDK's dangerouslyAllowBrowser option sends the
 * anthropic-dangerous-direct-browser-access header that browser calls need.
 */
import type { Finding, Label, Passage, Piece } from "../data/types";
import { JUDGE, PROMPTS } from "./generated/python";
import {
  JUDGE_MAX_TOKENS,
  JUDGE_MODEL,
  JUDGE_SYSTEM,
  assembleFinding,
  batches,
  buildBatch,
  composePrompt,
  normalizeJudgments,
  parseJsonText,
  rejudgeNote,
  verifyJudgment,
  type ClaimContext,
  type Judgment,
  type VerifiedQuote,
} from "./judgePrompt";
import { LabelIndex } from "./labelIndex";

/** Claude Haiku 5.5 list prices per million tokens (prompts up to 100K tokens). */
const PRICE_IN = 0.1;
const PRICE_OUT = 0.5;
/** The browser judges at most this many batches on the first pass. */
export const MAX_JUDGE_BATCHES = 3;
/** Model calls per check in the browser, re-judges and the second look included (the core allows 12 per piece). */
export const MAX_JUDGE_CALLS = 8;

export interface JudgeRun {
  findings: Finding[];
  /** quotes the verify step dropped, as "c3 cited P2: ..." */
  dropped: string[];
  calls: number;
  /** batches judged once more because too many quotes failed */
  rejudged: number;
  /** claims given a second look with more passages */
  lookedAgain: number;
  inputTokens: number;
  outputTokens: number;
  costUsd: number;
  skippedClaims: number;
}

export class JudgeError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "JudgeError";
  }
}

type JudgeLabel = Pick<Label, "setid" | "version" | "brand" | "generic" | "sections" | "passages">;

interface MessageParams {
  model: string;
  max_tokens: number;
  system: string;
  messages: { role: "user"; content: string }[];
}

interface MessageResult {
  content: { type: string; text?: string }[];
  stop_reason: string | null;
  usage: { input_tokens: number; output_tokens: number };
}

/** The part of the Anthropic client the judge uses; tests pass a stand in. */
export interface JudgeClient {
  messages: { create(params: MessageParams): Promise<MessageResult> };
}

export async function runJudge(
  apiKey: string,
  label: JudgeLabel,
  piece: Pick<Piece, "text">,
  contexts: ClaimContext[],
  onProgress?: (text: string) => void,
  client?: JudgeClient,
): Promise<JudgeRun> {
  let api = client;
  let describe = (err: unknown) => (err as Error)?.message ?? "Unknown error.";
  if (!api) {
    const key = apiKey.trim();
    if (!key) throw new JudgeError("Paste an Anthropic API key first.");
    const { default: Anthropic } = await import("@anthropic-ai/sdk");
    api = new Anthropic({ apiKey: key, dangerouslyAllowBrowser: true, maxRetries: 2 }) as unknown as JudgeClient;
    describe = (err) => describeApiError(err, Anthropic);
  }

  const passages = new Map<string, Passage>(label.passages.map((p) => [p.id, p]));
  const titles = new Map(label.sections.map((s) => [s.id, s.title]));
  // own copies: the second look adds passages to a claim's context for this run only
  const own = contexts.map((c) => ({ ...c, more: [] as string[] }));
  const byId = new Map(own.map((c) => [c.claim.id, c]));
  let groups = batches(own)
    .slice(0, MAX_JUDGE_BATCHES)
    .map((g) => g.map((c) => c.claim.id));
  const judgedIds = new Set(groups.flat());
  const run: JudgeRun = {
    findings: [],
    dropped: [],
    calls: 0,
    rejudged: 0,
    lookedAgain: 0,
    inputTokens: 0,
    outputTokens: 0,
    costUsd: 0,
    skippedClaims: own.length - judgedIds.size,
  };
  const judgments = new Map<string, Judgment>();
  const handles = new Map<string, Record<string, string>>();

  /** One judge call for a group; its judgments and handles replace earlier ones. */
  const judgeGroup = async (ids: string[], note: string, later: boolean) => {
    const group = ids.map((id) => byId.get(id) as ClaimContext);
    const batch = buildBatch(label, piece, group, passages, titles, note);
    let message: MessageResult;
    try {
      message = await (api as JudgeClient).messages.create({
        model: JUDGE_MODEL,
        max_tokens: JUDGE_MAX_TOKENS,
        system: JUDGE_SYSTEM,
        messages: [{ role: "user", content: composePrompt(batch.prompt) }],
      });
    } catch (err) {
      if (later) return; // keep the first judgment, as the core does
      throw new JudgeError(describe(err));
    }
    run.calls += 1;
    run.inputTokens += message.usage.input_tokens;
    run.outputTokens += message.usage.output_tokens;
    if (message.stop_reason === "refusal") throw new JudgeError("The model declined this request. Try different copy.");
    if (message.stop_reason === "max_tokens") throw new JudgeError("The answer was cut off before it finished. Try fewer claims.");
    const text = message.content.map((b) => (b.type === "text" ? (b.text ?? "") : "")).join("");
    let data: unknown;
    try {
      data = parseJsonText(text);
    } catch {
      if (later) return;
      throw new JudgeError("The model answered without the JSON the check needs.");
    }
    const { judgments: got } = normalizeJudgments(data, ids);
    for (const [cid, j] of got) {
      judgments.set(cid, j);
      handles.set(cid, batch.handles);
    }
  };

  /** The verify step over every group: verified quotes per claim, failures per group. */
  const verify = () => {
    const kept = new Map<string, VerifiedQuote[]>();
    const failures = new Map<number, string[]>();
    const failedClaims = new Map<number, number>();
    groups.forEach((ids, i) => {
      for (const cid of ids) {
        const j = judgments.get(cid);
        if (!j) continue;
        const v = verifyJudgment(j, handles.get(cid) ?? {}, passages);
        kept.set(cid, v.kept);
        if (v.failed.length) {
          failures.set(i, [...(failures.get(i) ?? []), ...v.failed]);
          failedClaims.set(i, (failedClaims.get(i) ?? 0) + 1);
        }
      }
    });
    return { kept, failures, failedClaims };
  };

  const room = () => MAX_JUDGE_CALLS - run.calls;

  // first pass
  for (const [i, ids] of groups.entries()) {
    onProgress?.(`Judging claims, batch ${i + 1} of ${groups.length}`);
    await judgeGroup(ids, "", false);
  }
  let checked = verify();

  // re-judge, once, the batches where more than a third of the claims lost a quote
  const rejudge = groups
    .map((ids, i) => i)
    .filter((i) => (checked.failedClaims.get(i) ?? 0) / groups[i].length > JUDGE.REJUDGE_SHARE)
    .slice(0, Math.max(0, room()));
  for (const i of rejudge) {
    onProgress?.(`Some quotes were not in the label; judging batch ${i + 1} again`);
    await judgeGroup(groups[i], rejudgeNote(checked.failures.get(i) ?? []), true);
    run.rejudged += 1;
  }
  if (rejudge.length) checked = verify();

  // a second look for claims judged unsupported or needing another reference, when a clause by clause
  // search of the label finds passages the judge was not shown
  if (room() > 0) {
    const index = new LabelIndex(label);
    const lookAgain = new Set<string>(JUDGE.LOOK_AGAIN);
    const research: string[] = [];
    for (const cid of new Set(groups.flat())) {
      const j = judgments.get(cid);
      if (!j || !lookAgain.has(j.verdict)) continue;
      const cc = byId.get(cid) as ClaimContext;
      const shown = [...cc.hits.map((h) => h.passage.id), ...cc.related.slice(0, JUDGE.MAX_RELATED), ...cc.context];
      cc.more = index.searchClauses(cc.claim.text, shown).map((h) => h.passage.id);
      if (cc.more.length) research.push(cid);
    }
    const chosen = research.slice(0, room() * JUDGE.BATCH_SIZE);
    const again = batches(chosen);
    for (const [n, ids] of again.entries()) {
      onProgress?.(`Second look in the label, batch ${n + 1} of ${again.length}`);
      groups = [...groups, ids];
      await judgeGroup(ids, PROMPTS.LOOK_AGAIN_NOTE, true);
    }
    run.lookedAgain = chosen.length;
    if (again.length) checked = verify();
  }

  run.dropped = [...new Set([...checked.failures.values()].flat())];
  const anchor = (pid: string) => `${label.setid}:v${label.version}:${pid}`;
  let n = 0;
  for (const ctx of own) {
    const j = judgments.get(ctx.claim.id);
    if (!j) continue;
    n += 1;
    run.findings.push(assembleFinding(`f${n}`, ctx, j, checked.kept.get(ctx.claim.id) ?? [], anchor, titles, passages));
  }
  run.costUsd = (run.inputTokens * PRICE_IN + run.outputTokens * PRICE_OUT) / 1_000_000;
  return run;
}

type AnthropicModule = typeof import("@anthropic-ai/sdk").default;

function describeApiError(err: unknown, Anthropic: AnthropicModule): string {
  if (err instanceof Anthropic.AuthenticationError) return "The API key was not accepted. Check it and try again.";
  if (err instanceof Anthropic.PermissionDeniedError) return "This API key does not have access to the model.";
  if (err instanceof Anthropic.RateLimitError) return "Rate limited by the API. Wait a moment and try again.";
  if (err instanceof Anthropic.BadRequestError) return `The API rejected the request: ${err.message}`;
  if (err instanceof Anthropic.APIConnectionError) return "Could not reach api.anthropic.com from this browser.";
  if (err instanceof Anthropic.APIError) return `The API returned an error (${String(err.status ?? "unknown")}).`;
  return (err as Error)?.message ?? "Unknown error.";
}
