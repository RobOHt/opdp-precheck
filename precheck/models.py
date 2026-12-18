"""Data contracts shared by every part of the repository (docs/DESIGN.md section 3).

This module is the single source of truth for the JSON shapes on disk and over HTTP. Every model
forbids extra keys so a typo in a producer fails loudly instead of silently dropping data.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Category = Literal["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"]
"""OPDP violation categories.

EFF overstated efficacy, RISK omitted or minimized risk, SEC secondary/subgroup/post hoc/single arm/open
label data, QNT misleading quantitative presentation, MS TV major statement not clear/conspicuous/neutral,
IND broadened or incomplete indication, QOL unsupported quality of life or PRO claim, SUP unsubstantiated
superiority/comparison/"only"/"first", ADM misleading administration/convenience/mechanism, PRE promotion
of an investigational drug.
"""

CATEGORIES: tuple[Category, ...] = ("EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER")

Verdict = Literal[
    "supported", "overstated", "unsupported", "needs_other_reference",
    "risk_omitted", "indication_incomplete", "not_assessed",
]
Severity = Literal["must_fix", "review", "pass"]
ClaimKind = Literal[
    "efficacy", "safety", "dosing", "administration", "mechanism", "indication",
    "comparative", "quality_of_life", "other",
]
BBox = tuple[float, float, float, float]
"""x0, y0, x1, y1 in PDF points, origin top left."""


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ---------------------------------------------------------------- 3.1 Label

class Section(_Model):
    id: str                 # SPL <section ID="...">; "sec-<n>" (document order) when missing
    code: str | None        # LOINC code, e.g. "34092-7" Clinical Studies
    code_name: str | None   # LOINC displayName
    title: str              # as printed, e.g. "5.3 Liver Injury"
    number: str | None      # "5.3" when the title starts with a number
    parent_id: str | None
    level: int              # 1 for top level sections


class Passage(_Model):
    id: str                 # f"{section_id}#p{ordinal}"
    section_id: str
    kind: Literal["paragraph", "list_item", "table_row", "table", "highlights"]
    text: str               # whitespace normalized, no markup
    ordinal: int            # order within the section


class Label(_Model):
    setid: str
    version: int
    effective_date: str     # YYYYMMDD from <effectiveTime>
    published_date: str | None  # DailyMed history published date, YYYY-MM-DD
    title: str
    brand: str
    generic: str | None
    source_url: str         # the exact URL the XML came from
    sections: list[Section]
    passages: list[Passage]


def anchor_id(setid: str, version: int, passage_id: str) -> str:
    """Anchor id for a passage, used everywhere outside the Label."""
    return f"{setid}:v{version}:{passage_id}"


# ---------------------------------------------------------------- 3.2 Piece

class PageInfo(_Model):
    index: int              # 0 based
    width: float            # PDF points
    height: float
    source: Literal["text_layer", "ocr", "mixed"]
    image: str | None       # relative path to a rendered JPEG, if rendered


class TextBlock(_Model):
    id: str                 # "b<page>-<n>"
    page: int
    bbox: BBox
    text: str
    source: Literal["text_layer", "ocr"]
    confidence: float | None


class Piece(_Model):
    id: str                 # first 16 hex chars of sha256(file bytes)
    filename: str
    media_type: str
    pages: list[PageInfo]
    blocks: list[TextBlock]
    text: str               # blocks in reading order joined with "\n"
    block_spans: list[tuple[str, int, int]]   # (block_id, start, end) char offsets into text


# ---------------------------------------------------------------- 3.3 Claims, links, findings, report

class Claim(_Model):
    id: str                 # "c1", "c2", ...
    text: str               # verbatim span of piece.text (whitespace normalized)
    start: int              # char offset into piece.text, -1 if it could not be located
    end: int
    page: int | None
    bbox: BBox | None       # union of the blocks the span touches
    kind: ClaimKind


class Link(_Model):
    anchor: str             # f"{setid}:v{version}:{passage_id}"
    passage_id: str
    section_id: str
    section_title: str
    rank: int               # 1 = best
    score: float            # retrieval score after fusion (higher is better)
    quote: str | None       # verbatim substring of the passage text, None for retrieval only links


class Measurement(_Model):
    check: str              # e.g. "numbers_match", "exclusivity_language", ...
    status: Literal["pass", "flag", "info"]
    detail: str


class Finding(_Model):
    id: str                 # "f1", ...
    claim_id: str | None    # None for piece level findings
    verdict: Verdict
    categories: list[Category]
    severity: Severity
    message: str            # one or two plain sentences in OPDP's terms
    measurements: list[Measurement]
    evidence: list[Link]    # cited passages first (quotes verified verbatim), then retrieval only links
    omitted: list[str] = Field(default_factory=list)  # risk_omitted: label risks missing from the piece
    suggestion: str | None = None   # optional compliant rewording


class RunInfo(_Model):
    run_id: str
    pipeline_version: str
    mode: Literal["rules", "llm"]
    provider: str | None    # "claude_cli", "anthropic", "replay", None
    model: str | None
    started_at: str         # ISO 8601
    duration_ms: int
    llm_calls: int
    cost_usd: float | None
    steps: list[str]        # node names in execution order, including retries


class Report(_Model):
    run: RunInfo
    piece_id: str
    label: dict             # {"setid","version","effective_date","title","brand"}
    claims: list[Claim]
    findings: list[Finding]
    summary: dict           # {"must_fix": int, "review": int, "pass": int, "by_category": {code: int}}


# ---------------------------------------------------------------- 3.4 Gold set

class GoldLetter(_Model):
    letter_id: str          # "<YYYY-MM-DD>_<BRAND>_<fda media id or slug>"
    date: str               # YYYY-MM-DD issued
    letter_type: Literal["untitled", "warning"]
    company: str
    brand: str
    generic: str | None
    letter_url: str
    material_type: str
    material_description: str
    exhibit_urls: list[str]
    exhibit_files: list[str]        # repo relative paths under data/cases/<letter_id>/
    exhibit_text_layer: bool | None
    label: dict | None      # {"setid","version","published_date","effective_date","path"}
    in_scope: bool
    scope_note: str
    categories: list[Category]


class GoldRecord(_Model):
    record_id: str          # f"{letter_id}#r{n}"
    letter_id: str
    record_kind: Literal["claim", "omission", "presentation"]
    claim_text: str | None
    location: str | None
    categories: list[Category]
    fda_reasoning: str
    fda_quote: str
    label_sections_cited: list[str]
    label_section_ids: list[str]
    omitted_risks: list[str]
    checkable_from_label: bool
    needs_other_reference: bool
    verified: dict          # {"claim_in_letter": bool|None, "quote_in_letter": bool, "claim_in_exhibit": bool|None}


class Control(_Model):
    control_id: str
    letter_id: str | None
    setid: str
    version: int
    kind: Literal["label_faithful", "repaired_pair"]
    text: str
    pair_of: str | None
    support_passage_ids: list[str]
    support_quote: str
    author: str
    reviewer: str | None
    review_note: str | None


# ---------------------------------------------------------------- 3.5 Case manifest

class CaseManifest(_Model):
    """data/cases/<letter_id>/case.json"""

    letter: GoldLetter
    records: list[GoldRecord]
    piece: Piece | None
    label_path: str | None
