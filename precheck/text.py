"""Text normalization shared by the label parser, the piece loader, claim location and quote checks.

Two levels:

* `normalize_ws` collapses whitespace. It is what "whitespace normalized" means in the data contracts.
* `fold` is the canonical form for verbatim comparisons: Unicode compatibility forms, curly quotes and
  dashes mapped to ASCII, trademark signs and soft hyphens removed, whitespace collapsed, case folded.
  Two strings that fold to the same text are the same words with the same punctuation.

`FoldedText` keeps a map from folded offsets back to the original string, so a match found in the
folded form can be reported as an exact span of the original.
"""
from __future__ import annotations

import re
import unicodedata

_WS = re.compile(r"\s+")

QUOTES = {
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "\u2032": "'",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u2033": '"', "\u00ab": '"', "\u00bb": '"',
}
DASHES = {
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-", "\u2015": "-", "\u2212": "-",
}
# Removed entirely: soft hyphen, trademark, registered, copyright, service mark, zero width characters.
DROPPED = frozenset({"\u00ad", "\u2122", "\u00ae", "\u00a9", "\u2120", "\u200b", "\u200c", "\u200d", "\ufeff"})


def normalize_ws(text: str) -> str:
    """Collapse every run of whitespace (including newlines) to one space and strip the ends."""
    return _WS.sub(" ", text).strip()


def _fold_char(ch: str) -> str:
    if ch in DROPPED:
        return ""
    mapped = QUOTES.get(ch) or DASHES.get(ch)
    if mapped is not None:
        return mapped
    if ch.isspace():
        return " "
    return unicodedata.normalize("NFKC", ch).casefold()


class FoldedText:
    """The folded form of a string plus a map from each folded character to its source index."""

    __slots__ = ("_src", "original", "text")

    def __init__(self, original: str) -> None:
        self.original = original
        chars: list[str] = []
        src: list[int] = []
        for i, ch in enumerate(original):
            folded = _fold_char(ch)
            for out in folded:
                if out == " " and (not chars or chars[-1] == " "):
                    continue  # collapse whitespace runs and drop leading whitespace
                chars.append(out)
                src.append(i)
        while chars and chars[-1] == " ":
            chars.pop()
            src.pop()
        self.text = "".join(chars)
        self._src = src

    def span(self, start: int, end: int) -> tuple[int, int]:
        """Map a folded half-open range to the half-open range of the original string."""
        if not 0 <= start < end <= len(self.text):
            raise ValueError(f"bad folded range {start}:{end} for length {len(self.text)}")
        return self._src[start], self._src[end - 1] + 1

    def find(self, needle: str, start: int = 0) -> tuple[int, int] | None:
        """Find `needle` (any form; it is folded here) and return the original span, or None."""
        folded = fold(needle)
        if not folded:
            return None
        pos = self.text.find(folded, start)
        if pos < 0:
            return None
        return self.span(pos, pos + len(folded))

    def folded_offset(self, original_index: int) -> int:
        """Index of the first folded character that comes from `original_index` or later."""
        lo, hi = 0, len(self._src)
        while lo < hi:
            mid = (lo + hi) // 2
            if self._src[mid] < original_index:
                lo = mid + 1
            else:
                hi = mid
        return lo


def fold(text: str) -> str:
    """Canonical form for verbatim comparison (see module docstring)."""
    return FoldedText(text).text


def contains_verbatim(haystack: str, needle: str) -> bool:
    """True if `needle` appears in `haystack` after folding both."""
    folded = fold(needle)
    return bool(folded) and folded in fold(haystack)
