"""Deterministic measurement checks (docs/DESIGN.md section 4 step 3).

Each check is a pure function `(claim text, CheckContext) -> Measurement | None`; None means the check
does not apply to the claim (a claim without numbers has no `numbers_match`). A "flag" is a reason for a
reviewer, or the judge, to look closer; it is not a verdict.
"""
from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from functools import cached_property

from ..labels.spl import indication_text
from ..models import Label, Measurement
from ..text import normalize_ws
from . import lexicons as lx
from .numbers import Fact, all_numbers, extract, matches, percent_heading, prepare, time_headings

MAX_DETAIL = 400
_SENTENCE = re.compile(r"(?<=[.;])\s+(?=[A-Z(\[])")


# ---------------------------------------------------------------- label facts

@dataclass(frozen=True)
class PassageFacts:
    passage_id: str
    text: str
    facts: tuple[Fact, ...]
    numbers: frozenset[float]
    percent_column: bool = False   # shows percentages as bare numbers under a "%" heading (tables)
    time_units: frozenset[str] = frozenset()   # time units given as headings ("Median (months)")

    def states(self, fact: Fact) -> bool:
        return matches(fact, self.facts, set(self.numbers), self.percent_column, self.time_units)


@dataclass(frozen=True)
class LabelFacts:
    """What the checks need from a label, computed once per run."""

    indication: str
    passages: tuple[PassageFacts, ...]
    timing: tuple[tuple[str, str], ...]   # (passage id, sentence) giving time to response or duration

    @classmethod
    def from_label(cls, label: Label) -> LabelFacts:
        body = [p for p in label.passages if p.kind != "highlights"]
        facts = tuple(PassageFacts(p.id, p.text, tuple(extract(p.text)), frozenset(all_numbers(p.text)),
                                   percent_column=percent_heading(p.text), time_units=time_headings(p.text))
                      for p in body)
        timing: list[tuple[str, str]] = []
        for p in body:
            if p.kind in ("paragraph", "list_item"):
                for sentence in _SENTENCE.split(p.text):
                    if lx.TIMING_SENTENCE.search(sentence) and len(timing) < 6:
                        timing.append((p.id, normalize_ws(sentence)))
        return cls(indication=indication_text(label), passages=facts, timing=tuple(timing))

    @cached_property
    def by_id(self) -> dict[str, PassageFacts]:
        return {p.passage_id: p for p in self.passages}


@dataclass(frozen=True)
class CheckContext:
    passages: Sequence[str]          # texts of the claim's linked passages, best first
    passage_ids: Sequence[str]
    label: LabelFacts
    related: list[str] = field(default_factory=list)   # label passages a check points the judge to


# ---------------------------------------------------------------- helpers

def _find(patterns: list[re.Pattern[str]], text: str, *, negation_guard: bool = False) -> list[str]:
    """Matched phrases as written in `text`, in order; overlapping matches keep the longest."""
    found: list[tuple[int, int]] = []
    for pattern in patterns:
        for m in pattern.finditer(text):
            if negation_guard and lx.NEGATION_BEFORE.search(text[:m.start()]):
                continue
            found.append(m.span())
    kept: list[tuple[int, int]] = []
    for start, end in sorted(found, key=lambda span: (span[0], -(span[1] - span[0]))):
        if all(end <= a or start >= b for a, b in kept):
            kept.append((start, end))
    phrases: dict[str, str] = {}
    for start, end in sorted(kept):
        phrase = normalize_ws(text[start:end])
        phrases.setdefault(phrase.lower(), phrase)
    return list(phrases.values())


def _quote(phrases: Sequence[str]) -> str:
    return ", ".join(f'"{p}"' for p in phrases)


def _clip(text: str, limit: int = 160) -> str:
    text = normalize_ws(text)
    return text if len(text) <= limit else text[: limit - 3].rstrip() + "..."


def _measure(check: str, status: str, detail: str) -> Measurement:
    return Measurement(check=check, status=status, detail=_clip(detail, MAX_DETAIL))


_EXCLUSIVITY = lx.compile_all(lx.EXCLUSIVITY)
_SAFETY = lx.compile_all(lx.ABSOLUTE_SAFETY)
_SUPERLATIVES = lx.compile_all(lx.SUPERLATIVES)
_ONSET = lx.compile_all(lx.ONSET)
_DURABILITY = lx.compile_all(lx.DURABILITY)
_COMPARATIVE = lx.compile_all(lx.COMPARATIVE)
_RESPONDER = lx.compile_all(lx.RESPONDER_SUBSET)
_PRO = lx.compile_all(lx.PRO_LANGUAGE)
_WEAK_CLAIM = lx.compile_all(lx.WEAK_EVIDENCE_CLAIM)
_WEAK_LABEL = lx.compile_all(lx.WEAK_EVIDENCE_LABEL)


