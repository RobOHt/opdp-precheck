"""Claim judgment: batched model calls in llm mode, fixed rules over the measurements in rules mode."""
from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator

from ..checks import CATEGORY_HINTS
from ..labels.spl import boxed_warning_text, indication_text
from ..models import CATEGORIES, Category, Claim, Label, Measurement, Passage, Piece, Severity
from ..retrieve import Hit
from ..retrieve.tokenize import tokenize
from ..text import normalize_ws
from . import prompts

BATCH_SIZE = 8
MAX_RELATED = 5   # passages anchored by figures or trial name, then label time points
PASSAGE_DISPLAY_CHARS = 2000
CONTEXT_CHARS = 160

JudgeVerdict = Literal["supported", "overstated", "unsupported", "needs_other_reference", "not_assessed"]


@dataclass
class ClaimContext:
    claim: Claim
    hits: list[Hit]
    measurements: list[Measurement] = field(default_factory=list)
    related: list[str] = field(default_factory=list)   # extra passage ids the checks pointed to
    context: list[str] = field(default_factory=list)   # lead paragraphs of the linked passages' sections
    more: list[str] = field(default_factory=list)      # passages found on a second look, clause by clause


class Evidence(BaseModel):
    model_config = ConfigDict(extra="ignore")
    passage: str
    quote: str


class Judgment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    claim_id: str
    verdict: JudgeVerdict
    severity: Severity | None = None   # the judge's severity per the rubric; None in rules mode
    categories: list[Category] = []
    evidence: list[Evidence] = []
    message: str
    suggestion: str | None = None

    @field_validator("verdict", mode="before")
    @classmethod
    def _verdict(cls, value: object) -> object:
        return re.sub(r"[\s-]+", "_", value.strip().lower()) if isinstance(value, str) else value

    @field_validator("severity", mode="before")
    @classmethod
    def _severity(cls, value: object) -> object:
        if not isinstance(value, str):
            return None
        value = re.sub(r"[\s-]+", "_", value.strip().lower())
        return value if value in ("must_fix", "review", "pass") else None

    @field_validator("categories", mode="before")
    @classmethod
    def _categories(cls, value: object) -> object:
        if not isinstance(value, list):
            return []
        codes = [str(v).strip().upper() for v in value]
        return [c for c in dict.fromkeys(codes) if c in CATEGORIES]

    @field_validator("suggestion", mode="before")
    @classmethod
    def _suggestion(cls, value: object) -> object:
        if isinstance(value, str) and value.strip().lower() in ("", "null", "none", "n/a"):
            return None
        return value


class _JudgeOutput(BaseModel):
    model_config = ConfigDict(extra="ignore")
    judgments: list[Judgment]


@dataclass
class Batch:
    claims: list[ClaimContext]
    handles: dict[str, str]          # "P1" -> passage id
    prompt: str


def batches(contexts: Sequence[ClaimContext], size: int = BATCH_SIZE) -> list[list[ClaimContext]]:
    return [list(contexts[i:i + size]) for i in range(0, len(contexts), size)]


def _nearby(piece: Piece, claim: Claim) -> tuple[str, str]:
    if claim.start < 0:
        return "", ""
    before = normalize_ws(piece.text[max(0, claim.start - CONTEXT_CHARS):claim.start])
    after = normalize_ws(piece.text[claim.end:claim.end + CONTEXT_CHARS])
    return before, after


