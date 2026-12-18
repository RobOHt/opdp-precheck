"""Locate claim spans in `piece.text` and attach page and box.

A span is matched on the folded text (case, quotes, dashes and whitespace normalized) first exactly, then
by character alignment (rapidfuzz partial ratio), which absorbs OCR slips and small differences in what a
model copied. Repeated text is matched to successive occurrences. The claim text stored is the piece's own
text at the located offsets, whitespace normalized, never the model's copy.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from rapidfuzz import fuzz

from ..models import BBox, Piece
from ..pieces.layout import union
from ..text import FoldedText, fold, normalize_ws

MIN_ALIGNMENT = 88.0   # rapidfuzz partial ratio (0 to 100) needed to accept a fuzzy location
MIN_CHARS = 8


@dataclass(frozen=True)
class Located:
    start: int
    end: int
    text: str
    page: int | None
    bbox: BBox | None


class Locator:
    def __init__(self, piece: Piece) -> None:
        self.piece = piece
        self.folded = FoldedText(piece.text)
        self._used: list[tuple[int, int]] = []   # folded ranges already given to a claim
        self._blocks = {b.id: b for b in piece.blocks}

    def _free(self, start: int, end: int) -> bool:
        return all(end <= a or start >= b for a, b in self._used)

    def _exact(self, needle: str) -> tuple[int, int] | None:
        pos = self.folded.text.find(needle)
        while pos >= 0:
            if self._free(pos, pos + len(needle)):
                return pos, pos + len(needle)
            pos = self.folded.text.find(needle, pos + 1)
        return None

    def _fuzzy(self, needle: str) -> tuple[int, int] | None:
        hay = self.folded.text
        offset = 0
        while offset < len(hay):
            found = fuzz.partial_ratio_alignment(needle, hay[offset:], score_cutoff=MIN_ALIGNMENT)
            if found is None:
                return None
            start, end = offset + found.dest_start, offset + found.dest_end
            if self._free(start, end):
                return start, end
            offset = end
        return None

    def locate(self, span: str) -> Located | None:
        needle = fold(span)
        if len(needle) < MIN_CHARS:
            return None
        found = self._exact(needle) or self._fuzzy(needle)
        if found is None:
            return None
        self._used.append(found)
        start, end = self.folded.span(*found)
        text = self.piece.text
        while start > 0 and text[start - 1].isalnum() and text[start].isalnum():
            start -= 1
        while end < len(text) and text[end - 1].isalnum() and text[end].isalnum():
            end += 1
        page, bbox = self.place(start, end)
        return Located(start, end, normalize_ws(text[start:end]), page, bbox)

    def place(self, start: int, end: int) -> tuple[int | None, BBox | None]:
        """Page of the first block the span touches and the union of its blocks on that page."""
        touched = [self._blocks[bid] for bid, b_start, b_end in self.piece.block_spans
                   if b_start < end and b_end > start]
        if not touched:
            return None, None
        page = touched[0].page
        boxes = [b.bbox for b in touched if b.page == page]
        return page, tuple(round(v, 2) for v in union(boxes))


def locate_all(piece: Piece, spans: Sequence[str]) -> list[Located | None]:
    locator = Locator(piece)
    return [locator.locate(span) for span in spans]
