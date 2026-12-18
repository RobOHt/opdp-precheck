"""Numeric facts in claims and label text, normalized so equivalent statements compare equal.

Kinds and their canonical unit:

* percent: "75%", "75 percent", "half" (50), "one in three" (33.3), "~1 out of 2" (50)
* count: the numbers in "59 out of 79", "44 of 79 people", "59/79", "n = 79", "79 patients"
* duration: days ("6 weeks" = 42, "1 year" = 365.25 = "12 months")
* dose: value and unit as written ("0.3 mg/kg", "35 mg")
* weight: kilograms ("88.2 pounds" = 40.0 kg)
* multiple: "2X", "2-fold", "twice as many"
* score: rating scale points ("fell by 8.4 points", "a 60-point scale")

Bare numbers outside these forms (step numbers, cycle days, phone numbers, years) are not facts.
"""
from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

from ..text import fold

Kind = Literal["percent", "count", "duration", "dose", "weight", "multiple", "score"]

WORD_NUMBERS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15, "eighteen": 18, "twenty": 20, "thirty": 30,
}
# Keyed on `prepare`d text, where number words are already digits ("one third" -> "1 third").
FRACTIONS = {"half": 50.0, "1 half": 50.0, "a half": 50.0, "1 third": 100 / 3, "a third": 100 / 3,
             "2 thirds": 200 / 3, "1 quarter": 25.0, "a quarter": 25.0, "3 quarters": 75.0}
DAYS = {"hour": 1 / 24, "day": 1.0, "week": 7.0, "month": 30.4375, "year": 365.25}
POUND_KG = 0.45359237
PEOPLE = r"(?:people|patients|participants|adults|children|subjects|women|men|responders|kids)"
NUM = r"\d+(?:\.\d+)?"


@dataclass(frozen=True)
class Fact:
    kind: Kind
    value: float
    unit: str
    raw: str  # the matched text, for messages

    def label(self) -> str:
        return self.raw


def _words_to_digits(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        return str(WORD_NUMBERS[m.group(0)])

    return re.sub(r"\b(" + "|".join(WORD_NUMBERS) + r")\b", repl, text)


def prepare(text: str) -> str:
    """Folded text with thousands separators removed and number words as digits."""
    text = fold(text)
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    text = re.sub(r"\b(?:a|per)\s+(year|month|week|day)\b", r"1 \1", text)
    return _words_to_digits(text)


_APPROXIMATE = re.compile(r"(?:more than|over|nearly|almost|about|approximately|up to|less than|at least)\s+$")
_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("percent", re.compile(rf"({NUM})\s*(?:%|percent\b)")),
    ("count", re.compile(r"\b(\d+)\s*(?:out\s+of|in|of)\s+(?:every\s+)?(\d+)\b")),
    ("count", re.compile(r"\b(\d+)\s*/\s*(\d+)\b(?!\s*(?:\d|mg|ml|l\b))")),
    ("count", re.compile(r"\bn\s*=\s*(\d+)\b")),
    ("count", re.compile(rf"\b(\d+)\s+(?:{PEOPLE})\b")),
    ("range", re.compile(rf"({NUM})\s*(?:to|-|and)\s*({NUM})\s*-?\s*(hour|day|week|month|year)s?\b")),
    ("duration", re.compile(rf"({NUM})\s*-?\s*(hour|day|week|month|year)s?\b")),
    ("timepoint", re.compile(rf"\b(hour|day|week|month|year)\s+({NUM})\b")),
    ("dose", re.compile(rf"({NUM})\s*(mg/kg|mg/m2|mg/ml|mcg/kg|mg|mcg|ug|g|ml|units?|iu)\b")),
    ("weight", re.compile(rf"({NUM})\s*(kg|kilograms?|lbs?|pounds?)\b")),
    ("multiple", re.compile(rf"({NUM})\s*(?:x|-?fold)\b|\b(twice)\b")),
    ("score", re.compile(rf"({NUM})\s*-?\s*points?\b")),
]


