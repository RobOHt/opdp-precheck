"""Piece level checks: are the label's most serious risks communicated, and is the indication complete?

The risks are the boxed warning and each Warnings and Precautions subsection. A keyword measure says
whether each risk's heading words appear in the piece; in llm mode the model then reads the piece, because
consumer pieces say "may harm your unborn baby" where the label says "Embryo-Fetal Toxicity". A model's
"present" is kept only when the words it quotes are really in the piece.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict
from rapidfuzz import fuzz, process

from ..checks import lexicons as lx
from ..checks.numbers import extract, matches, prepare
from ..labels.spl import (
    BOXED_WARNING_CODE,
    INDICATIONS_CODE,
    WARNINGS_PRECAUTIONS_CODE,
    descendants,
    indication_text,
    sections_with_code,
)
from ..models import Finding, Label, Link, Measurement, Passage, Piece, anchor_id
from ..retrieve.tokenize import tokenize
from ..text import fold, normalize_ws
from . import prompts

MENTION_SHARE = 0.6
NO_STATEMENT = "an indication statement"
GENERIC_WORDS = frozenset({"warning", "precaution", "risk", "boxed", "including", "other", "use", "patient"})
_FIRST_SENTENCE = re.compile(r"^(.+?[.;])(?:\s|$)")
# Text within one sentence: a period only ends it when no digit follows ("88.2 pounds" stays whole).
_IN_SENTENCE = r"(?:[^.]|\.(?=\d))*"
_INDICATION_STATEMENT = re.compile(
    rf"{_IN_SENTENCE}\b(?:is|are)\s+(?:a\s+)?prescription\s+medicine\s+(?:used\s+)?(?:to\s+treat|for)\b"
    rf"{_IN_SENTENCE}\.?|{_IN_SENTENCE}\bindicated\s+(?:for|to)\b{_IN_SENTENCE}\.?|"
    rf"{_IN_SENTENCE}\bis\s+used\s+to\s+treat\b{_IN_SENTENCE}\.?", re.IGNORECASE)


@dataclass(frozen=True)
class Risk:
    key: str             # "R1", ...
    section_id: str
    title: str
    first_sentence: str
    passage: Passage | None
    boxed: bool


class _RiskItem(BaseModel):
    model_config = ConfigDict(extra="ignore")
    risk: str
    present: bool
    piece_quote: str | None = None


class _Prominence(BaseModel):
    model_config = ConfigDict(extra="ignore")
    comparable: bool = True
    note: str = ""


class _Indication(BaseModel):
    model_config = ConfigDict(extra="ignore")
    statement: str | None = None
    missing: list[str] = []
    message: str = ""


class RiskOutput(BaseModel):
    model_config = ConfigDict(extra="ignore")
    risks: list[_RiskItem]
    prominence: _Prominence = _Prominence()
    indication: _Indication = _Indication()


def _first_passage(label: Label, section_id: str) -> Passage | None:
    ids = descendants(label, section_id)
    return next((p for p in label.passages if p.section_id in ids and p.kind in ("paragraph", "list_item")), None)


def _first_sentence(text: str) -> str:
    match = _FIRST_SENTENCE.match(text)
    sentence = match.group(1) if match else text
    return sentence[:240]


def label_risks(label: Label) -> list[Risk]:
    risks: list[Risk] = []

    def add(section_id: str, title: str, boxed: bool) -> None:
        passage = _first_passage(label, section_id)
        risks.append(Risk(key=f"R{len(risks) + 1}", section_id=section_id, title=title,
                          first_sentence=_first_sentence(passage.text) if passage else "", passage=passage,
                          boxed=boxed))

    for section in sections_with_code(label, BOXED_WARNING_CODE):
        add(section.id, section.title or "BOXED WARNING", True)
    for wp in sections_with_code(label, WARNINGS_PRECAUTIONS_CODE):
        children = [s for s in label.sections if s.parent_id == wp.id]
        for child in children or [wp]:
            add(child.id, child.title, False)
    return risks


def _content_tokens(title: str) -> set[str]:
    return {t for t in tokenize(title) if not t[0].isdigit() and t not in GENERIC_WORDS}


def _in_piece_tokens(word: str, piece_tokens: set[str]) -> bool:
    """Exact token, or for longer words a near match that absorbs OCR slips ("infusion" read as "infusian")."""
    if word in piece_tokens:
        return True
    return len(word) >= 5 and process.extractOne(word, piece_tokens, scorer=fuzz.ratio, score_cutoff=85) is not None


def mentioned(risk: Risk, piece_tokens: set[str]) -> bool:
    """Keyword measure: do most content words of the risk heading appear in the piece?"""
    words = _content_tokens(re.sub(r"^\s*[\d.\s]+", "", risk.title))
    if not words:
        return True
    return sum(_in_piece_tokens(w, piece_tokens) for w in words) / len(words) >= MENTION_SHARE


def in_piece(piece: Piece, quote: str | None) -> bool:
    if not quote or len(quote.strip()) < 6:
        return False
    needle, hay = fold(quote), fold(piece.text)
    return needle in hay or fuzz.partial_ratio(needle, hay) >= 90


def indication_statement(piece: Piece) -> str | None:
    match = _INDICATION_STATEMENT.search(normalize_ws(piece.text))
    return normalize_ws(match.group(0)) if match else None


def missing_indication_terms(label_indication: str, statement: str | None) -> list[str]:
    """Rules mode: limiting terms of Indications and Usage that the piece's statement does not carry."""
    if not label_indication:
        return []
    if statement is None:
        return [NO_STATEMENT]
    ind, stm = prepare(label_indication), prepare(statement)
    missing: list[str] = []
    for table in (lx.AGE_TERMS, lx.SEVERITY_TERMS, lx.LINE_TERMS):
        for name, pattern in table.items():
            if re.search(pattern, ind, re.IGNORECASE) and not re.search(pattern, stm, re.IGNORECASE):
                missing.append(name)
    ind_prior = {m.group(1) for m in lx.PRIOR_COUNT.finditer(ind)}
    stm_prior = {m.group(1) for m in lx.PRIOR_COUNT.finditer(stm)}
    missing.extend(f"at least {n} prior therapies" for n in sorted(ind_prior - stm_prior))
    stm_weights = [f for f in extract(statement) if f.kind == "weight"]
    for fact in (f for f in extract(label_indication) if f.kind == "weight"):
        if not matches(fact, stm_weights, set()):
            missing.append(f"weight limit {fact.raw}")
    if re.search(r"limitations?\s+of\s+use", label_indication, re.IGNORECASE) and \
            not re.search(r"limitations?\s+of\s+use|not\s+(?:for|indicated|approved)", statement, re.IGNORECASE):
        missing.append("limitations of use")
    return missing


