import { describe, expect, it } from "vitest";
import { BM25 } from "./bm25";

const docs = [
  ["median", "time", "first", "response", "1.5", "month"],
  ["complete", "response", "0%", "partial", "response", "75%"],
  ["infusion-related", "reaction", "infusion", "related", "reaction"],
];

describe("BM25 (port of precheck/retrieve/bm25.py)", () => {
  it("uses idf = ln(1 + (N - df + 0.5) / (df + 0.5))", () => {
    const bm = new BM25(docs);
    expect(bm.idfOf("response")).toBeCloseTo(Math.log(1 + (3 - 2 + 0.5) / (2 + 0.5)), 12);
    expect(bm.idfOf("infusion")).toBeCloseTo(Math.log(1 + (3 - 1 + 0.5) / (1 + 0.5)), 12);
    expect(bm.idfOf("missing")).toBeUndefined();
  });

  it("matches a hand computed score", () => {
    const bm = new BM25(docs, { k1: 1.5, b: 0.75 });
    const avgdl = (6 + 6 + 5) / 3;
    const idf = Math.log(1 + (3 - 2 + 0.5) / (2 + 0.5));
    const norm = 1.5 * (1 - 0.75 + (0.75 * 6) / avgdl);
    const expected = (idf * 2 * (1.5 + 1)) / (2 + norm);
    expect(bm.scores(["response"])[1]).toBeCloseTo(expected, 12);
  });

  it("counts each query term once", () => {
    const bm = new BM25(docs);
    expect(bm.scores(["response", "response"])).toEqual(bm.scores(["response"]));
  });

  it("returns only positive scores, best first, ties in document order", () => {
    const bm = new BM25(docs);
    const top = bm.top(["response"], 5);
    expect(top.map(([i]) => i)).toEqual([1, 0]);
    expect(top.every(([, s]) => s > 0)).toBe(true);
    const tie = new BM25([["a1"], ["a1"], ["b1"]]);
    expect(tie.top(["a1"], 2).map(([i]) => i)).toEqual([0, 1]);
  });

  it("handles an empty corpus and an empty query", () => {
    expect(new BM25([]).scores(["x"])).toEqual([]);
    expect(new BM25(docs).scores([])).toEqual([0, 0, 0]);
  });
});
