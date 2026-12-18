"""Number anchored retrieval: label passages that state a claim's own figures or name its trial.

Lexical search ranks passages by shared words, so a claim like "82% DCR (95% CI, 74-89)" can miss the table
row that holds exactly those numbers. Before judging, passages that contain the claim's figures (percents,
counts, durations, doses, weights) or its trial name are added to what the judge sees, so a verdict of
"needs another reference" means the fact is really absent from the label.

A figure found in many passages (a 4.3% that appears in every adverse reaction table) says little about
where the claim comes from on its own: a figure in more than `COMMON` passages anchors a passage only
together with other claim figures, and one in more than `CAP` passages is ignored. Passages are ranked by
how many distinct claim figures they state, then by how much of what they state is the claim's (a table
row with two numbers, both the claim's, before a long table that also has them), then by rarity.
"""
from __future__ import annotations

import re
from collections.abc import Collection
from dataclasses import dataclass

from .measures import LabelFacts
from .numbers import extract

COMMON = 8          # a figure stated in more passages than this anchors only together with others
CAP = 40            # a figure stated in more passages than this anchors nothing
MAX_ANCHORS = 3
# Counts and scores match bare numbers, so alone they are weak.
STRONG = frozenset({"percent", "duration", "dose", "weight", "multiple"})
# Trial names as labels print them: AGAVE-201, KRYSTAL-1, CheckMate-067, Study 2, Trial 1.
_TRIAL = re.compile(r"\b[A-Za-z]*[A-Z][A-Za-z]*-\d+[A-Za-z]?\b|\b(?:Study|Trial)\s+\d+[A-Za-z]?\b")


def trial_names(text: str) -> list[str]:
    return list(dict.fromkeys(m.group(0) for m in _TRIAL.finditer(text)))


@dataclass
class _Score:
    hits: int = 0          # distinct claim figures (and trial names) the passage states
    rare: int = 0          # of those, how many are stated in at most COMMON passages
    rare_strong: int = 0   # rare and not a bare count
    rarity: float = 0.0    # sum of 1 / number of passages stating each figure

    def add(self, holders: int, strong: bool) -> None:
        rare = holders <= COMMON
        self.hits += 1
        self.rare += rare
        self.rare_strong += rare and strong
        self.rarity += 1.0 / holders

    def qualifies(self) -> bool:
        # A bare count ("44") is too weak alone, and so is one common figure: a passage needs a rare percent,
        # time, dose or trial name, or a rare figure with another, or three of the claim's figures.
        return bool(self.rare_strong or (self.rare and self.hits >= 2) or self.hits >= 3)


def anchor_passages(claim: str, label: LabelFacts, exclude: Collection[str] = (),
                    limit: int = MAX_ANCHORS) -> list[str]:
    """Ids of up to `limit` label passages that state the claim's figures or name its trial, best first."""
    facts = list({(f.kind, f.value, f.unit): f for f in extract(claim)}.values())
    names = trial_names(claim)
    if not facts and not names:
        return []
    scores: dict[str, _Score] = {}
    for fact in facts:
        holders = [p.passage_id for p in label.passages if p.states(fact)]
        if 0 < len(holders) <= CAP:
            for pid in holders:
                scores.setdefault(pid, _Score()).add(len(holders), fact.kind in STRONG)
    for name in names:
        holders = [p.passage_id for p in label.passages if name in p.text]
        if 0 < len(holders) <= COMMON:
            for pid in holders:
                scores.setdefault(pid, _Score()).add(len(holders), True)
    qualified = [pid for pid, score in scores.items() if pid not in exclude and score.qualifies()]
    order = {p.passage_id: n for n, p in enumerate(label.passages)}

    def share(pid: str) -> float:
        return scores[pid].hits / max(1, len(label.by_id[pid].numbers))

    ranked = sorted(qualified, key=lambda pid: (-scores[pid].hits, -share(pid), -scores[pid].rarity, order[pid]))
    return ranked[:limit]