def build_prompt(label: Label, piece: Piece, risks: list[Risk]) -> str:
    lines = [f"{r.key}. {r.title}" + (f' First sentence: "{r.first_sentence}"' if r.first_sentence else "")
             for r in risks]
    return prompts.RISK_PROMPT.format(
        brand=label.brand, generic=label.generic or "generic name not listed",
        indication=indication_text(label) or "Not found in the label.",
        risks="\n".join(lines) or "None listed.", text=piece.text)


def _risk_link(label: Label, titles: dict[str, str], passage: Passage, rank: int, quote: str | None) -> Link:
    return Link(anchor=anchor_id(label.setid, label.version, passage.id), passage_id=passage.id,
                section_id=passage.section_id, section_title=titles.get(passage.section_id, ""), rank=rank,
                score=0.0, quote=quote)


def risk_findings(label: Label, risks: list[Risk], present: dict[str, bool], measurements: list[Measurement],
                  *, prominence: _Prominence | None, judged_by_model: bool) -> list[Finding]:
    """At most one risk_omitted finding. Finding ids are assigned when the report is assembled."""
    titles = {s.id: s.title for s in label.sections}
    omitted = [r for r in risks if not present.get(r.key, True)]
    findings: list[Finding] = []
    if omitted:
        names = [r.title for r in omitted]
        message = (f"The piece does not communicate {', '.join(names)} from the PI"
                   f"{', including the boxed warning' if any(r.boxed for r in omitted) else ''}, "
                   "so it omits material risk information.")
        if prominence is not None and not prominence.comparable and prominence.note:
            message += f" {prominence.note}"
        evidence = [_risk_link(label, titles, r.passage, i, r.first_sentence or None)
                    for i, r in enumerate((r for r in omitted if r.passage), start=1)]
        findings.append(Finding(
            id="", claim_id=None, verdict="risk_omitted", categories=["RISK"],
            severity="must_fix" if judged_by_model or any(r.boxed for r in omitted) else "review",
            message=message, measurements=measurements, evidence=evidence, omitted=names))
    return findings


def indication_finding(label: Label, missing: list[str], message: str) -> Finding | None:
    if not missing:
        return None
    titles = {s.id: s.title for s in label.sections}
    passages = [p for s in sections_with_code(label, INDICATIONS_CODE)
                for p in label.passages if p.section_id in descendants(label, s.id) and p.kind == "paragraph"]
    evidence = [_risk_link(label, titles, passages[0], 1, _first_sentence(passages[0].text))] if passages else []
    if message:
        text = message
    elif missing == [NO_STATEMENT]:
        text = "The piece makes claims about the drug but does not state its approved indication from the PI."
    else:
        text = f"The piece's indication statement leaves out {', '.join(missing)} from the PI's Indications and Usage."
    return Finding(id="", claim_id=None, verdict="indication_incomplete", categories=["IND"],
                   severity="review", message=text,
                   measurements=[Measurement(check="indication_scope", status="flag",
                                             detail=f"Missing or broadened: {'; '.join(missing)}"[:400])],
                   evidence=evidence)
