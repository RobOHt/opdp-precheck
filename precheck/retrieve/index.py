"""Search a label's passages for the text that a claim should be checked against.

Each passage is indexed with the titles of its section and the sections above it ("14 CLINICAL STUDIES"),
so a claim about response rates reaches the efficacy table even when the row itself says little.
Highlights are indexed too: promotional copy often paraphrases them, and a few summary statements (the
"most common adverse reactions, reported in 5% or more" line) exist only there.
"""
from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from ..labels.spl import ancestors, section_by_id
from ..models import Label, Link, Passage, anchor_id
from .bm25 import BM25
from .embed import Embedder
from .fusion import reciprocal_rank_fusion
from .tokenize import tokenize

DEFAULT_KINDS = ("paragraph", "list_item", "table_row", "table", "highlights")
CANDIDATES = 50     # per ranking, before fusion
LONG_CLAIM_WORDS = 25   # claims at least this long are also searched part by part
PART_K = 3              # passages taken per part
CLAIM_LIMIT = 10        # passages per claim at most
LEAD_PER_SECTION = 2    # a section's first paragraphs say what its rows and sentences are about
LEAD_LIMIT = 2          # lead paragraphs added per claim
CLAUSE_K = 2            # passages taken per clause on a second look
CLAUSE_LIMIT = 8        # passages added per claim on a second look
_PART_BREAK = re.compile(r"(?<=[.;:!?])\s+")
# Clauses for a second look: sentences, then list items and parenthetical asides within them.
_CLAUSE_BREAK = re.compile(r"(?<=[.;:!?])\s+|,\s+(?:and\s+|or\s+)?|\s+(?:and|or)\s+(?=[a-z])|\s*\(|\)\s*")
_WORD = re.compile(r"[A-Za-z]{3,}")


def claim_parts(text: str) -> list[str]:
    """The sentences (and semicolon or colon separated clauses) of a long claim, each at least 4 words."""
    if len(text.split()) < LONG_CLAIM_WORDS:
        return []
    return [part for part in _PART_BREAK.split(text) if len(part.split()) >= 4]


def claim_clauses(text: str) -> list[str]:
    """The smaller statements in a claim, down to list items ("pancreatitis, gallbladder problems, ..."),
    each with at least two words of three letters or more."""
    clauses = (part.strip(" ,.;:") for part in _CLAUSE_BREAK.split(text) if part)
    return list(dict.fromkeys(c for c in clauses if len(_WORD.findall(c)) >= 2))


@dataclass(frozen=True)
class Hit:
    passage: Passage
    score: float
    rank: int


def section_path_titles(label: Label) -> dict[str, str]:
    """Section id -> its title preceded by the titles of its ancestors."""
    by_id = section_by_id(label)
    out = {}
    for section in label.sections:
        chain = [by_id[a].title for a in reversed(ancestors(label, section.id)) if a in by_id]
        out[section.id] = " ".join(t for t in dict.fromkeys([*chain, section.title]) if t)
    return out


