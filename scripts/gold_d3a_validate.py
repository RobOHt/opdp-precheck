"""Validate part d3a of the gold set (data/gold/parts/d3a.*.jsonl and the matching case.json files).

Checks: every line parses; GoldLetter and GoldRecord match DESIGN.md 3.4 exactly (pydantic, extra keys forbidden);
ids are unique and well formed; every record's letter exists; categories are valid codes and the letter's categories
are the union of its records'; kind-specific fields are consistent; every claim and quote is re-verified verbatim in
the letter text with gold_tools (shared txt, or the case's letter_text.txt re-extraction); verified flags are true;
label pins, section ids and omitted risk titles resolve in the pinned SPL XML; in_scope follows the brief's rule;
case.json mirrors the jsonl rows; prose fields contain no em or en dashes (house style).

  python scripts/gold_d3a_validate.py
Exit code 0 when everything passes.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gold_tools as gt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PART = "d3a"
PARTS = ROOT / "data" / "gold" / "parts"
CASES = ROOT / "data" / "cases"
TXT = ROOT / "data" / "sources" / "letters" / "txt"  # public FDA letter texts vendored into the repo

Category = Literal["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"]
CATS = ["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"]


class GoldLetter(BaseModel):
    model_config = ConfigDict(extra="forbid")
    letter_id: str
    date: str
    letter_type: Literal["untitled", "warning"]
    company: str
    brand: str
    generic: str | None
    letter_url: str
    material_type: str
    material_description: str
    exhibit_urls: list[str]
    exhibit_files: list[str]
    exhibit_text_layer: bool | None
    label: dict | None
    in_scope: bool
    scope_note: str
    categories: list[Category]


class GoldRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    record_id: str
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
    verified: dict


def load_jsonl(path: Path, errors: list[str]) -> list[dict]:
    rows = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            errors.append(f"{path.name}:{i}: blank line")
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as e:
            errors.append(f"{path.name}:{i}: not JSON ({e})")
    return rows


def letter_texts(letter_id: str) -> list[str]:
    """The shared txt for the letter plus the case's re-extraction when present."""
    texts = []
    stem = letter_id
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})_.+_WL(\d+)$", letter_id)
    if m:
        y, mo, d, n = m.groups()
        hits = list(TXT.glob(f"WL_*-{n}-{mo}{d}{y}.txt"))
        if hits:
            texts.append(hits[0].read_text(encoding="utf-8", errors="ignore"))
    elif (TXT / f"{stem}.txt").exists():
        texts.append((TXT / f"{stem}.txt").read_text(encoding="utf-8", errors="ignore"))
    alt = CASES / letter_id / "letter_text.txt"
    if alt.exists():
        texts.append(alt.read_text(encoding="utf-8"))
    return texts