def build_batch(label: Label, piece: Piece, contexts: list[ClaimContext], passages: dict[str, Passage],
                titles: dict[str, str], note: str = "") -> Batch:
    handles: dict[str, str] = {}
    by_passage: dict[str, str] = {}
    claim_lines: list[str] = []
    for ctx in contexts:
        ids = [h.passage.id for h in ctx.hits] + ctx.related[:MAX_RELATED] + ctx.context + ctx.more
        mine = []
        for pid in dict.fromkeys(ids):
            if pid not in passages:
                continue
            if pid not in by_passage:
                handle = f"P{len(handles) + 1}"
                handles[handle] = pid
                by_passage[pid] = handle
            mine.append(by_passage[pid])
        before, after = _nearby(piece, ctx.claim)
        page = f", page {ctx.claim.page + 1}" if ctx.claim.page is not None else ""
        lines = [f'Claim {ctx.claim.id} ({ctx.claim.kind}{page}): "{ctx.claim.text}"']
        if before or after:
            lines.append(f'  Nearby text: "...{before}" [CLAIM] "{after}..."')
        if ctx.measurements:
            lines.append("  Measurements:")
            lines.extend(f"   - {m.check} ({m.status}): {m.detail}" for m in ctx.measurements)
        lines.append(f"  Passages to consider: {', '.join(mine) if mine else 'none retrieved'}")
        claim_lines.append("\n".join(lines))
    passage_lines = []
    for handle, pid in handles.items():
        text = passages[pid].text
        if len(text) > PASSAGE_DISPLAY_CHARS:
            text = text[:PASSAGE_DISPLAY_CHARS] + " [...]"
        passage_lines.append(f"[{handle}] ({titles.get(passages[pid].section_id, '')}) {text}")
    prompt = prompts.JUDGE_PROMPT.format(
        brand=label.brand, generic=label.generic or "generic name not listed",
        indication=_indication(label), boxed_warning=boxed_warning_text(label) or "None.",
        passages="\n\n".join(passage_lines) or "None retrieved.", claims="\n\n".join(claim_lines))
    if note:
        prompt = f"{prompt}\n\n{note}"
    return Batch(claims=contexts, handles=handles, prompt=prompt)


def _indication(label: Label) -> str:
    return indication_text(label) or "Not found in the label."


def make_validator(batch: Batch):
    wanted = [ctx.claim.id for ctx in batch.claims]

    def validate(data: object) -> dict[str, Judgment]:
        if isinstance(data, list):
            data = {"judgments": data}
        output = _JudgeOutput.model_validate(data)
        by_id = {j.claim_id: j for j in output.judgments}
        missing = [cid for cid in wanted if cid not in by_id]
        if missing:
            raise ValueError(f"no judgment for claims {', '.join(missing)}; judge every claim listed")
        return {cid: by_id[cid] for cid in wanted}

    return validate


# ---------------------------------------------------------------- rules mode

_SENTENCE = re.compile(r"(?<=[.;])\s+(?=[A-Z(\[])|\s+\|\|\s+")


def best_quote(passage_text: str, claim_text: str) -> str:
    """The sentence (or table row) of the passage that shares the most tokens with the claim."""
    wanted = set(tokenize(claim_text))
    parts = [p for p in _SENTENCE.split(passage_text) if p.strip()]
    best = max(parts, key=lambda p: (len(wanted & set(tokenize(p))), -len(p)), default=passage_text)
    return best.strip()[:300]


def judge_rules(ctx: ClaimContext) -> Judgment:
    """Fixed mapping from measurements to a verdict (no model)."""
    flags = [m for m in ctx.measurements if m.status == "flag"]
    flagged = {m.check for m in flags}
    numbers_pass = any(m.check == "numbers_match" and m.status == "pass" for m in ctx.measurements)
    categories: list[Category] = list(dict.fromkeys(CATEGORY_HINTS[m.check] for m in flags))  # type: ignore[misc]
    top = ctx.hits[0].passage if ctx.hits else None
    evidence = [Evidence(passage=top.id, quote=best_quote(top.text, ctx.claim.text))] if top else []
    if flagged & {"exclusivity_language", "comparative_without_h2h"} and not flagged - {
            "exclusivity_language", "comparative_without_h2h", "pro_claim"}:
        return Judgment(claim_id=ctx.claim.id, verdict="needs_other_reference", categories=categories,
                        evidence=[], message=f"Rules check: {flags[0].detail}")
    if "numbers_match" in flagged:
        return Judgment(claim_id=ctx.claim.id, verdict="unsupported", categories=categories, evidence=evidence,
                        message=f"Rules check: {next(m.detail for m in flags if m.check == 'numbers_match')}")
    if flags:
        return Judgment(claim_id=ctx.claim.id, verdict="overstated", categories=categories, evidence=evidence,
                        message=f"Rules check: {flags[0].detail}")
    if numbers_pass and evidence:
        return Judgment(claim_id=ctx.claim.id, verdict="supported", categories=[], evidence=evidence,
                        message="Rules check: every figure in the claim appears in the linked label passages.")
    return Judgment(claim_id=ctx.claim.id, verdict="not_assessed", categories=[], evidence=[],
                    message="Rules check: no measurement applies; a reviewer or the model judge must assess it.")
