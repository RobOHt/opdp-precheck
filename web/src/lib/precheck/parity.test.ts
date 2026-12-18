/**
 * Parity with the Python core: scripts/export_data.py builds web/public/data/parity.json with
 * precheck.parity.build_parity from the core as it is at export time (data/parity/parity.json, written by
 * `python -m precheck parity`, is the fallback). Every case must match exactly: tokens, BM25 scores to
 * 6 decimals, search hits, rank fusion, lexicons, and each measurement's check, status, detail text and
 * related passages.
 */
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import type { Label } from "../data/types";
import { BM25 } from "./bm25";
import { claimContext } from "./check";
import { reciprocalRankFusion } from "./fusion";
import { GOLDEN_JUDGE_PROMPT, JUDGE, LEXICONS, TOKENIZER } from "./generated/python";
import { buildBatch, composePrompt, type ClaimContext } from "./judgePrompt";
import { LabelIndex, round6 } from "./labelIndex";
import { labelFacts, runMeasurements } from "./measures";
import { claimsFromOffsets, extractRules, pieceFromText } from "./rules";
import { tokenize } from "./tokenize";

const CANDIDATES = [
  path.resolve(process.cwd(), "public", "data", "parity.json"),
  path.resolve(process.cwd(), "..", "data", "parity", "parity.json"),
];
const file = CANDIDATES.find((p) => existsSync(p));

interface ParityFile {
  version: number;
  tokenizer: { pattern: string; stopwords: string[]; cases: { input: string; tokens: string[] }[] };
  bm25: { k1: number; b: number; docs: string[]; queries: { query: string; tokens: string[]; scores: number[] }[] };
  label: Label;
  search: { query: string; query_tokens: string[]; hits: { passage_id: string; score: number; rank: number }[] }[];
  rrf: { k: number; rankings: string[][]; fused: [string, number][] };
  lexicons: Record<string, string[]>;
  measurements: {
    claim: string;
    passage_ids: string[];
    measurements: { check: string; status: string; detail: string }[];
    related: string[];
  }[];
}

const parity: ParityFile | null = file ? (JSON.parse(readFileSync(file, "utf8")) as ParityFile) : null;

describe.skipIf(!parity)(`parity with the Python core (${file ?? "no parity file"})`, () => {
  const p = parity as ParityFile;

  it("uses the same tokenizer settings", () => {
    expect([...TOKENIZER.STOPWORDS].sort()).toEqual([...p.tokenizer.stopwords].sort());
    expect(TOKENIZER.TOKEN_PATTERN).toBe(p.tokenizer.pattern);
  });

  it("tokenizes every case identically", () => {
    for (const c of p.tokenizer.cases) expect(tokenize(c.input), c.input).toEqual(c.tokens);
  });

  it("scores BM25 to 6 decimals", () => {
    const bm = new BM25(p.bm25.docs.map((d) => tokenize(d)), { k1: p.bm25.k1, b: p.bm25.b });
    for (const q of p.bm25.queries) {
      expect(tokenize(q.query)).toEqual(q.tokens);
      expect(bm.scores(q.tokens).map(round6), q.query).toEqual(q.scores);
    }
  });

  it("searches the fixture label identically", () => {
    const index = new LabelIndex(p.label);
    for (const s of p.search) {
      expect(index.queryTokens(s.query), s.query).toEqual(s.query_tokens);
      expect(
        index.search(s.query, 3).map((h) => ({ passage_id: h.passage.id, score: h.score, rank: h.rank })),
        s.query,
      ).toEqual(s.hits);
    }
  });

  it("fuses rankings identically", () => {
    expect(reciprocalRankFusion(p.rrf.rankings, p.rrf.k).map(([item, score]) => [item, round6(score)])).toEqual(p.rrf.fused);
  });

  it("generated the same lexicons", () => {
    expect(LEXICONS.EXCLUSIVITY).toEqual(p.lexicons.exclusivity);
    expect(LEXICONS.SUPERLATIVES).toEqual(p.lexicons.superlatives);
    expect(LEXICONS.COMPARATIVE).toEqual(p.lexicons.comparative);
  });

  it("runs every measurement check identically (check, status, detail, related)", () => {
    const index = new LabelIndex(p.label);
    const facts = labelFacts(p.label);
    for (const m of p.measurements) {
      const hits = index.search(m.claim, 5);
      expect(hits.map((h) => h.passage.id), m.claim).toEqual(m.passage_ids);
      const ctx = { passages: hits.map((h) => h.passage.text), passageIds: hits.map((h) => h.passage.id), label: facts, related: [] as string[] };
      expect(runMeasurements(m.claim, ctx), m.claim).toEqual(m.measurements);
      expect(ctx.related, m.claim).toEqual(m.related);
    }
  });
});

/** The parts of a claim context the core writes out (gen_from_python.context_json). */
interface ContextJson {
  claim_id: string;
  hits: [string, number, number][];
  measurements: { check: string; status: string; detail: string }[];
  related: string[];
  context: string[];
  /** the second look's clause search, excluding what the judge was shown */
  clauses: string[];
}

