/**
 * The judge step's prompt and the rules applied to its answer, ported from precheck/agent/judge.py,
 * verify.py and graph.py. The prompt text itself (JUDGE_SYSTEM, JUDGE_PROMPT, JUDGE_SCHEMA, the JSON
 * instruction) is GENERATED from precheck/agent/prompts.py into generated/python.ts, never copied by
 * hand. A test renders the golden batch from Python and compares byte for byte.
 */
import type { Category, Claim, Finding, Label, Link, Measurement, Passage, Piece, Severity, Verdict } from "../data/types";
import { CATEGORIES } from "../data/types";
import { JUDGE, PROMPTS } from "./generated/python";
import type { Hit } from "./labelIndex";
import { CATEGORY_HINTS } from "./measures";
import { boxedWarningText, indicationText } from "./spl";
import { findVerbatim, normalizeWs } from "./text";

export const JUDGE_MODEL = "claude-haiku-5-5";
export const JUDGE_SYSTEM: string = PROMPTS.JUDGE_SYSTEM;
export const JUDGE_SCHEMA: string = PROMPTS.JUDGE_SCHEMA;
/** max_tokens the core uses for a judge call (precheck/agent/graph.py). */
export const JUDGE_MAX_TOKENS = 12000;

export interface ClaimContext {
  claim: Claim;
  hits: Hit[];
  measurements: Measurement[];
  /** extra passage ids the checks pointed to (figure anchors, then label time points) */
  related: string[];
  /** lead paragraphs of the linked passages' sections */
  context: string[];
  /** passages found on a second look, clause by clause */
  more: string[];
}

export interface Batch {
  claims: ClaimContext[];
  handles: Record<string, string>;
  prompt: string;
}

type PromptLabel = Pick<Label, "brand" | "generic" | "sections" | "passages">;

function format(template: string, fields: Record<string, string>): string {
  return template.replace(/\{(\w+)\}/g, (m, name: string) => (name in fields ? fields[name] : m));
}

function nearby(piece: Pick<Piece, "text">, claim: Claim): [string, string] {
  if (claim.start < 0) return ["", ""];
  const before = normalizeWs(piece.text.slice(Math.max(0, claim.start - JUDGE.CONTEXT_CHARS), claim.start));
  const after = normalizeWs(piece.text.slice(claim.end, claim.end + JUDGE.CONTEXT_CHARS));
  return [before, after];
}

export function batches<T>(items: T[], size: number = JUDGE.BATCH_SIZE): T[][] {
  const out: T[][] = [];
  for (let i = 0; i < items.length; i += size) out.push(items.slice(i, i + size));
  return out;
}

/** Port of build_batch: passage handles P1, P2 ... in order of first use, then the formatted prompt. */
export function buildBatch(
  label: PromptLabel,
  piece: Pick<Piece, "text">,
  contexts: ClaimContext[],
  passages: Map<string, Passage>,
  titles: Map<string, string>,
  note = "",
): Batch {
  const handles: Record<string, string> = {};
  const byPassage = new Map<string, string>();
  const claimLines: string[] = [];
  for (const ctx of contexts) {
    const ids = [...ctx.hits.map((h) => h.passage.id), ...ctx.related.slice(0, JUDGE.MAX_RELATED), ...ctx.context, ...ctx.more];
    const mine: string[] = [];
    for (const pid of [...new Set(ids)]) {
      if (!passages.has(pid)) continue;
      if (!byPassage.has(pid)) {
        const handle = `P${Object.keys(handles).length + 1}`;
        handles[handle] = pid;
        byPassage.set(pid, handle);
      }
      mine.push(byPassage.get(pid) as string);
    }
    const [before, after] = nearby(piece, ctx.claim);
    const page = ctx.claim.page !== null && ctx.claim.page !== undefined ? `, page ${ctx.claim.page + 1}` : "";
    const lines = [`Claim ${ctx.claim.id} (${ctx.claim.kind}${page}): "${ctx.claim.text}"`];
    if (before || after) lines.push(`  Nearby text: "...${before}" [CLAIM] "${after}..."`);
    if (ctx.measurements.length) {
      lines.push("  Measurements:");
      for (const m of ctx.measurements) lines.push(`   - ${m.check} (${m.status}): ${m.detail}`);
    }
    lines.push(`  Passages to consider: ${mine.length ? mine.join(", ") : "none retrieved"}`);
    claimLines.push(lines.join("\n"));
  }
  const passageLines = Object.entries(handles).map(([handle, pid]) => {
    const p = passages.get(pid) as Passage;
    let text = p.text;
    if (text.length > JUDGE.PASSAGE_DISPLAY_CHARS) text = `${text.slice(0, JUDGE.PASSAGE_DISPLAY_CHARS)} [...]`;
    return `[${handle}] (${titles.get(p.section_id) ?? ""}) ${text}`;
  });
  let prompt = format(PROMPTS.JUDGE_PROMPT, {
    brand: label.brand,
    generic: label.generic || "generic name not listed",
    indication: indicationText(label) || "Not found in the label.",
    boxed_warning: boxedWarningText(label) || "None.",
    passages: passageLines.join("\n\n") || "None retrieved.",
    claims: claimLines.join("\n\n"),
  });
  if (note) prompt = `${prompt}\n\n${note}`;
  return { claims: contexts, handles, prompt };
}

