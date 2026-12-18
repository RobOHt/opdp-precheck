"""Parity fixtures for the web app's TypeScript port (`python -m precheck parity`).

The browser "Try it" page runs its own tokenizer, BM25, label search and measurement checks. These
fixtures pin the Python outputs on fixed inputs so the port can assert it matches exactly (scores to 6
decimals). Regenerate them whenever any of those functions change.
"""
from __future__ import annotations

from .checks import CheckContext, LabelFacts, run_measurements
from .checks.lexicons import COMPARATIVE, EXCLUSIVITY, SUPERLATIVES
from .models import Label, Passage, Section
from .retrieve import BM25, STOPWORDS, LabelIndex, reciprocal_rank_fusion, tokenize
from .retrieve.fusion import RRF_K
from .retrieve.tokenize import TOKEN_PATTERN

PARITY_VERSION = 1

TOKENIZER_CASES = [
    "Niktimvo\u2122 (axatilimab-csfr) delivered fast and lasting responses",
    "75% of people (59 out of 79) experienced a response",
    "The median time to first response was 1.5 months (range, 0.9 to 5.1 months).",
    "chronic graft\u2013versus\u2013host disease (cGVHD) in patients weighing \u2265 40 kg",
    "Na\u00efve patients: 1,000 mg once daily; Week 44 remission; COVID-19",
    "It's the FIRST and ONLY treatment \u00ae \u00a9 \u2014 see the Patients' Guide",
    "",
]

_SECTIONS = [
    ("s1", "34067-9", "1 INDICATIONS AND USAGE", None),
    ("s5", "43685-7", "5 WARNINGS AND PRECAUTIONS", None),
    ("s5-1", "42229-5", "5.1 Infusion-Related Reactions", "s5"),
    ("s14", "34092-7", "14 CLINICAL STUDIES", None),
]
_PASSAGES = [
    ("s1", "paragraph", "DRUGX is indicated for the treatment of chronic graft-versus-host disease (cGVHD) after "
                        "failure of at least two prior lines of systemic therapy in adult and pediatric patients "
                        "weighing at least 40 kg."),
    ("s5-1", "paragraph", "DRUGX can cause infusion-related reactions. Infusion-related reactions occurred in 18% "
                          "of patients who received DRUGX."),
    ("s14", "paragraph", "The median time to first response was 1.5 months (range, 0.9 to 5.1 months). The median "
                         "duration of response was 1.9 months (95% CI: 1.6, 3.5)."),
    ("s14", "table_row", "Table 5: Efficacy Results | Overall response rate, n (%) | DRUGX (N = 79): 59 (75%)"),
    ("s14", "table_row", "Table 5: Efficacy Results | Complete response, n (%) | DRUGX (N = 79): 0 (0%)"),
    ("s14", "paragraph", "ORR results were supported by exploratory analyses of patient-reported symptom bother "
                         "which showed at least a 7-point decrease in 56% (95% CI: 44, 67) of patients."),
]
QUERIES = [
    "75% of people (59 out of 79) experienced a response",
    "DRUGX may offer fast and lasting responses",
    "Infusion reactions were rare",
    "44 out of 79 people reported symptom improvement",
]
CLAIMS = [
    "75% of people (59 out of 79) experienced a response",
    "Of the people who responded to treatment, half saw their first response in 6 weeks or less",
    "DRUGX is the FIRST and ONLY treatment for adults with mild cGVHD",
    "Patients felt better and got back to everyday life",
    "Well tolerated, with a proven safety profile vs placebo",
    "~2X MORE PATIENTS ACHIEVED REMISSION VS OTHER THERAPY AT WEEK 48",
]


def fixture_label() -> Label:
    sections = [Section(id=sid, code=code, code_name=None, title=title, number=title.split(" ")[0],
                        parent_id=parent, level=2 if parent else 1) for sid, code, title, parent in _SECTIONS]
    counters: dict[str, int] = {}
    passages = []
    for sid, kind, text in _PASSAGES:
        counters[sid] = counters.get(sid, 0) + 1
        passages.append(Passage(id=f"{sid}#p{counters[sid]}", section_id=sid, kind=kind, text=text,
                                ordinal=counters[sid]))
    return Label(setid="00000000-0000-0000-0000-000000000000", version=1, effective_date="20260101",
                 published_date=None, title="DRUGX fixture label", brand="DRUGX", generic="examplumab",
                 source_url="fixture", sections=sections, passages=passages)


def build_parity() -> dict:
    label = fixture_label()
    index = LabelIndex(label)
    facts = LabelFacts.from_label(label)
    docs = [tokenize(text) for _, _, text in _PASSAGES]
    bm25 = BM25(docs)
    rankings = [["a", "b", "c", "d"], ["c", "a", "e"], ["b", "e"]]
    measurements = []
    for claim in CLAIMS:
        hits = index.search(claim, 5)
        ctx = CheckContext(passages=[h.passage.text for h in hits], passage_ids=[h.passage.id for h in hits],
                           label=facts)
        measurements.append({"claim": claim, "passage_ids": [h.passage.id for h in hits],
                             "measurements": [m.model_dump() for m in run_measurements(claim, ctx)],
                             "related": ctx.related})
    return {
        "version": PARITY_VERSION,
        "tokenizer": {"pattern": TOKEN_PATTERN, "stopwords": sorted(STOPWORDS),
                      "cases": [{"input": text, "tokens": tokenize(text)} for text in TOKENIZER_CASES]},
        "bm25": {"k1": bm25.k1, "b": bm25.b, "docs": [text for _, _, text in _PASSAGES],
                 "queries": [{"query": q, "tokens": tokenize(q),
                              "scores": [round(s, 6) for s in bm25.scores(tokenize(q))]} for q in QUERIES]},
        "label": label.model_dump(),
        "search": [{"query": q, "query_tokens": index.query_tokens(q),
                    "hits": [{"passage_id": h.passage.id, "score": h.score, "rank": h.rank}
                             for h in index.search(q, 3)]}
                   for q in QUERIES],
        "rrf": {"k": RRF_K, "rankings": rankings,
                "fused": [[item, round(score, 6)] for item, score in reciprocal_rank_fusion(rankings)]},
        "lexicons": {"exclusivity": EXCLUSIVITY, "superlatives": SUPERLATIVES, "comparative": COMPARATIVE},
        "measurements": measurements,
    }