def extract(text: str) -> list[Fact]:
    """All numeric facts in `text`, in order of appearance (duplicates removed)."""
    t = prepare(text)
    facts: list[Fact] = []
    taken: list[tuple[int, int]] = []

    def free(span: tuple[int, int]) -> bool:
        return all(span[1] <= a or span[0] >= b for a, b in taken)

    for phrase, pct in sorted(FRACTIONS.items(), key=lambda item: -len(item[0])):
        for m in re.finditer(rf"\b{phrase}\b", t):
            if not free(m.span()):
                continue
            taken.append(m.span())
            if not _APPROXIMATE.search(t[:m.start()]):  # "more than half" is a hedge, not a figure
                facts.append(Fact("percent", round(pct, 1), "%", m.group(0)))
    for kind, pattern in _PATTERNS:
        for m in pattern.finditer(t):
            if not free(m.span()):
                continue
            raw = m.group(0).strip()
            if kind == "percent":
                facts.append(Fact("percent", float(m.group(1)), "%", raw))
            elif kind == "count":
                numbers = [g for g in m.groups() if g]
                if len(numbers) == 2:  # "x out of y": both counts plus the share they imply
                    x, y = int(numbers[0]), int(numbers[1])
                    if y == 0 or x > y:
                        continue
                    facts.append(Fact("count", float(x), "", raw))
                    facts.append(Fact("count", float(y), "", raw))
                    facts.append(Fact("percent", round(100 * x / y, 1), "%", raw))
                else:
                    facts.append(Fact("count", float(numbers[0]), "", raw))
            elif kind == "range":  # "0.9 to 5.1 months": the unit applies to both ends
                for value in (m.group(1), m.group(2)):
                    facts.append(Fact("duration", round(float(value) * DAYS[m.group(3)], 2), "day", raw))
            elif kind == "duration":
                facts.append(Fact("duration", round(float(m.group(1)) * DAYS[m.group(2)], 2), "day", raw))
            elif kind == "timepoint":  # "Week 44" is 44 weeks after the start of treatment
                facts.append(Fact("duration", round(float(m.group(2)) * DAYS[m.group(1)], 2), "day", raw))
            elif kind == "dose":
                unit = {"ug": "mcg", "units": "unit", "iu": "unit"}.get(m.group(2), m.group(2))
                facts.append(Fact("dose", float(m.group(1)), unit, raw))
            elif kind == "weight":
                value = float(m.group(1))
                kg = value if m.group(2).startswith("k") else value * POUND_KG
                facts.append(Fact("weight", round(kg, 1), "kg", raw))
            elif kind == "multiple":
                value = 2.0 if m.group(2) else float(m.group(1))
                facts.append(Fact("multiple", value, "x", raw))
            elif kind == "score":
                facts.append(Fact("score", float(m.group(1)), "points", raw))
            taken.append(m.span())
    unique: dict[tuple[str, float, str], Fact] = {}
    for fact in facts:
        unique.setdefault((fact.kind, fact.value, fact.unit), fact)
    return list(unique.values())


def _close(a: float, b: float, rel: float, abs_tol: float) -> bool:
    return abs(a - b) <= max(abs_tol, rel * max(abs(a), abs(b)))


# A "%" that follows no number is a heading ("n (%)", "% change from baseline"); a time unit right after an
# opening parenthesis or after "in" is one too ("Median (months, 95% CI)", "Median in months").
_PERCENT_HEADING = re.compile(r"(?:^|[^\d\s.])\s*%")
_TIME_HEADING = re.compile(r"\(\s*(hour|day|week|month|year)s?\b|\bin\s+(hour|day|week|month|year)s\b")


def percent_heading(text: str) -> bool:
    """Does the text show percentages as bare numbers under a "%" heading, as tables do?"""
    return bool(_PERCENT_HEADING.search(text))


def time_headings(text: str) -> frozenset[str]:
    """Time units the text gives as a heading, so its bare numbers are durations in that unit."""
    return frozenset(m.group(1) or m.group(2) for m in _TIME_HEADING.finditer(text.lower()))


def _distinctive(value: float) -> bool:
    """A bare number worth matching on its own: small whole numbers (1, 2, 3) are everywhere."""
    return value != int(value) or value >= 10


def matches(claim_fact: Fact, label_facts: Iterable[Fact], label_numbers: set[float],
            percent_column: bool = False, time_units: Iterable[str] = ()) -> bool:
    """Is the claim fact stated in the label text these facts came from?

    `percent_column`: the label text shows percentages as bare numbers under a "%" heading, as tables do
    ("n (%): 116 (43.4)"), so a claim percentage also matches that bare number.
    `time_units`: time units the text gives as headings ("Median (months, 95% CI): 7.4"), so a claim
    duration ("7.4 months") also matches the bare number in that unit.
    """
    if (percent_column and claim_fact.kind == "percent" and claim_fact.value in label_numbers
            and _distinctive(claim_fact.value)):
        return True
    if claim_fact.kind == "duration":
        for unit in time_units:
            value = round(claim_fact.value / DAYS[unit], 2)
            if _distinctive(value) and any(abs(value - n) <= 0.01 for n in label_numbers):
                return True
    for fact in label_facts:
        if fact.kind != claim_fact.kind:
            continue
        if fact.kind == "percent" and _close(fact.value, claim_fact.value, 0.0, 0.6):
            return True
        if fact.kind == "duration" and _close(fact.value, claim_fact.value, 0.03, 0.5):
            return True
        if fact.kind == "weight" and _close(fact.value, claim_fact.value, 0.0, 0.25):
            return True
        if (fact.kind in ("dose", "multiple", "score") and fact.unit == claim_fact.unit
                and fact.value == claim_fact.value):
            return True
    if claim_fact.kind in ("count", "score"):   # tables give counts and score changes as bare numbers ("-8.4")
        return claim_fact.value in label_numbers
    return False


# Cross references are section numbers, not figures: "[see Warnings and Precautions (5.1, 5.2)]",
# "(see Section 8.4)", "Sections 5.1 and 5.2".
_CROSS_REFERENCE = re.compile(r"\[\s*see\b[^\]]*\]|\(\s*see\b[^)]*\)|\bsections?\s+\d+(?:\.\d+)*"
                              r"(?:\s*(?:,|and|or)\s*\d+(?:\.\d+)*)*")


def all_numbers(text: str) -> set[float]:
    """Every number written in the text (after `prepare`, cross references left out), for loose matching."""
    return {float(n) for n in re.findall(NUM, _CROSS_REFERENCE.sub(" ", prepare(text)))}
