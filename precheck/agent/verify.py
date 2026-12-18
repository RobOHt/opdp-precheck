"""Evidence verification: every quote must be verbatim label text, or it is dropped.

A quote survives when it appears in the cited passage after folding (whitespace, curly quotes, dashes and
case). The stored quote is then the passage's own text at that position, so downstream consumers (the
web viewer, Vault anchors) always hold exact label text.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..models import Passage
from ..text import FoldedText
from .judge import Judgment

MIN_QUOTE_CHARS = 6


@dataclass(frozen=True)
class VerifiedQuote:
    passage_id: str
    quote: str          # exact passage text
    start: int          # offsets in the passage text
    end: int


def verify_quote(passage: Passage, quote: str) -> VerifiedQuote | None:
    stripped = quote.strip().strip('"').strip()
    if len(stripped) < MIN_QUOTE_CHARS:
        return None
    span = FoldedText(passage.text).find(stripped)
    if span is None:
        return None
    start, end = span
    return VerifiedQuote(passage.id, passage.text[start:end], start, end)


def verify_judgment(judgment: Judgment, handles: dict[str, str], passages: dict[str, Passage]
                    ) -> tuple[list[VerifiedQuote], list[str]]:
    """(verified quotes in citation order, descriptions of the quotes that failed)."""
    kept: list[VerifiedQuote] = []
    failed: list[str] = []
    for ev in judgment.evidence:
        pid = handles.get(ev.passage.strip(), ev.passage.strip())
        passage = passages.get(pid)
        verified = verify_quote(passage, ev.quote) if passage is not None else None
        if verified is None:
            failed.append(f'{judgment.claim_id} cited {ev.passage}: "{ev.quote[:80]}"')
        elif all(v.passage_id != verified.passage_id or v.quote != verified.quote for v in kept):
            kept.append(verified)
    return kept, failed