def main() -> int:
    errors: list[str] = []
    letters = load_jsonl(PARTS / f"{PART}.letters.jsonl", errors)
    records = load_jsonl(PARTS / f"{PART}.records.jsonl", errors)

    by_letter: dict[str, dict] = {}
    for L in letters:
        try:
            GoldLetter(**L)
        except ValidationError as e:
            errors.append(f"letter {L.get('letter_id')}: {e.errors()[:3]}")
        lid = L.get("letter_id")
        if lid in by_letter:
            errors.append(f"duplicate letter_id {lid}")
        by_letter[lid] = L

    recs_by_letter: dict[str, list[dict]] = {lid: [] for lid in by_letter}
    seen_ids = set()
    for R in records:
        try:
            GoldRecord(**R)
        except ValidationError as e:
            errors.append(f"record {R.get('record_id')}: {e.errors()[:3]}")
            continue
        rid, lid = R["record_id"], R["letter_id"]
        if rid in seen_ids:
            errors.append(f"duplicate record_id {rid}")
        seen_ids.add(rid)
        if lid not in by_letter:
            errors.append(f"{rid}: letter_id {lid} not in letters file")
            continue
        recs_by_letter[lid].append(R)

    sections_cache: dict[str, dict[str, str]] = {}
    for lid, L in by_letter.items():
        recs = recs_by_letter.get(lid, [])
        if not recs:
            errors.append(f"{lid}: no records")
        for n, R in enumerate(recs, start=1):
            if R["record_id"] != f"{lid}#r{n}":
                errors.append(f"{R['record_id']}: expected {lid}#r{n}")
        # letter fields
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", L["date"]) or not lid.startswith(L["date"] + "_"):
            errors.append(f"{lid}: date {L['date']} does not lead the letter_id")
        union = [c for c in CATS if any(c in r["categories"] for r in recs)]
        if L["categories"] != union:
            errors.append(f"{lid}: categories {L['categories']} != union of records {union}")
        for f in L["exhibit_files"]:
            if not f.startswith(f"data/cases/{lid}/"):
                errors.append(f"{lid}: exhibit file outside the case folder: {f}")
            elif not (ROOT / f).exists():
                errors.append(f"{lid}: exhibit file missing on disk: {f}")
        if L["exhibit_files"] and L["exhibit_text_layer"] is None:
            errors.append(f"{lid}: exhibit_text_layer is None with exhibits")
        if not L["exhibit_files"] and L["exhibit_text_layer"] is not None:
            errors.append(f"{lid}: exhibit_text_layer set without exhibits")
        label = L["label"]
        sections: dict[str, str] = {}
        if label is not None:
            if set(label) != {"setid", "version", "published_date", "effective_date", "path"}:
                errors.append(f"{lid}: label keys {sorted(label)}")
            path = ROOT / label["path"]
            if not path.exists():
                errors.append(f"{lid}: pinned label XML missing: {label['path']}")
            else:
                if label["path"] not in sections_cache:
                    sections_cache[label["path"]] = {s["id"]: s["title"] for s in gt.iter_sections(str(path))}
                sections = sections_cache[label["path"]]
            if label["published_date"] and label["published_date"] > L["date"]:
                errors.append(f"{lid}: label published after the letter date")
            if f"/{label['setid']}/v{label['version']}.xml" not in label["path"]:
                errors.append(f"{lid}: label path does not match setid/version")
        gradable = any(r["record_kind"] == "omission" or (r["record_kind"] == "claim" and r["checkable_from_label"])
                       for r in recs)
        exhibit_pdf = any(f.lower().endswith(".pdf") for f in L["exhibit_files"])
        if L["in_scope"] != (gradable and exhibit_pdf):
            errors.append(f"{lid}: in_scope={L['in_scope']} but rule gives {gradable and exhibit_pdf}")
        if not L["scope_note"].strip():
            errors.append(f"{lid}: empty scope_note")
        for fld in ("scope_note", "material_description"):
            if re.search("[\u2013\u2014]", L[fld]):
                errors.append(f"{lid}: em or en dash in {fld}")

        texts = letter_texts(lid)
        if not texts:
            errors.append(f"{lid}: no letter text found to re-verify against")
        titles = {re.sub(r"\s+", " ", gt.norm(t)) for t in sections.values() if t}
        for R in recs:
            rid, kind, v = R["record_id"], R["record_kind"], R["verified"]
            if set(v) != {"claim_in_letter", "quote_in_letter", "claim_in_exhibit"}:
                errors.append(f"{rid}: verified keys {sorted(v)}")
                continue
            if kind == "claim":
                if not R["claim_text"]:
                    errors.append(f"{rid}: claim record without claim_text")
                elif v["claim_in_letter"] is not True:
                    errors.append(f"{rid}: claim_in_letter is {v['claim_in_letter']}")
                elif texts and not any(gt.contains(t, R["claim_text"]) for t in texts):
                    errors.append(f"{rid}: claim_text not found in the letter on re-check")
                if exhibit_pdf and not isinstance(v["claim_in_exhibit"], bool):
                    errors.append(f"{rid}: claim_in_exhibit must be true or false when an exhibit exists")
                if not exhibit_pdf and v["claim_in_exhibit"] is not None:
                    errors.append(f"{rid}: claim_in_exhibit must be None without an exhibit")
            else:
                if R["claim_text"] is not None or v["claim_in_letter"] is not None or v["claim_in_exhibit"] is not None:
                    errors.append(f"{rid}: {kind} record carries claim fields")
            if v["quote_in_letter"] is not True:
                errors.append(f"{rid}: quote_in_letter is {v['quote_in_letter']}")
            elif texts and not any(gt.contains(t, R["fda_quote"]) for t in texts):
                errors.append(f"{rid}: fda_quote not found in the letter on re-check")
            if kind != "omission" and R["omitted_risks"]:
                errors.append(f"{rid}: omitted_risks on a {kind} record")
            if kind == "omission" and not R["omitted_risks"] and "IND" not in R["categories"]:
                errors.append(f"{rid}: omission without omitted_risks")
            for t in R["omitted_risks"]:
                if sections and re.sub(r"\s+", " ", gt.norm(t)) not in titles:
                    errors.append(f"{rid}: omitted risk is not a label section title: {t}")
            for sid in R["label_section_ids"]:
                if sections and sid not in sections:
                    errors.append(f"{rid}: label section id {sid} not in the pinned label")
            if R["label_section_ids"] and not R["label_sections_cited"]:
                errors.append(f"{rid}: section ids without cited sections")
            if kind == "presentation" and R["checkable_from_label"]:
                errors.append(f"{rid}: presentation marked checkable")
            if R["checkable_from_label"] and R["needs_other_reference"]:
                errors.append(f"{rid}: checkable and needs_other_reference both true")
            if not R["categories"]:
                errors.append(f"{rid}: no categories")
            for fld in ("fda_reasoning", "location"):
                if R[fld] and re.search("[\u2013\u2014]", R[fld]):
                    errors.append(f"{rid}: em or en dash in {fld}")

        case_path = CASES / lid / "case.json"
        if not case_path.exists():
            errors.append(f"{lid}: case.json missing")
        else:
            case = json.loads(case_path.read_text(encoding="utf-8"))
            if set(case) != {"letter", "records", "piece", "label_path"}:
                errors.append(f"{lid}: case.json keys {sorted(case)}")
            if case.get("letter") != L or case.get("records") != recs:
                errors.append(f"{lid}: case.json does not match the jsonl rows")
            if case.get("label_path") != (label["path"] if label else None):
                errors.append(f"{lid}: case.json label_path mismatch")

    kinds: dict[str, int] = {}
    for R in records:
        kinds[R["record_kind"]] = kinds.get(R["record_kind"], 0) + 1
    summary = {
        "letters": len(letters), "records": len(records), "by_kind": kinds,
        "in_scope": sum(1 for L in letters if L.get("in_scope")),
        "checkable_claims": sum(1 for R in records if R["record_kind"] == "claim" and R["checkable_from_label"]),
        "claims_on_exhibit": sum(1 for R in records if R["verified"].get("claim_in_exhibit") is True),
        "claims_not_on_exhibit": sum(1 for R in records if R["verified"].get("claim_in_exhibit") is False),
        "errors": len(errors),
    }
    print(json.dumps(summary, indent=1))
    for e in errors:
        print("ERROR", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
