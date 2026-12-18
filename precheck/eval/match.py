"""Match gold claims to pipeline claims (docs/DESIGN.md section 6).

Both texts are normalized (folded, lowercase, punctuation and footnote markers removed, whitespace
collapsed) and compared as token sequences. A pipeline claim matches a gold claim when the token F1 is at
least 0.5, or when at least 80% of the gold tokens appear in order inside the pipeline claim (the letter
often quotes part of a longer sentence). One pipeline claim may match several gold claims.
"""
from __future__ import annotations

import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from ..models import Claim, GoldRecord
from ..text import fold

MIN_F1 = 0.5
MIN_IN_ORDER = 0.8
_TOKEN = re.compile(r"[a-z0-9]+(?:[.,][0-9]+)*%?")
_MARKERS = re.compile(r"[*\u2020\u2021\u00a7\u00b6\u00b9\u00b2\u00b3\u2070-\u2079]")


def normalize_tokens(text: str) -> list[str]:
    # Footnote markers go first: folding (NFKC) would turn a superscript 3 into a plain digit.
    return _TOKEN.findall(fold(_MARKERS.sub(" ", text)))


def token_f1(gold: Sequence[str], pred: Sequence[str]) -> float:
    if not gold or not pred:
        return 0.0
    overlap = sum((Counter(gold) & Counter(pred)).values())
    if overlap == 0:
        return 0.0
    precision, recall = overlap / len(pred), overlap / len(gold)
    return 2 * precision * recall / (precision + recall)


def in_order_share(gold: Sequence[str], pred: Sequence[str]) -> float:
    """Longest common subsequence of the token lists, as a share of the gold tokens."""
    if not gold or not pred:
        return 0.0
    previous = [0] * (len(pred) + 1)
    for g in gold:
        current = [0] * (len(pred) + 1)
        for j, p in enumerate(pred, start=1):
            current[j] = previous[j - 1] + 1 if g == p else max(previous[j], current[j - 1])
        previous = current
    return previous[-1] / len(gold)


@dataclass(frozen=True)
class ClaimMatch:
    record_id: str
    claim_id: str
    piece_index: int      # which exhibit of the letter the claim came from
    f1: float
    in_order: float

    @property
    def score(self) -> float:
        return max(self.f1, self.in_order)


def match_record(record: GoldRecord, claims: Sequence[tuple[int, Claim]]) -> ClaimMatch | None:
    """The best matching pipeline claim for a gold claim record, if any qualifies."""
    if not record.claim_text:
        return None
    gold = normalize_tokens(record.claim_text)
    best: ClaimMatch | None = None
    for piece_index, claim in claims:
        pred = normalize_tokens(claim.text)
        f1, order = token_f1(gold, pred), in_order_share(gold, pred)
        if f1 < MIN_F1 and order < MIN_IN_ORDER:
            continue
        candidate = ClaimMatch(record.record_id, claim.id, piece_index, round(f1, 3), round(order, 3))
        if best is None or candidate.score > best.score:
            best = candidate
    return best


def names_indication(gold_risks: Sequence[str]) -> bool:
    """True when an omission record lists the Indications and Usage section among what is missing."""
    return any(re.search(r"\bindications?\b", risk, re.IGNORECASE) for risk in gold_risks)


def omission_matches(gold_risks: Sequence[str], omitted: Sequence[str]) -> bool:
    """Does any omitted label risk in a finding correspond to a risk FDA says is missing?"""
    def key(title: str) -> set[str]:
        tokens = set(normalize_tokens(re.sub(r"^\s*[\d.\s]+", "", title)))
        return tokens - {"and", "of", "the", "warning", "warnings", "precautions", "risk", "risks"}

    for gold in gold_risks:
        gold_key = key(gold)
        boxed = "boxed" in gold.lower()
        for title in omitted:
            if boxed and (title.lower().startswith(("warning", "boxed")) or "boxed" in title.lower()):
                return True
            title_key = key(title)
            if gold_key and title_key and len(gold_key & title_key) / min(len(gold_key), len(title_key)) >= 0.5:
                return True
    return False
