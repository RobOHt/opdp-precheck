"""Shared helpers for writing and checking controls (docs/CONTROLS_BRIEF.md, Part 1).

Only `precheck.labels.load_label` and `precheck.models` are used from the core library.

Labels are loaded through a temporary mirror root: the parsed cache (`data/labels/<setid>/v<n>.json`)
and the raw SPL XML (`data/raw/labels/<setid>/v<n>.xml`) are copied into a temporary directory and
`load_label(..., root=tmp, offline=True)` reads from there. The result is the same Label that
`load_label(setid, version)` returns from the repository (cache first, else a parse of the same XML),
but nothing is written under `data/labels/` by these scripts.
"""
from __future__ import annotations

import atexit
import json
import re
import shutil
import sys
import tempfile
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

_WS = re.compile(r"\s+")
_TMP_ROOT: Path | None = None


def norm_ws(text: str) -> str:
    """Collapse every whitespace run to one space and strip the ends."""
    return _WS.sub(" ", text).strip()


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                rows.append(json.loads(line))
    return rows


@lru_cache(maxsize=1)
def gold() -> tuple[dict[str, dict], dict[str, dict]]:
    """(letters by letter_id, records by record_id) from data/gold/parts."""
    letters: dict[str, dict] = {}
    records: dict[str, dict] = {}
    for path in sorted(PARTS.glob("*.letters.jsonl")):
        for row in read_jsonl(path):
            letters[row["letter_id"]] = row
    for path in sorted(PARTS.glob("*.records.jsonl")):
        for row in read_jsonl(path):
            records[row["record_id"]] = row
    return letters, records


def in_scope_letters() -> list[dict]:
    letters, _ = gold()
    return sorted((x for x in letters.values() if x["in_scope"]), key=lambda x: (x["date"], x["letter_id"]))


def letter_records(letter_id: str) -> list[dict]:
    _, records = gold()
    rows = [r for r in records.values() if r["letter_id"] == letter_id]
    return sorted(rows, key=lambda r: int(r["record_id"].rsplit("#r", 1)[1]))


def _tmp_root() -> Path:
    global _TMP_ROOT
    if _TMP_ROOT is None:
        _TMP_ROOT = Path(tempfile.mkdtemp(prefix="controls_labels_"))
        atexit.register(shutil.rmtree, _TMP_ROOT, True)
    return _TMP_ROOT


@lru_cache(maxsize=None)
def label_for(setid: str, version: int) -> Label:
    """The pinned Label, loaded with load_label from a temporary mirror of data/labels and data/raw/labels."""
    root = _tmp_root()
    src_json = REPO / "data" / "labels" / setid / f"v{version}.json"
    src_xml = REPO / "data" / "raw" / "labels" / setid / f"v{version}.xml"
    if src_json.exists():
        dst = root / "labels" / setid / src_json.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src_json, dst)
    if src_xml.exists():
        dst = root / "raw" / "labels" / setid / src_xml.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src_xml, dst)
    return load_label(setid, version, root=root, offline=True)


def passage_map(label: Label) -> dict[str, Passage]:
    return {p.id: p for p in label.passages}


# ------------------------------------------------------------------ authoring helpers for scripts/controls_data_*.py

LF_TYPES = ("efficacy", "indication", "dosing", "administration", "safety", "other")


def lf(letter_id: str, type_: str, text: str, pids: list[str], quote: str, *,
       lint_ok: tuple[str, ...] = (), note: str | None = None) -> dict:
    """A label faithful control. `type_` is a writer side tag (not written to the draft)."""
    return {"letter_id": letter_id, "kind": "label_faithful", "type": type_, "text": text, "pair_of": None,
            "support_passage_ids": list(pids), "support_quote": quote, "lint_ok": tuple(lint_ok), "note": note}


def rp(letter_id: str, pair_of: str, text: str, pids: list[str], quote: str, *,
       lint_ok: tuple[str, ...] = (), note: str | None = None) -> dict:
    """A repaired pair: the smallest label consistent rewrite of the FDA cited claim `pair_of`."""
    return {"letter_id": letter_id, "kind": "repaired_pair", "type": "repair", "text": text, "pair_of": pair_of,
            "support_passage_ids": list(pids), "support_quote": quote, "lint_ok": tuple(lint_ok), "note": note}


def skip(letter_id: str, record_id: str | None, reason: str) -> dict:
    """A checkable record (or a whole letter, record_id None) deliberately left without a repaired pair."""
    return {"letter_id": letter_id, "record_id": record_id, "reason": reason}


# ------------------------------------------------------------------ reading aids (used while writing)

LOINC = {
    "34066-1": "BOXED WARNING",
    "34067-9": "INDICATIONS",
    "34068-7": "DOSAGE",
    "43685-7": "W&P",
    "34071-1": "WARNINGS",
    "34084-4": "ADVERSE REACTIONS",
    "34092-7": "CLINICAL STUDIES",
    "34070-3": "CONTRAINDICATIONS",
}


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


def print_section(label: Label, section_id: str, max_chars: int | None = None, grep: str | None = None) -> None:
    secs = {s.id: s for s in label.sections}
    by_sec: dict[str, list[Passage]] = {}
    for p in label.passages:
        by_sec.setdefault(p.section_id, []).append(p)
    pat = re.compile(grep, re.I) if grep else None
    for sid in descendants(label, section_id):
        s = secs[sid]
        print(f"  [{s.title}] ({sid})")
        last_prefix = None
        for p in by_sec.get(sid, []):
            if pat and not pat.search(p.text):
                continue
            text = p.text
            if p.kind == "table_row" and " | " in text:
                prefix, rest = text.split(" | ", 1)
                if prefix == last_prefix:
                    text = "... | " + rest
                last_prefix = prefix
            else:
                last_prefix = None
            if max_chars is not None and len(text) > max_chars:
                text = text[:max_chars] + " ..."
            print(f"    {p.id} <{p.kind}> {text}")
