"""Shared helpers for the controls review (docs/CONTROLS_BRIEF.md, Part 2, the reviewer).

Labels are read with `precheck.labels.load_label(setid, version, offline=True)`. Every label used by the
draft has a parsed cache under data/labels and the raw SPL XML under data/raw/labels, and the cache equals a
fresh parse of the XML (checked by scripts/controls_review_build.py), so loading never writes anything.
"""
from __future__ import annotations

import json
import re
import sys
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from precheck.labels import load_label  # noqa: E402
from precheck.models import Label, Passage  # noqa: E402

GOLD = REPO / "data" / "gold"
PARTS = GOLD / "parts"
DRAFT = GOLD / "controls.draft.jsonl"
OUT_CONTROLS = GOLD / "controls.jsonl"
OUT_REVIEW = GOLD / "controls.review.jsonl"

_WS = re.compile(r"\s+")


def norm_ws(text: str) -> str:
    return _WS.sub(" ", text).strip()


def read_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


@lru_cache(maxsize=1)
def gold() -> tuple[dict[str, dict], dict[str, dict]]:
    letters: dict[str, dict] = {}
    records: dict[str, dict] = {}
    for path in sorted(PARTS.glob("*.letters.jsonl")):
        for row in read_jsonl(path):
            letters[row["letter_id"]] = row
    for path in sorted(PARTS.glob("*.records.jsonl")):
        for row in read_jsonl(path):
            records[row["record_id"]] = row
    return letters, records


@lru_cache(maxsize=1)
def draft() -> list[dict]:
    return read_jsonl(DRAFT)


@lru_cache(maxsize=None)
def label_for(setid: str, version: int) -> Label:
    return load_label(setid, version, offline=True)


def passage_map(label: Label) -> dict[str, Passage]:
    return {p.id: p for p in label.passages}


def section_map(label: Label) -> dict:
    return {s.id: s for s in label.sections}


def descendants(label: Label, section_id: str) -> list[str]:
    kids: dict[str | None, list[str]] = {}
    for s in label.sections:
        kids.setdefault(s.parent_id, []).append(s.id)
    out, stack = [], [section_id]
    while stack:
        sid = stack.pop()
        out.append(sid)
        stack.extend(reversed(kids.get(sid, [])))
    return out


def top_sections(label: Label, code: str) -> list:
    return [s for s in label.sections if s.code == code]


# ------------------------------------------------------------------ decisions (scripts/controls_review_decisions_*.py)
#
# Each decisions module defines DECISIONS, a list built with these helpers. A note says what was checked
# (sections and passages read) and, for a fix, exactly what changed and why. Notes are plain English with
# no em or en dashes (house style, docs/DESIGN.md section 2).

def approve(control_id: str, note: str) -> dict:
    return {"control_id": control_id, "decision": "approve", "note": note}


def fix(control_id: str, text: str, note: str, *, support_passage_ids: list[str] | None = None,
        support_quote: str | None = None) -> dict:
    """Approve an edited text. Passage ids and quote stay as drafted unless given."""
    out = {"control_id": control_id, "decision": "fix", "note": note, "text": text}
    if support_passage_ids is not None:
        out["support_passage_ids"] = list(support_passage_ids)
    if support_quote is not None:
        out["support_quote"] = support_quote
    return out


def reject(control_id: str, note: str) -> dict:
    return {"control_id": control_id, "decision": "reject", "note": note}


def section_text(label: Label, section_id: str, grep: str | None = None, max_chars: int | None = None) -> str:
    secs = section_map(label)
    by_sec: dict[str, list[Passage]] = {}
    for p in label.passages:
        by_sec.setdefault(p.section_id, []).append(p)
    pat = re.compile(grep, re.I) if grep else None
    lines = []
    for sid in descendants(label, section_id):
        lines.append(f"  [{secs[sid].title}] ({sid})")
        for p in by_sec.get(sid, []):
            if pat and not pat.search(p.text):
                continue
            text = p.text if max_chars is None or len(p.text) <= max_chars else p.text[:max_chars] + " ..."
            lines.append(f"    {p.id.rsplit('#', 1)[1]} <{p.kind}> {text}")
    return "\n".join(lines)