class LabelIndex:
    def __init__(self, label: Label, *, embedder: Embedder | None = None,
                 kinds: Sequence[str] = DEFAULT_KINDS) -> None:
        self.label = label
        self.titles = {s.id: s.title for s in label.sections}
        paths = section_path_titles(label)
        self.passages = [p for p in label.passages if p.kind in kinds]
        self.by_id = {p.id: p for p in label.passages}
        self.name_tokens = frozenset(tokenize(f"{label.brand} {label.generic or ''}"))
        self.bm25 = BM25([tokenize(f"{paths.get(p.section_id, '')} {p.text}") for p in self.passages])
        self.embedder = embedder
        self._vectors = (embedder.embed([f"{self.titles.get(p.section_id, '')}: {p.text}" for p in self.passages])
                         if embedder is not None and self.passages else None)

    def query_tokens(self, text: str) -> list[str]:
        """Query tokens without the product's own brand and generic names: every passage is about the
        product, and the rare generic name would otherwise pull in the Description section."""
        return [t for t in tokenize(text) if t not in self.name_tokens]

    def search(self, text: str, k: int = 5) -> list[Hit]:
        lexical = self.bm25.top(self.query_tokens(text), CANDIDATES)
        if self.embedder is None or self._vectors is None:
            ranked = [(i, score) for i, score in lexical[:k]]
        else:
            query = self.embedder.embed([text])[0]
            sims = self._vectors @ query
            dense = [int(i) for i in np.argsort(-sims, kind="stable")[:CANDIDATES]]
            fused = reciprocal_rank_fusion([[i for i, _ in lexical], dense])
            ranked = [(int(i), score) for i, score in fused[:k]]
        return [Hit(self.passages[i], round(score, 6), rank) for rank, (i, score) in enumerate(ranked, start=1)]

    def search_claim(self, text: str, k: int = 5) -> list[Hit]:
        """Top passages for a claim. A long claim that makes several statements is also searched one part at
        a time, and the parts' best passages are added in turn (up to CLAIM_LIMIT), so the support for
        each part reaches the judge rather than only the passages that match the claim as a whole."""
        hits = self.search(text, k)
        parts = claim_parts(text)
        if len(parts) < 2:
            return hits
        seen = {h.passage.id for h in hits}
        found = list(hits)
        per_part = [self.search(part, PART_K) for part in parts]
        for rank in range(PART_K):
            for part_hits in per_part:
                if len(found) >= CLAIM_LIMIT:
                    break
                if rank < len(part_hits) and part_hits[rank].passage.id not in seen:
                    seen.add(part_hits[rank].passage.id)
                    found.append(part_hits[rank])
        return [Hit(h.passage, h.score, rank) for rank, h in enumerate(found, start=1)]

    def search_clauses(self, text: str, exclude: Sequence[str] = (), k: int = CLAUSE_K,
                       limit: int = CLAUSE_LIMIT) -> list[Hit]:
        """A second look for a claim the label seemed not to support: each clause and list item searched on
        its own, the best new passages of each taken in turn, up to `limit`."""
        seen = set(exclude)
        found: list[Hit] = []
        per_clause = [self.search(clause, k) for clause in claim_clauses(text)]
        for rank in range(k):
            for clause_hits in per_clause:
                if len(found) >= limit:
                    break
                if rank < len(clause_hits) and clause_hits[rank].passage.id not in seen:
                    seen.add(clause_hits[rank].passage.id)
                    found.append(clause_hits[rank])
        return found

    def lead_passages(self, ids: Sequence[str], per_section: int = LEAD_PER_SECTION,
                      limit: int = LEAD_LIMIT) -> list[str]:
        """The first paragraphs of the sections the given passages come from, in their order: what a table
        row or a sentence is about (the trial, its population and design, the safety population) is often
        said once at the top of its section. Highlights are skipped; passages already given are not repeated."""
        given = set(ids)
        out: list[str] = []
        for pid in ids:
            passage = self.by_id.get(pid)
            if passage is None or passage.kind == "highlights":
                continue
            for lead in self._leads.get(passage.section_id, [])[:per_section]:
                if lead not in given and lead not in out:
                    out.append(lead)
            if len(out) >= limit:
                break
        return out[:limit]

    @cached_property
    def _leads(self) -> dict[str, list[str]]:
        leads: dict[str, list[str]] = {}
        for p in self.label.passages:
            if p.kind == "paragraph":
                leads.setdefault(p.section_id, []).append(p.id)
        return leads

    def link(self, passage: Passage, *, rank: int, score: float, quote: str | None = None) -> Link:
        return Link(anchor=anchor_id(self.label.setid, self.label.version, passage.id), passage_id=passage.id,
                    section_id=passage.section_id, section_title=self.titles.get(passage.section_id, ""),
                    rank=rank, score=score, quote=quote)