# ---------------------------------------------------------------- checks

def numbers_match(claim: str, ctx: CheckContext) -> Measurement | None:
    claim_facts = extract(claim)
    if not claim_facts:
        return None
    linked = [p for pid in ctx.passage_ids if (p := ctx.label.by_id.get(pid)) is not None]
    in_linked: list[str] = []
    elsewhere: list[str] = []
    missing: list[str] = []
    for fact in claim_facts:
        hit = next((p for p in linked if p.states(fact)), None)
        if hit is not None:
            in_linked.append(fact.raw)
            continue
        other = next((p for p in ctx.label.passages if p.states(fact)), None)
        if other is not None:
            elsewhere.append(fact.raw)
            # Durations and doses found elsewhere are worth showing the judge; a bare "50%" somewhere in a
            # long label is usually a coincidence.
            if fact.kind in ("duration", "dose", "weight") and other.passage_id not in ctx.related:
                ctx.related.append(other.passage_id)
        else:
            missing.append(fact.raw)
    parts = []
    if missing:
        parts.append(f"Not stated in the label: {_quote(dict.fromkeys(missing))}.")
    if elsewhere:
        parts.append(f"Stated elsewhere in the label, not in the linked passages: {_quote(dict.fromkeys(elsewhere))}.")
    if in_linked:
        parts.append(f"Found in the linked passages: {_quote(dict.fromkeys(in_linked))}.")
    status = "flag" if missing else ("info" if elsewhere else "pass")
    return _measure("numbers_match", status, " ".join(parts))


def exclusivity_language(claim: str, ctx: CheckContext) -> Measurement | None:
    found = _find(_EXCLUSIVITY, claim)
    if not found:
        return None
    return _measure("exclusivity_language", "flag",
                    f"Exclusivity or priority language {_quote(found)}; a label does not establish being first, "
                    "only or leading, so this needs other substantiation.")


def absolute_safety(claim: str, ctx: CheckContext) -> Measurement | None:
    found = _find(_SAFETY, claim, negation_guard=True)
    if not found:
        return None
    return _measure("absolute_safety", "flag",
                    f"Unqualified safety language {_quote(found)}; compare with the warnings and adverse reactions "
                    "in the label.")


def superlatives(claim: str, ctx: CheckContext) -> Measurement | None:
    found = _find(_SUPERLATIVES, claim, negation_guard=True)
    if not found:
        return None
    return _measure("superlatives", "flag", f"Superlative or absolute efficacy language {_quote(found)}.")


def timing_claim(claim: str, ctx: CheckContext) -> Measurement | None:
    onset = _find(_ONSET, claim)
    durability = _find(_DURABILITY, claim)
    if not onset and not durability:
        return None
    for passage_id, _ in ctx.label.timing:
        if passage_id not in ctx.related:
            ctx.related.append(passage_id)
    label_points = " ".join(f'"{_clip(s, 180)}"' for _, s in ctx.label.timing[:3])
    kinds = []
    if onset:
        kinds.append(f"onset {_quote(onset)}")
    if durability:
        kinds.append(f"duration {_quote(durability)}")
    tail = (f" Label time points: {label_points}" if label_points
            else " The label gives no time to response or duration.")
    return _measure("timing_claim", "flag", f"Speed or durability language: {'; '.join(kinds)}.{tail}")


def comparative_without_h2h(claim: str, ctx: CheckContext) -> Measurement | None:
    found = _find(_COMPARATIVE, claim)
    if not found:
        return None
    comparators: list[str] = []
    for m in lx.COMPARATOR_AFTER.finditer(claim):
        words = [w for w in re.findall(r"[A-Za-z][\w-]*", m.group(1)) if w.lower() not in lx.NOT_COMPARATORS]
        if words:
            comparators.append(words[0])
    linked = " ".join(ctx.passages).lower()
    named = [c for c in comparators if len(c) > 2 and c.lower() in linked]
    if named:
        return _measure("comparative_without_h2h", "info",
                        f"Comparative language {_quote(found)}; the linked passages name the comparator "
                        f"{_quote(named)}.")
    target = f" against {_quote(comparators)}" if comparators else ""
    return _measure("comparative_without_h2h", "flag",
                    f"Comparative language {_quote(found)}{target}; no linked label passage reports this comparison.")


