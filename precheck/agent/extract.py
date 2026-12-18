"""Claim extraction: the model in llm mode, sentence rules in rules mode."""
from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict, field_validator

from ..llm import Budget, LLMProvider, call_validated
from ..models import Claim, ClaimKind, Label, Piece
from ..text import normalize_ws
from . import prompts
from .locate import Locator

CHUNK_CHARS = 24_000   # longer pieces are sent page by page (several pages per call when they fit)
_KINDS = set(get_args(ClaimKind))


class _ExtractedClaim(BaseModel):
    model_config = ConfigDict(extra="ignore")
    text: str
    kind: str = "other"

    @field_validator("kind")
    @classmethod
    def _known_kind(cls, value: str) -> str:
        value = value.strip().lower().replace(" ", "_")
        return value if value in _KINDS else "other"


class _Extraction(BaseModel):
    model_config = ConfigDict(extra="ignore")
    claims: list[_ExtractedClaim]


def _chunks(piece: Piece) -> list[tuple[str, str]]:
    """(description, text) chunks of whole pages, each under CHUNK_CHARS when possible."""
    pages: dict[int, list[str]] = {}
    for block in piece.blocks:
        pages.setdefault(block.page, []).append(block.text)
    out: list[tuple[str, str]] = []
    current: list[str] = []
    first = last = None
    for index in sorted(pages):
        page_text = "\n".join(pages[index])
        if current and len("\n".join(current)) + len(page_text) > CHUNK_CHARS:
            out.append((f"pages {first + 1} to {last + 1}", "\n".join(current)))
            current, first = [], None
        current.append(page_text)
        first = index if first is None else first
        last = index
    if current:
        out.append((f"pages {first + 1} to {last + 1}" if first != last else f"page {first + 1}", "\n".join(current)))
    return out


def extract_llm(piece: Piece, label: Label, provider: LLMProvider, budget: Budget) -> list[tuple[str, str]]:
    """(span, kind) pairs as the model copied them, one call per chunk of pages."""
    found: list[tuple[str, str]] = []
    for description, text in _chunks(piece):
        result = call_validated(
            provider, prompts.EXTRACT_SYSTEM,
            prompts.EXTRACT_PROMPT.format(brand=label.brand, source=f"{piece.filename}, {description}", text=text),
            schema_hint=prompts.EXTRACT_SCHEMA, validate=_Extraction.model_validate, budget=budget,
            max_tokens=8000)
        found.extend((c.text, c.kind) for c in result.claims if c.text.strip())
    return found


# ---------------------------------------------------------------- rules mode

_BOILERPLATE = re.compile(
    r"prescribing information|medication guide|report (?:negative )?side effects|fda\.gov|1-800-|trademark|"
    r"\u00a9|copyright|privacy|cookie|site map|contact us|all rights reserved|for us residents|"
    r"talk to your (?:doctor|healthcare)|ask your doctor|please see", re.IGNORECASE)
_ISI_HEADING = re.compile(r"^(?:important safety information|indications? and usage|indication|"
                          r"what is the most important information)\b", re.IGNORECASE)
_CUES = re.compile(
    r"\d|%|\b(?:respon\w*|remission|improv\w*|reduc\w*|relie\w*|effective\w*|works?|help\w*|fast|rapid|"
    r"lasting|sustained|durable|safe\w*|tolerat\w*|side effects?|better|more|less|fewer|only|first|proven|"
    r"vs\.?|versus|compared|superior|quality of life|symptoms?|clear\w*|free|once|daily|weekly|monthly|"
    r"injection|pill|dose)\b", re.IGNORECASE)


# A line ending in one of these words continues onto a next line that starts with a number
# ("weigh at least" / "88.2 pounds"); a headline followed by a statistic does not.
_OPEN_ENDING = re.compile(r"\b(?:at|least|than|of|in|to|by|and|or|with|for|from|over|under|about|after|"
                          r"before|within|up|nearly|almost|only|just)$", re.IGNORECASE)


