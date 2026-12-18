import { describe, expect, it } from "vitest";
import type { Passage } from "../data/types";
import { verdictAndSeverity, verifyJudgment, type Judgment } from "./judgePrompt";
import { claimsFromOffsets, extractRules, pieceFromText, sentences } from "./rules";
import { containsVerbatim, findVerbatim, fold } from "./text";

describe("fold and verbatim checks (port of precheck/text.py)", () => {
  it("maps quotes and dashes, drops marks, collapses space and case", () => {
    expect(fold("  Niktimvo™ “fast”\n and  lasting – responses ")).toBe('niktimvo "fast" and lasting - responses');
  });

  it("finds a quote in a passage despite typography differences", () => {
    const passage = "Infusion‑related reactions occurred in 18% of patients who received NIKTIMVO";
    expect(containsVerbatim(passage, "infusion-related reactions occurred in 18%")).toBe(true);
    expect(containsVerbatim(passage, "occurred in 81%")).toBe(false);
    const span = findVerbatim(passage, "related reactions OCCURRED");
    expect(span && passage.slice(span[0], span[1])).toBe("related reactions occurred");
  });
});

describe("verify step and severity rules (ports of verify.py and graph.py)", () => {
  const passage: Passage = {
    id: "s14#p1",
    section_id: "s14",
    kind: "paragraph",
    text: "The median time to first response was 1.5 months (range, 0.9 to 5.1 months).",
    ordinal: 1,
  };
  const passages = new Map([[passage.id, passage]]);
  const handles = { P1: passage.id };
  const judgment = (over: Partial<Judgment>): Judgment => ({
    claim_id: "c1",
    verdict: "overstated",
    severity: null,
    categories: ["EFF"],
    evidence: [],
    message: "m",
    suggestion: null,
    ...over,
  });

  it("keeps a quote found verbatim, as the passage's own text", () => {
    const out = verifyJudgment(judgment({ evidence: [{ passage: "P1", quote: "first RESPONSE was 1.5 months" }] }), handles, passages);
    expect(out.kept).toEqual([{ passageId: passage.id, quote: "first response was 1.5 months" }]);
    expect(out.failed).toEqual([]);
  });

  it("drops quotes that are not in the cited passage, too short, or cite an unknown handle", () => {
    const out = verifyJudgment(
      judgment({
        evidence: [
          { passage: "P1", quote: "2 weeks" },
          { passage: "P1", quote: "1.5" },
          { passage: "P9", quote: "1.5 months" },
        ],
      }),
      handles,
      passages,
    );
    expect(out.kept).toEqual([]);
    expect(out.failed).toHaveLength(3);
    expect(out.failed[0].startsWith("c1 cited P1")).toBe(true);
  });

  it("applies the evidence rules for verdict and severity", () => {
    expect(verdictAndSeverity(judgment({ verdict: "supported" }), true).slice(0, 2)).toEqual(["supported", "pass"]);
    expect(verdictAndSeverity(judgment({ verdict: "supported" }), false).slice(0, 2)).toEqual(["unsupported", "review"]);
    expect(verdictAndSeverity(judgment({ verdict: "overstated" }), true).slice(0, 2)).toEqual(["overstated", "must_fix"]);
    expect(verdictAndSeverity(judgment({ verdict: "unsupported" }), false).slice(0, 2)).toEqual(["unsupported", "review"]);
    expect(verdictAndSeverity(judgment({ verdict: "needs_other_reference" }), true).slice(0, 2)).toEqual(["needs_other_reference", "review"]);
    // the judge's severity per the rubric, within the evidence rules
    expect(verdictAndSeverity(judgment({ verdict: "overstated", severity: "review" }), true).slice(0, 2)).toEqual(["overstated", "review"]);
    expect(verdictAndSeverity(judgment({ verdict: "unsupported", severity: "must_fix" }), false).slice(0, 2)).toEqual(["unsupported", "review"]);
  });
});

describe("rules mode extraction (port of precheck/agent/extract.py)", () => {
  it("makes one block per line, with offsets into the joined text", () => {
    const piece = pieceFromText("Most people achieved a response.\n\n  75% of people (59 out of 79) responded.  ");
    expect(piece.text).toBe("Most people achieved a response.\n75% of people (59 out of 79) responded.");
    for (const [bid, s, e] of piece.block_spans) expect(piece.text.slice(s, e)).toBe(piece.blocks.find((b) => b.id === bid)?.text);
    for (const [s, e] of sentences(piece)) expect(e).toBeGreaterThan(s);
  });

  it("keeps claim like sentences with their kind and box", () => {
    const piece = pieceFromText("Is it right for me?\nSee support\nNiktimvo is the FIRST and ONLY treatment for chronic GVHD.");
    const claims = claimsFromOffsets(piece, extractRules(piece));
    expect(claims.map((c) => [c.text, c.kind])).toEqual([["Niktimvo is the FIRST and ONLY treatment for chronic GVHD.", "comparative"]]);
    expect(claims[0].page).toBe(0);
    expect(claims[0].bbox).not.toBeNull();
    expect(piece.text.slice(claims[0].start, claims[0].end)).toBe(claims[0].text);
  });
});