def responder_subset(claim: str, ctx: CheckContext) -> Measurement | None:
    found = _find(_RESPONDER, claim)
    if not found:
        return None
    return _measure("responder_subset", "flag",
                    f"Result among a subset {_quote(found)}; the denominator is not everyone treated.")


def _terms(table: dict[str, str], text: str) -> set[str]:
    return {name for name, pattern in table.items() if re.search(pattern, text, re.IGNORECASE)}


def population_scope(claim: str, ctx: CheckContext) -> Measurement | None:
    indication = ctx.label.indication
    if not indication:
        return None
    claim_p, ind_p = prepare(claim), prepare(indication)
    stated: list[str] = []
    unsupported: list[str] = []
    for table in (lx.AGE_TERMS, lx.SEVERITY_TERMS, lx.LINE_TERMS, lx.COMBINATION_TERMS):
        in_claim = _terms(table, claim_p)
        in_ind = _terms(table, ind_p)
        for term in sorted(in_claim):
            stated.append(term)
            if term not in in_ind:
                unsupported.append(term)
    claim_prior = {m.group(1) for m in lx.PRIOR_COUNT.finditer(claim_p)}
    ind_prior = {m.group(1) for m in lx.PRIOR_COUNT.finditer(ind_p)}
    for n in sorted(claim_prior):
        stated.append(f"{n} prior")
        if n not in ind_prior:
            unsupported.append(f"{n} prior")
    ind_weights = [f for f in extract(indication) if f.kind == "weight"]
    for fact in (f for f in extract(claim) if f.kind == "weight"):
        stated.append(fact.raw)
        if not matches(fact, ind_weights, set()):
            unsupported.append(fact.raw)
    claim_ages = {g for m in lx.AGE_NUMBER.finditer(claim_p) for g in m.groups() if g}
    ind_numbers = {str(int(n)) for n in all_numbers(indication) if n == int(n)}
    for age in sorted(claim_ages):
        stated.append(f"age {age}")
        if age not in ind_numbers:
            unsupported.append(f"age {age}")
    if not stated:
        return None
    if unsupported:
        return _measure("population_scope", "flag",
                        f"Population terms not in Indications and Usage: {_quote(unsupported)}. "
                        f'Indication: "{_clip(indication, 200)}"')
    return _measure("population_scope", "pass", f"Population terms match Indications and Usage: {_quote(stated)}.")


def pro_claim(claim: str, ctx: CheckContext) -> Measurement | None:
    found = _find(_PRO, claim)
    if not found:
        return None
    return _measure("pro_claim", "flag",
                    f"Quality of life or patient reported outcome language {_quote(found)}; such claims need an "
                    "adequate, well controlled PRO endpoint.")


def weak_evidence_terms(claim: str, ctx: CheckContext) -> Measurement | None:
    in_claim = _find(_WEAK_CLAIM, claim)
    in_label = [(pid, phrase) for pid, text in zip(ctx.passage_ids[:3], ctx.passages[:3], strict=False)
                for phrase in _find(_WEAK_LABEL, text)]
    if in_claim:
        return _measure("weak_evidence_terms", "flag",
                        f"The claim relies on weaker evidence {_quote(in_claim)}.")
    if in_label:
        phrases = list(dict.fromkeys(phrase for _, phrase in in_label))
        return _measure("weak_evidence_terms", "flag",
                        f"The linked label passage describes the supporting analysis as {_quote(phrases)}.")
    return None


CHECKS: tuple[Callable[[str, CheckContext], Measurement | None], ...] = (
    numbers_match, exclusivity_language, absolute_safety, superlatives, timing_claim,
    comparative_without_h2h, responder_subset, population_scope, pro_claim, weak_evidence_terms,
)

CATEGORY_HINTS = {
    "numbers_match": "QNT", "exclusivity_language": "SUP", "absolute_safety": "RISK", "superlatives": "EFF",
    "timing_claim": "EFF", "comparative_without_h2h": "SUP", "responder_subset": "QNT", "population_scope": "IND",
    "pro_claim": "QOL", "weak_evidence_terms": "SEC",
}


def run_measurements(claim: str, ctx: CheckContext) -> list[Measurement]:
    """Every applicable check, in a fixed order."""
    return [m for check in CHECKS if (m := check(claim, ctx)) is not None]
