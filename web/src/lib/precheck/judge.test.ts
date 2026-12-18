/**
 * The browser judge's flow against a stand in for the Anthropic client: first pass, verify, re-judge when
 * quotes fail, second look for claims the label seemed not to support, and the severity rubric.
 */
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import type { Label } from "../data/types";
import { runLocalCheck } from "./check";
import { PROMPTS } from "./generated/python";
import { runJudge, type JudgeClient } from "./judge";

const CASE = path.resolve(process.cwd(), "public", "data", "cases", "2026-04-22_NIKTIMVO_192125.json");
const caseFile = existsSync(CASE) ? (JSON.parse(readFileSync(CASE, "utf8")) as { label: { setid: string; version: number } | null }) : null;
const labelPath = caseFile?.label
  ? path.resolve(process.cwd(), "public", "data", "labels", `${caseFile.label.setid}-v${caseFile.label.version}.json`)
  : "";
const label: Label | null = labelPath && existsSync(labelPath) ? (JSON.parse(readFileSync(labelPath, "utf8")) as Label) : null;

const COPY = [
  "Most people achieved a response with Niktimvo, and responses lasted, with side effects such as infections, fatigue and nausea.",
  "75% of people (59 out of 79) experienced a response.",
].join("\n");

interface Reply {
  verdict: string;
  severity?: string;
  quote: "good" | "bad" | "none";
}

/** A fake client: reads the claim ids and passages from the prompt and answers with `decide`. */
function fakeClient(decide: (prompt: string, call: number) => Reply) {
  const prompts: string[] = [];
  const client: JudgeClient = {
    messages: {
      async create(params) {
        const prompt = params.messages[0].content;
        prompts.push(prompt);
        const ids = [...prompt.matchAll(/^Claim (c\d+) \(/gm)].map((m) => m[1]);
        const passages = [...prompt.matchAll(/^\[(P\d+)\] \(.*?\) (.+)$/gm)].map((m) => ({ handle: m[1], text: m[2] }));
        const judgments = ids.map((id) => {
          const r = decide(prompt, prompts.length);
          const p = passages[0];
          const evidence =
            r.quote === "good" ? [{ passage: p.handle, quote: p.text.slice(0, 40) }] : r.quote === "bad" ? [{ passage: p.handle, quote: "text that is nowhere in the label at all" }] : [];
          return { claim_id: id, verdict: r.verdict, severity: r.severity, categories: ["EFF"], evidence, message: "m", suggestion: null };
        });
        return {
          content: [{ type: "text", text: JSON.stringify({ judgments }) }],
          stop_reason: "end_turn",
          usage: { input_tokens: 1000, output_tokens: 100 },
        };
      },
    },
  };
  return { client, prompts };
}

describe.skipIf(!label)("browser judge flow", () => {
  const check = runLocalCheck(COPY, label as Label);

  it("finds the claims and the clause search finds passages the judge was not shown", () => {
    expect(check.contexts.length).toBe(2);
  });

  it("gives claims judged as needing another reference a second look, and keeps the judge's severity", async () => {
    const { client, prompts } = fakeClient((prompt) =>
      prompt.includes(PROMPTS.LOOK_AGAIN_NOTE) ? { verdict: "overstated", severity: "review", quote: "good" } : { verdict: "needs_other_reference", quote: "none" },
    );
    const run = await runJudge("", label as Label, check.piece, check.contexts, undefined, client);
    expect(run.lookedAgain).toBeGreaterThan(0);
    expect(prompts.filter((p) => p.includes(PROMPTS.LOOK_AGAIN_NOTE)).length).toBe(1);
    expect(run.calls).toBe(2);
    const looked = run.findings.filter((f) => f.verdict === "overstated");
    expect(looked.length).toBe(run.lookedAgain);
    for (const f of looked) {
      expect(f.severity).toBe("review"); // the judge said review, and the quote is verbatim
      expect(f.evidence[0].quote).toBeTruthy();
    }
    // the first pass did not see the passages the second look added
    expect(check.contexts.every((c) => c.more.length === 0)).toBe(true);
  });

  it("judges a batch again when more than a third of its quotes are not in the label", async () => {
    const { client, prompts } = fakeClient((prompt) =>
      prompt.includes("were not found verbatim") ? { verdict: "overstated", quote: "good" } : { verdict: "overstated", quote: "bad" },
    );
    const run = await runJudge("", label as Label, check.piece, check.contexts, undefined, client);
    expect(run.rejudged).toBe(1);
    expect(prompts.length).toBe(2);
    expect(run.dropped).toEqual([]);
    // overstated with a verbatim quote and no severity from the judge is must fix
    expect(run.findings.map((f) => f.severity)).toEqual(["must_fix", "must_fix"]);
  });

  it("never makes a finding must fix without a verbatim quote", async () => {
    const { client } = fakeClient(() => ({ verdict: "unsupported", severity: "must_fix", quote: "none" }));
    const run = await runJudge("", label as Label, check.piece, check.contexts, undefined, client);
    for (const f of run.findings) {
      if (f.verdict === "unsupported" && !f.evidence.some((l) => l.quote)) expect(f.severity).toBe("review");
    }
  });
});