function contextJson(c: ClaimContext, index: LabelIndex): ContextJson {
  const shown = [...c.hits.map((h) => h.passage.id), ...c.related.slice(0, JUDGE.MAX_RELATED), ...c.context];
  return {
    claim_id: c.claim.id,
    hits: c.hits.map((h) => [h.passage.id, h.score, h.rank]),
    measurements: c.measurements.map((m) => ({ check: m.check, status: m.status, detail: m.detail })),
    related: c.related,
    context: c.context,
    clauses: index.searchClauses(c.claim.text, shown).map((h) => h.passage.id),
  };
}

describe.skipIf(!parity)("judge prompt generated from precheck/agent/prompts.py", () => {
  it("builds the core's claim contexts and renders the golden batch byte for byte", () => {
    const label = (parity as ParityFile).label;
    const g = GOLDEN_JUDGE_PROMPT as typeof GOLDEN_JUDGE_PROMPT & { contexts: ContextJson[] };
    const piece = pieceFromText(g.piece_text, "golden.txt");
    const claims = claimsFromOffsets(piece, extractRules(piece));
    expect(claims).toEqual(g.claims);
    const index = new LabelIndex(label);
    const facts = labelFacts(label);
    const passages = new Map(label.passages.map((x) => [x.id, x]));
    const contexts: ClaimContext[] = claims.map((claim) => claimContext(claim, index, facts, passages));
    expect(contexts.map((c) => contextJson(c, index))).toEqual(g.contexts);
    const batch = buildBatch(
      label,
      piece,
      contexts,
      new Map(label.passages.map((x) => [x.id, x])),
      new Map(label.sections.map((s) => [s.id, s.title])),
    );
    expect(batch.handles).toEqual(g.handles);
    expect(batch.prompt).toBe(g.prompt);
    expect(composePrompt(batch.prompt)).toBe(g.composed);
  });
});

describe("lexicons", () => {
  it("compile as JavaScript regular expressions", () => {
    const all: string[] = [];
    for (const value of Object.values(LEXICONS)) {
      if (Array.isArray(value)) all.push(...(value as string[]));
      else if (value && typeof value === "object" && "source" in value) all.push((value as { source: string }).source);
      else if (value && typeof value === "object") all.push(...Object.values(value as Record<string, string>));
    }
    for (const source of all) expect(() => new RegExp(source, "gi"), source).not.toThrow();
  });
});

/**
 * web/.parity/real.json (written by export_data.py): the core's retrieve and measure nodes on every claim
 * of the exported run, against the exported labels. The port must give the same hits, scores, anchors,
 * measurements and related passages for each one.
 */
const REAL = path.resolve(process.cwd(), ".parity", "real.json");
interface RealFile {
  run: string;
  cases: { letter_id: string; exhibit: number; setid: string; version: number; claims: { id: string; text: string }[]; contexts: ContextJson[] }[];
}
const real: RealFile | null = existsSync(REAL) ? (JSON.parse(readFileSync(REAL, "utf8")) as RealFile) : null;

describe.skipIf(!real)("parity on the run's real claims and labels", () => {
  it("reproduces the core's retrieve and measure steps on every claim", () => {
    const r = real as RealFile;
    let compared = 0;
    const failures: { where: string; got: ContextJson; want: ContextJson }[] = [];
    for (const c of r.cases) {
      const labelFile = path.resolve(process.cwd(), "public", "data", "labels", `${c.setid}-v${c.version}.json`);
      const label = JSON.parse(readFileSync(labelFile, "utf8")) as Label;
      const index = new LabelIndex(label);
      const facts = labelFacts(label);
      const passages = new Map(label.passages.map((x) => [x.id, x]));
      c.claims.forEach((claim, i) => {
        const full = { ...claim, start: -1, end: -1, page: null, bbox: null, kind: "other" as const };
        const got = contextJson(claimContext(full, index, facts, passages), index);
        if (JSON.stringify(got) !== JSON.stringify(c.contexts[i])) {
          failures.push({ where: `${c.letter_id} exhibit ${c.exhibit + 1} ${claim.id}: ${claim.text}`, got, want: c.contexts[i] });
        }
        compared += 1;
      });
    }
    expect(compared).toBeGreaterThan(0);
    // every mismatch counted and located by the fields that differ, the first shown in full
    const fields = (f: (typeof failures)[number]) =>
      (Object.keys(f.want) as (keyof ContextJson)[]).filter((k) => JSON.stringify(f.got[k]) !== JSON.stringify(f.want[k])).join(", ");
    const summary = failures.slice(0, 12).map((f) => `  ${f.where} [${fields(f)}]`).join("\n");
    if (failures.length) expect(failures[0].got, `${failures.length} of ${compared} claims differ:\n${summary}`).toEqual(failures[0].want);
  }, 300_000);
});