def _sentences(piece: Piece) -> list[tuple[int, int]]:
    """(start, end) offsets of sentence-like units in piece.text, stopping at safety and indication blocks."""
    out: list[tuple[int, int]] = []
    text = piece.text
    by_page: dict[int, list[tuple[int, int]]] = {}
    pages = {b.id: b.page for b in piece.blocks}
    for bid, start, end in piece.block_spans:
        by_page.setdefault(pages[bid], []).append((start, end))
    for spans in by_page.values():
        unit_start: int | None = None
        unit_end = 0
        for start, end in spans:
            line = text[start:end]
            if _ISI_HEADING.match(line.strip()):
                break  # the rest of the page is required risk and indication text
            if unit_start is not None:
                prev = text[unit_start:unit_end].rstrip()
                continues = not prev.endswith((".", "!", "?", ":")) and (
                    line[:1].islower() or (line[:1].isdigit() and _OPEN_ENDING.search(prev) is not None))
                if not continues:
                    out.append((unit_start, unit_end))
                    unit_start = None
            if unit_start is None:
                unit_start = start
            unit_end = end
        if unit_start is not None:
            out.append((unit_start, unit_end))
    # split units that hold several full sentences
    split: list[tuple[int, int]] = []
    for start, end in out:
        cursor = start
        for m in re.finditer(r"(?<=[.!?])\s+(?=[A-Z])", text[start:end]):
            split.append((cursor, start + m.start()))
            cursor = start + m.end()
        split.append((cursor, end))
    return split


def extract_rules(piece: Piece) -> list[tuple[int, int, str]]:
    """(start, end, kind) of sentences that look like claims."""
    out = []
    for start, end in _sentences(piece):
        sentence = normalize_ws(piece.text[start:end])
        words = len(sentence.split())
        if words < 4 or words > 60 or _BOILERPLATE.search(sentence) or not _CUES.search(sentence):
            continue
        out.append((start, end, guess_kind(sentence)))
    return out


def guess_kind(sentence: str) -> Literal["efficacy", "safety", "dosing", "administration", "comparative",
                                         "quality_of_life", "other"]:
    s = sentence.lower()
    if re.search(r"\b(?:vs\.?|versus|compared|superior|better than|only|first)\b", s):
        return "comparative"
    if re.search(r"\b(?:safe\w*|tolerat\w*|side effects?|adverse)\b", s):
        return "safety"
    if re.search(r"\b(?:dose|dosing|mg)\b", s):
        return "dosing"
    if re.search(r"\b(?:injection|infusion|pill|once|daily|weekly|monthly|at home)\b", s):
        return "administration"
    if re.search(r"\b(?:quality of life|feel|everyday|daily life|symptoms?)\b", s):
        return "quality_of_life"
    if re.search(r"\d|%|respon|remission|improv|reduc|effective", s):
        return "efficacy"
    return "other"


def build_claims(piece: Piece, spans: Sequence[tuple[str, str]]) -> tuple[list[Claim], int]:
    """Locate model spans in the piece; returns claims in reading order and the number dropped."""
    locator = Locator(piece)
    located = []
    dropped = 0
    for span, kind in spans:
        hit = locator.locate(span)
        if hit is None:
            dropped += 1
        else:
            located.append((hit, kind))
    located.sort(key=lambda pair: pair[0].start)
    claims = [Claim(id=f"c{i}", text=hit.text, start=hit.start, end=hit.end, page=hit.page, bbox=hit.bbox,
                    kind=kind if kind in _KINDS else "other")
              for i, (hit, kind) in enumerate(located, start=1)]
    return claims, dropped


def claims_from_offsets(piece: Piece, spans: Sequence[tuple[int, int, str]]) -> list[Claim]:
    locator = Locator(piece)
    claims = []
    for i, (start, end, kind) in enumerate(sorted(spans), start=1):
        page, bbox = locator.place(start, end)
        claims.append(Claim(id=f"c{i}", text=normalize_ws(piece.text[start:end]), start=start, end=end,
                            page=page, bbox=bbox, kind=kind))
    return claims
