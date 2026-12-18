import math

from precheck.retrieve import BM25, LabelIndex, reciprocal_rank_fusion, tokenize


def test_tokenizer_rules():
    assert tokenize("Niktimvo™ (axatilimab-csfr): 75% of people (59 out of 79)") == [
        "niktimvo", "axatilimab-csfr", "axatilimab", "csfr", "75%", "people", "59", "out", "79"]
    assert tokenize("1.5 months; 1,000 mg; graft–versus–host") == [
        "1.5", "month", "1,000", "mg", "graft-versus-host", "graft", "versus", "host"]
    assert tokenize("Therapies, responses, status, analysis, class, naïve") == [
        "therapy", "response", "status", "analysis", "class", "naive"]
    assert tokenize("It is a test of the A and 2") == ["test", "2"]


def test_bm25_matches_the_formula():
    docs = [["fast", "response"], ["response", "rate", "response"], ["infusion", "reaction"]]
    bm25 = BM25(docs)
    n, avgdl = 3, 7 / 3
    idf = math.log(1 + (n - 2 + 0.5) / (2 + 0.5))
    tf, length = 2, 3
    expected = idf * tf * 2.5 / (tf + 1.5 * (1 - 0.75 + 0.75 * length / avgdl))
    assert math.isclose(bm25.scores(["response"])[1], expected)
    assert bm25.scores(["response", "response"]) == bm25.scores(["response"])  # query terms count once
    assert bm25.top(["unknown"], 3) == []


def test_bm25_ties_keep_document_order():
    bm25 = BM25([["a"], ["a"], ["b"]])
    assert [i for i, _ in bm25.top(["a"], 3)] == [0, 1]


def test_reciprocal_rank_fusion():
    fused = reciprocal_rank_fusion([["a", "b"], ["b", "c"]], k=60)
    assert [item for item, _ in fused] == ["b", "a", "c"]
    assert math.isclose(dict(fused)["b"], 1 / 62 + 1 / 61)


def test_label_index_finds_the_efficacy_table_and_ignores_the_product_name(label):
    index = LabelIndex(label)
    assert "niktimvo" not in index.query_tokens("Niktimvo works")
    hits = index.search("75% of people (59 out of 79) experienced a response", 5)
    assert hits[0].passage.section_id == "LINK_cs" and "59 (75%)" in hits[0].passage.text
    assert any("Complete response" in h.passage.text for h in hits)
    link = index.link(hits[0].passage, rank=1, score=hits[0].score, quote="59 (75%)")
    assert link.anchor.startswith(f"{label.setid}:v5:") and link.section_title == "14 CLINICAL STUDIES"


class KeywordEmbedder:
    """Deterministic stand-in for a sentence embedding model: one dimension per keyword."""

    name = "keywords"
    words = ("time", "response", "complete", "exploratory", "infusion")

    def embed(self, texts):
        import numpy as np

        rows = np.array([[float(w in t.lower()) for w in self.words] + [0.01] for t in texts], dtype=np.float32)
        return rows / np.linalg.norm(rows, axis=1, keepdims=True)


def test_hybrid_search_fuses_lexical_and_dense_rankings(label):
    index = LabelIndex(label, embedder=KeywordEmbedder())
    hits = index.search("How much time passes before a response?", 3)
    assert [h.rank for h in hits] == [1, 2, 3]
    assert all(0 < h.score <= round(2 / 61, 6) for h in hits)  # fused reciprocal ranks, not BM25 scores
    assert any("median time to first response" in h.passage.text for h in hits)
