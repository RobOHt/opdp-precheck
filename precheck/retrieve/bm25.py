"""Okapi BM25 in pure Python, written to be ported line for line (the web app runs the same scoring).

score(q, d) = sum over distinct query terms t of
    idf(t) * tf(t, d) * (k1 + 1) / (tf(t, d) + k1 * (1 - b + b * |d| / avgdl))
idf(t) = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))

The "1 +" form keeps idf positive for terms found in most documents. Query terms count once each, so
repeating a word in the query does not change the ranking. Ties keep document order.
"""
from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence


class BM25:
    def __init__(self, docs: Sequence[Sequence[str]], *, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.tfs = [Counter(doc) for doc in docs]
        self.lengths = [len(doc) for doc in docs]
        self.n = len(docs)
        self.avgdl = (sum(self.lengths) / self.n) if self.n else 0.0
        df: Counter[str] = Counter()
        for tf in self.tfs:
            df.update(tf.keys())
        self.idf = {t: math.log(1 + (self.n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query: Sequence[str]) -> list[float]:
        terms = [t for t in dict.fromkeys(query) if t in self.idf]
        out = [0.0] * self.n
        if not terms or not self.avgdl:
            return out
        for i, tf in enumerate(self.tfs):
            norm = self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avgdl)
            total = 0.0
            for t in terms:
                f = tf.get(t, 0)
                if f:
                    total += self.idf[t] * f * (self.k1 + 1) / (f + norm)
            out[i] = total
        return out

    def top(self, query: Sequence[str], k: int) -> list[tuple[int, float]]:
        """(doc index, score) for the k best documents with a positive score."""
        scored = [(i, s) for i, s in enumerate(self.scores(query)) if s > 0]
        scored.sort(key=lambda pair: (-pair[1], pair[0]))
        return scored[:k]
