/**
 * Okapi BM25, a line for line port of precheck/retrieve/bm25.py:
 *
 *   score(q, d) = sum over distinct query terms t of
 *       idf(t) * tf(t, d) * (k1 + 1) / (tf(t, d) + k1 * (1 - b + b * |d| / avgdl))
 *   idf(t) = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))
 *
 * Query terms count once each. top() keeps documents with a positive score, best first, ties in
 * document order. Arithmetic follows the Python operation order so scores agree to the last bits.
 */

import { BM25 as GENERATED_BM25 } from "./generated/python";

export interface Bm25Params {
  k1: number;
  b: number;
}

export const DEFAULT_BM25: Bm25Params = { k1: GENERATED_BM25.k1, b: GENERATED_BM25.b };

export class BM25 {
  readonly k1: number;
  readonly b: number;
  readonly n: number;
  readonly avgdl: number;
  private readonly tfs: Map<string, number>[];
  private readonly lengths: number[];
  private readonly idf = new Map<string, number>();

  constructor(docs: string[][], params: Partial<Bm25Params> = {}) {
    this.k1 = params.k1 ?? DEFAULT_BM25.k1;
    this.b = params.b ?? DEFAULT_BM25.b;
    this.tfs = docs.map((doc) => {
      const tf = new Map<string, number>();
      for (const t of doc) tf.set(t, (tf.get(t) ?? 0) + 1);
      return tf;
    });
    this.lengths = docs.map((doc) => doc.length);
    this.n = docs.length;
    this.avgdl = this.n ? this.lengths.reduce((a, b) => a + b, 0) / this.n : 0;
    const df = new Map<string, number>();
    for (const tf of this.tfs) {
      for (const t of tf.keys()) df.set(t, (df.get(t) ?? 0) + 1);
    }
    for (const [t, f] of df) {
      this.idf.set(t, Math.log(1 + (this.n - f + 0.5) / (f + 0.5)));
    }
  }

  idfOf(term: string): number | undefined {
    return this.idf.get(term);
  }

  scores(query: string[]): number[] {
    const terms = [...new Set(query)].filter((t) => this.idf.has(t));
    const out = new Array<number>(this.n).fill(0);
    if (terms.length === 0 || !this.avgdl) return out;
    for (let i = 0; i < this.n; i++) {
      const tf = this.tfs[i];
      const norm = this.k1 * (1 - this.b + (this.b * this.lengths[i]) / this.avgdl);
      let total = 0;
      for (const t of terms) {
        const f = tf.get(t) ?? 0;
        if (f) total += ((this.idf.get(t) as number) * f * (this.k1 + 1)) / (f + norm);
      }
      out[i] = total;
    }
    return out;
  }

  /** [doc index, score] for the k best documents with a positive score. */
  top(query: string[], k: number): [number, number][] {
    const scored: [number, number][] = [];
    this.scores(query).forEach((s, i) => {
      if (s > 0) scored.push([i, s]);
    });
    scored.sort((a, b) => b[1] - a[1] || a[0] - b[0]);
    return scored.slice(0, k);
  }
}