/** compose_prompt from precheck/llm/base.py: the prompt plus the JSON shape instruction. */
export function composePrompt(prompt: string, schema: string = JUDGE_SCHEMA): string {
  return `${PROMPTS.COMPOSE.before}${prompt}${PROMPTS.COMPOSE.between}${schema}${PROMPTS.COMPOSE.after}`;
}

export function rejudgeNote(failures: string[]): string {
  return format(PROMPTS.REJUDGE_NOTE, { failures: failures.join("; ") });
}

/** End of the JSON value starting at `start` (string aware), or -1. */
function jsonEnd(text: string, start: number): number {
  const stack: string[] = [];
  let inString = false;
  for (let i = start; i < text.length; i++) {
    const c = text[i];
    if (inString) {
      if (c === "\\") i++;
      else if (c === '"') inString = false;
      continue;
    }
    if (c === '"') inString = true;
    else if (c === "{" || c === "[") stack.push(c === "{" ? "}" : "]");
    else if (c === "}" || c === "]") {
      if (stack.pop() !== c) return -1;
      if (stack.length === 0) return i + 1;
    }
  }
  return -1;
}

/** parse_json_text: the first JSON object or array in a reply, code fences and prose ignored. */
export function parseJsonText(text: string): unknown {
  const candidates = [...text.matchAll(/```(?:json)?\s*([\s\S]*?)```/g)].map((m) => m[1]);
  candidates.push(text);
  for (const candidate of candidates) {
    for (let start = 0; start < candidate.length; start++) {
      const c = candidate[start];
      if (c !== "{" && c !== "[") continue;
      const end = jsonEnd(candidate, start);
      if (end < 0) continue;
      try {
        const value = JSON.parse(candidate.slice(start, end));
        if (value && typeof value === "object") return value;
      } catch {
        // keep looking
      }
    }
  }
  throw new Error("The model did not return JSON.");
}

export type JudgeVerdict = "supported" | "overstated" | "unsupported" | "needs_other_reference" | "not_assessed";

export interface Judgment {
  claim_id: string;
  verdict: JudgeVerdict;
  /** the judge's severity per the rubric (null when it gave none) */
  severity: Severity | null;
  categories: Category[];
  evidence: { passage: string; quote: string }[];
  message: string;
  suggestion: string | null;
}

const VERDICTS = new Set(["supported", "overstated", "unsupported", "needs_other_reference", "not_assessed"]);
const CATEGORY_SET = new Set<string>(CATEGORIES);

/** The Judgment model's validators: normalized verdicts and categories, "null" suggestions dropped. */
export function normalizeJudgments(data: unknown, wanted: string[]): { judgments: Map<string, Judgment>; missing: string[] } {
  const list = Array.isArray(data) ? data : ((data as { judgments?: unknown[] })?.judgments ?? []);
  const judgments = new Map<string, Judgment>();
  for (const raw of list as Record<string, unknown>[]) {
    if (!raw || typeof raw !== "object") continue;
    const verdict = String(raw.verdict ?? "").trim().toLowerCase().replace(/[\s-]+/g, "_");
    if (!VERDICTS.has(verdict) || typeof raw.claim_id !== "string") continue;
    const categories = Array.isArray(raw.categories)
      ? [...new Set(raw.categories.map((c) => String(c).trim().toUpperCase()))].filter((c): c is Category => CATEGORY_SET.has(c))
      : [];
    const evidence = Array.isArray(raw.evidence)
      ? (raw.evidence as Record<string, unknown>[])
          .filter((e) => e && typeof e.passage === "string" && typeof e.quote === "string")
          .map((e) => ({ passage: e.passage as string, quote: e.quote as string }))
      : [];
    const s = typeof raw.suggestion === "string" ? raw.suggestion : null;
    const suggestion = s && !["", "null", "none", "n/a"].includes(s.trim().toLowerCase()) ? s : null;
    const sev = typeof raw.severity === "string" ? raw.severity.trim().toLowerCase().replace(/[\s-]+/g, "_") : "";
    const severity = sev === "must_fix" || sev === "review" || sev === "pass" ? (sev as Severity) : null;
    judgments.set(raw.claim_id, {
      claim_id: raw.claim_id,
      verdict: verdict as JudgeVerdict,
      severity,
      categories,
      evidence,
      message: String(raw.message ?? ""),
      suggestion,
    });
  }
  return { judgments, missing: wanted.filter((id) => !judgments.has(id)) };
}

