"""Page layout helpers: text quality, box overlap and reading order.

Reading order uses recursive XY-cut: split the boxes at the widest band of empty space that runs across
the whole region, horizontally or vertically, and recurse into each side (top before bottom, left before
right). A two column safety block is read one column at a time because the gutter between the columns
is the widest empty band in that region, while a full width heading above the columns stops a vertical
cut from slicing the page in two.
"""
from __future__ import annotations

import re
from collections.abc import Sequence

from ..models import BBox

_TOKEN = re.compile(r"[A-Za-z][A-Za-z'\u2019-]*[A-Za-z]|\d+(?:[.,]\d+)*%?")
_VOWEL = re.compile(r"[aeiouy]")
_TRIPLE = re.compile(r"(.)\1\1")


def plausible_words(text: str) -> int:
    """Count tokens that look like real words.

    Used to compare two readings of the same page (a PDF text layer and OCR). Missing words lower the
    count; garbage fragments ("nod r e eo") do not raise it because single letters, vowel-less fragments,
    tripled letters and implausibly long runs are not counted. Numbers are not counted: a broken font
    layer is often full of stray digits.
    """
    count = 0
    for token in _TOKEN.findall(text):
        if token[0].isdigit():
            continue
        low = token.lower()
        if 2 <= len(low) <= 20 and _VOWEL.search(low) and not _TRIPLE.search(low):
            count += 1
    return count


# Relative letter frequencies of English text (percent).
_ENGLISH = {"e": 12.7, "t": 9.1, "a": 8.2, "o": 7.5, "i": 7.0, "n": 6.7, "s": 6.3, "h": 6.1, "r": 6.0,
            "d": 4.3, "l": 4.0, "c": 2.8, "u": 2.8, "m": 2.4, "w": 2.4, "f": 2.2, "g": 2.0, "y": 2.0,
            "p": 1.9, "b": 1.5, "v": 1.0, "k": 0.8, "j": 0.15, "x": 0.15, "q": 0.1, "z": 0.07}
_ENGLISH_NORM = sum(v * v for v in _ENGLISH.values()) ** 0.5
MIN_LETTERS = 200        # below this a letter count is too small to judge the language
MIN_ENGLISH = 0.8        # real English pages score 0.95 or more; a shifted font encoding about 0.5


def english_similarity(text: str) -> float | None:
    """Cosine similarity of the text's letter frequencies to English, or None for short text.

    Catches text layers whose font encoding is scrambled (characters that map to the wrong letters, for
    example every letter shifted by three): they have plenty of characters and vowel-bearing "words", but
    their letter distribution is far from English.
    """
    counts: dict[str, int] = {}
    for ch in text.lower():
        if "a" <= ch <= "z":
            counts[ch] = counts.get(ch, 0) + 1
    total = sum(counts.values())
    if total < MIN_LETTERS:
        return None
    dot = sum(counts.get(letter, 0) * weight for letter, weight in _ENGLISH.items())
    norm = sum(v * v for v in counts.values()) ** 0.5
    return dot / (norm * _ENGLISH_NORM)


def text_quality(text: str) -> int:
    """Plausible word count, or 0 when the text is long enough to judge and is not English."""
    similarity = english_similarity(text)
    if similarity is not None and similarity < MIN_ENGLISH:
        return 0
    return plausible_words(text)


def area(box: BBox) -> float:
    return max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1])


def intersection(a: BBox, b: BBox) -> float:
    return area((max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])))


def containment(a: BBox, b: BBox) -> float:
    """Share of the smaller box that lies inside the other one (0 to 1)."""
    smaller = min(area(a), area(b))
    return intersection(a, b) / smaller if smaller > 0 else 0.0


def union(boxes: Sequence[BBox]) -> BBox:
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def _gaps(intervals: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Empty bands between the merged intervals, as (start, end)."""
    out: list[tuple[float, float]] = []
    ordered = sorted(intervals)
    reach = ordered[0][1]
    for start, end in ordered[1:]:
        if start > reach:
            out.append((reach, start))
        reach = max(reach, end)
    return out


def reading_order(boxes: Sequence[BBox], *, min_gap: float = 1.5) -> list[int]:
    """Indices of `boxes` in reading order (see module docstring)."""

    def cut(idx: list[int]) -> list[int]:
        if len(idx) <= 1:
            return idx
        y_gaps = _gaps([(boxes[i][1], boxes[i][3]) for i in idx])
        x_gaps = _gaps([(boxes[i][0], boxes[i][2]) for i in idx])
        best_y = max(y_gaps, key=lambda g: g[1] - g[0], default=None)
        best_x = max(x_gaps, key=lambda g: g[1] - g[0], default=None)
        size_y = best_y[1] - best_y[0] if best_y else 0.0
        size_x = best_x[1] - best_x[0] if best_x else 0.0
        if max(size_y, size_x) < min_gap:
            return sorted(idx, key=lambda i: (boxes[i][1], boxes[i][0]))
        if size_y >= size_x and best_y is not None:
            first = [i for i in idx if boxes[i][3] <= best_y[0]]
        else:
            assert best_x is not None
            first = [i for i in idx if boxes[i][2] <= best_x[0]]
        chosen = set(first)
        return cut(first) + cut([i for i in idx if i not in chosen])

    return cut(list(range(len(boxes))))
