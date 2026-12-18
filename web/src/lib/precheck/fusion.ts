/**
 * Reciprocal rank fusion, port of precheck/retrieve/fusion.py:
 * fused(d) = sum over rankings r containing d of 1 / (k + rank_r(d)), ranks from 1;
 * best first, ties keep the order of first appearance.
 */
import { RETRIEVAL } from "./generated/python";

export function reciprocalRankFusion<T>(rankings: T[][], k: number = RETRIEVAL.RRF_K): [T, number][] {
  const scores = new Map<T, number>();
  for (const ranking of rankings) {
    ranking.forEach((item, i) => {
      scores.set(item, (scores.get(item) ?? 0) + 1 / (k + i + 1));
    });
  }
  const order = new Map<T, number>();
  [...scores.keys()].forEach((item, i) => order.set(item, i));
  return [...scores.entries()].sort((a, b) => b[1] - a[1] || (order.get(a[0]) ?? 0) - (order.get(b[0]) ?? 0));
}