export interface VerifiedQuote {
  passageId: string;
  quote: string;
}

/** verify.py: keep quotes found verbatim (after folding) in the cited passage, as the passage's own text. */
export function verifyJudgment(
  judgment: Judgment,
  handles: Record<string, string>,
  passages: Map<string, Passage>,
): { kept: VerifiedQuote[]; failed: string[] } {
  const kept: VerifiedQuote[] = [];
  const failed: string[] = [];
  for (const ev of judgment.evidence) {
    const pid = handles[ev.passage.trim()] ?? ev.passage.trim();
    const passage = passages.get(pid);
    const stripped = ev.quote.trim().replace(/^"+|"+$/g, "").trim();
    const span = passage && stripped.length >= JUDGE.MIN_QUOTE_CHARS ? findVerbatim(passage.text, stripped) : null;
    if (!passage || !span) {
      failed.push(`${judgment.claim_id} cited ${ev.passage}: "${ev.quote.slice(0, 80)}"`);
      continue;
    }
    const quote = passage.text.slice(span[0], span[1]);
    if (kept.every((k) => k.passageId !== pid || k.quote !== quote)) kept.push({ passageId: pid, quote });
  }
  return { kept, failed };
}

/**
 * graph._verdict_and_severity: the severity rubric within the evidence rules. Supported is pass, and becomes
 * unsupported for review without a verbatim quote. Overstated or unsupported takes the judge's severity
 * (must fix when it gave none), but never must fix without verified evidence. Anything else is review.
 */
export function verdictAndSeverity(judgment: Judgment, hasEvidence: boolean): [Verdict, Severity, string] {
  if (judgment.verdict === "supported") {
    if (hasEvidence) return ["supported", "pass", judgment.message];
    return [
      "unsupported",
      "review",
      "Judged supported, but no cited label text could be verified verbatim; treat as unsupported until a reviewer confirms the support.",
    ];
  }
  if (judgment.verdict === "overstated" || judgment.verdict === "unsupported") {
    const severity: Severity = judgment.severity === "review" || judgment.severity === "pass" ? "review" : "must_fix";
    return [judgment.verdict, hasEvidence ? severity : "review", judgment.message];
  }
  return [judgment.verdict, "review", judgment.message];
}

/** graph.assemble for one claim: verdict, severity, categories, cited evidence then retrieval links. */
export function assembleFinding(
  id: string,
  ctx: ClaimContext,
  judgment: Judgment,
  kept: VerifiedQuote[],
  anchor: (passageId: string) => string,
  titles: Map<string, string>,
  passages: Map<string, Passage>,
): Finding {
  const [verdict, severity, message] = verdictAndSeverity(judgment, kept.length > 0);
  const scores = new Map(ctx.hits.map((h) => [h.passage.id, h.score]));
  const link = (pid: string, rank: number, score: number, q: string | null): Link => {
    const p = passages.get(pid) as Passage;
    return { anchor: anchor(pid), passage_id: pid, section_id: p.section_id, section_title: titles.get(p.section_id) ?? "", rank, score, quote: q };
  };
  const evidence = kept.map((v, i) => link(v.passageId, i + 1, scores.get(v.passageId) ?? 0, v.quote));
  const cited = new Set(kept.map((v) => v.passageId));
  const extra = ctx.hits.filter((h) => !cited.has(h.passage.id)).slice(0, JUDGE.RETRIEVAL_LINKS);
  extra.forEach((h, k) => evidence.push(link(h.passage.id, kept.length + k + 1, h.score, null)));
  let categories: Category[] = verdict === "supported" ? [] : [...judgment.categories];
  if (verdict !== "supported" && verdict !== "not_assessed" && categories.length === 0) {
    const hinted = [...new Set(ctx.measurements.filter((m) => m.status === "flag").map((m) => CATEGORY_HINTS[m.check]))].filter(
      (c): c is Category => CATEGORY_SET.has(c),
    );
    categories = hinted.length ? hinted : ["OTHER"];
  }
  return {
    id,
    claim_id: ctx.claim.id,
    verdict,
    categories,
    severity,
    message: message.trim(),
    measurements: ctx.measurements,
    evidence,
    omitted: [],
    suggestion: verdict !== "supported" ? judgment.suggestion : null,
  };
}
