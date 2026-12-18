"""Validate part d1 of the gold set (data/gold/parts/d1.*.jsonl and the d1 case manifests).

Checks every rule in docs/GOLD_BRIEF.md "Output files" plus the DESIGN.md 3.4 and 3.5 shapes:
  * every line parses as JSON; ids are unique; record ids are <letter_id>#r<n> numbered from 1
  * each object has exactly the DESIGN.md keys (and validates against precheck.models when importable)
  * every record's letter_id exists; categories are valid codes; letter categories = union of records
  * claim records carry claim_text and verified.claim_in_letter true; other kinds carry neither
  * every verified.quote_in_letter is true; claim_in_exhibit is None exactly when there is no exhibit
  * label dicts have the five keys, the XML exists, and label_section_ids exist in it
  * omission records list omitted_risks; in_scope follows the brief's rule
  * exhibit files exist; case.json matches the part files; prose fields have no em or en dashes

  python scripts/gold_d1_validate.py        (exit code 1 on any failure)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import gold_tools as g  # noqa: E402

PART = "d1"
CATS = {"EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"}
LETTER_KEYS = {"letter_id", "date", "letter_type", "company", "brand", "generic", "letter_url", "material_type",
               "material_description", "exhibit_urls", "exhibit_files", "exhibit_text_layer", "label", "in_scope",
               "scope_note", "categories"}
RECORD_KEYS = {"record_id", "letter_id", "record_kind", "claim_text", "location", "categories", "fda_reasoning",
               "fda_quote", "label_sections_cited", "label_section_ids", "omitted_risks", "checkable_from_label",
               "needs_other_reference", "verified"}
VERIFIED_KEYS = {"claim_in_letter", "quote_in_letter", "claim_in_exhibit"}
LABEL_KEYS = {"setid", "version", "published_date", "effective_date", "path"}
DASHES = re.compile("[–—]")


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


def main() -> int:
    errors: list[str] = []
    parts = ROOT / "data" / "gold" / "parts"
    letters = load_jsonl(parts / f"{PART}.letters.jsonl", errors)
    records = load_jsonl(parts / f"{PART}.records.jsonl", errors)

    try:  # the core contract, when the core package is importable
        from precheck.models import GoldLetter, GoldRecord
        for x in letters:
            try:
                GoldLetter.model_validate(x)
            except Exception as e:  # noqa: BLE001
                errors.append(f"{x.get('letter_id')}: GoldLetter: {e}")
        for x in records:
            try:
                GoldRecord.model_validate(x)
            except Exception as e:  # noqa: BLE001
                errors.append(f"{x.get('record_id')}: GoldRecord: {e}")
        pyd = "precheck.models validated"
    except ImportError as e:
        pyd = f"precheck.models not importable ({e}); key checks only"

    by_id: dict[str, dict] = {}
    for x in letters:
        lid = x.get("letter_id")
        if set(x) != LETTER_KEYS:
            errors.append(f"{lid}: letter keys differ: missing {LETTER_KEYS - set(x)}, extra {set(x) - LETTER_KEYS}")
        if lid in by_id:
            errors.append(f"{lid}: duplicate letter_id")
        by_id[lid] = x
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x.get("date", "")) or not lid.startswith(x.get("date", "?")):
            errors.append(f"{lid}: date {x.get('date')} malformed or not the letter_id prefix")
        if x.get("letter_type") not in ("untitled", "warning"):
            errors.append(f"{lid}: bad letter_type")
        if x.get("letter_type") == "warning" and not re.search(r"_WL\d+$", lid):
            errors.append(f"{lid}: warning letter id should end in _WL<number>")
        for c in x.get("categories", []):
            if c not in CATS:
                errors.append(f"{lid}: bad letter category {c}")
        for f in x.get("exhibit_files", []):
            if not (ROOT / f).is_file() or not f.startswith(f"data/cases/{lid}/"):
                errors.append(f"{lid}: exhibit file missing or outside the case folder: {f}")
        if any(u.endswith(" (PDF)") for u in x.get("exhibit_urls", [])):
            errors.append(f"{lid}: exhibit url still has the ' (PDF)' suffix")
        if (x.get("exhibit_text_layer") is None) != (not x.get("exhibit_files")):
            errors.append(f"{lid}: exhibit_text_layer must be None exactly when there is no exhibit file")
        lab = x.get("label")
        if lab is not None:
            if set(lab) != LABEL_KEYS:
                errors.append(f"{lid}: label keys differ: {sorted(lab)}")
            elif not (ROOT / lab["path"]).is_file():
                errors.append(f"{lid}: label XML missing: {lab['path']}")
            elif f"/{lab['setid']}/v{lab['version']}.xml" not in lab["path"]:
                errors.append(f"{lid}: label path does not match setid and version")
            if lab and lab.get("published_date") and lab["published_date"] > x.get("date", ""):
                errors.append(f"{lid}: label published after the letter date")
        elif not x.get("scope_note"):
            errors.append(f"{lid}: label is null without a scope_note")
        if not x.get("in_scope") and not x.get("scope_note"):
            errors.append(f"{lid}: out of scope without a scope_note")
        for k in ("scope_note", "material_description"):
            if DASHES.search(x.get(k) or ""):
                errors.append(f"{lid}: {k} contains an em or en dash")

    section_cache: dict[str, set[str]] = {}
    seen_rec: set[str] = set()
    per_letter: dict[str, list[dict]] = {}
    for r in records:
        rid, lid = r.get("record_id"), r.get("letter_id")
        if set(r) != RECORD_KEYS:
            errors.append(f"{rid}: record keys differ: missing {RECORD_KEYS - set(r)}, extra {set(r) - RECORD_KEYS}")
            continue
        if rid in seen_rec:
            errors.append(f"{rid}: duplicate record_id")
        seen_rec.add(rid)
        if lid not in by_id:
            errors.append(f"{rid}: letter_id {lid} not in letters file")
            continue
        per_letter.setdefault(lid, []).append(r)
        if not rid.startswith(f"{lid}#r"):
            errors.append(f"{rid}: record_id does not start with its letter_id")
        if r["record_kind"] not in ("claim", "omission", "presentation"):
            errors.append(f"{rid}: bad record_kind")
        if not r["categories"]:
            errors.append(f"{rid}: no categories")
        for c in r["categories"]:
            if c not in CATS:
                errors.append(f"{rid}: bad category {c}")
        v = r["verified"]
        if set(v) != VERIFIED_KEYS:
            errors.append(f"{rid}: verified keys differ: {sorted(v)}")
            continue
        if r["record_kind"] == "claim":
            if not r["claim_text"]:
                errors.append(f"{rid}: claim without claim_text")
            if v["claim_in_letter"] is not True:
                errors.append(f"{rid}: claim_in_letter is not true")
        else:
            if r["claim_text"] is not None or v["claim_in_letter"] is not None:
                errors.append(f"{rid}: non claim record carries a claim")
            if v["claim_in_exhibit"] is not None:
                errors.append(f"{rid}: non claim record has claim_in_exhibit")
        if v["quote_in_letter"] is not True:
            errors.append(f"{rid}: quote_in_letter is not true")
        has_exhibit = bool(by_id[lid]["exhibit_files"])
        if r["record_kind"] == "claim" and (v["claim_in_exhibit"] is None) == has_exhibit:
            errors.append(f"{rid}: claim_in_exhibit must be a bool exactly when the letter has an exhibit file")
        if r["record_kind"] == "omission" and not r["omitted_risks"]:
            errors.append(f"{rid}: omission without omitted_risks")
        if r["record_kind"] != "omission" and r["omitted_risks"]:
            errors.append(f"{rid}: omitted_risks on a non omission record")
        if r["record_kind"] == "presentation" and r["checkable_from_label"]:
            errors.append(f"{rid}: presentation record marked checkable")
        if r["checkable_from_label"] and r["needs_other_reference"]:
            errors.append(f"{rid}: checkable_from_label and needs_other_reference both true")
        if r["label_section_ids"] and not r["label_sections_cited"]:
            errors.append(f"{rid}: section ids without cited sections")
        lab = by_id[lid]["label"]
        if r["label_section_ids"]:
            if not lab:
                errors.append(f"{rid}: section ids but the letter has no label")
            else:
                ids = section_cache.setdefault(lab["path"], {s["id"] for s in g.iter_sections(str(ROOT / lab["path"]))})
                for sid in r["label_section_ids"]:
                    if sid not in ids:
                        errors.append(f"{rid}: section id {sid} not in {lab['path']}")
        for k in ("fda_reasoning", "location"):
            if DASHES.search(r.get(k) or ""):
                errors.append(f"{rid}: {k} contains an em or en dash")

    for lid, x in by_id.items():
        recs = per_letter.get(lid, [])
        if not recs:
            errors.append(f"{lid}: no records")
            continue
        expect = [f"{lid}#r{n}" for n in range(1, len(recs) + 1)]
        if [r["record_id"] for r in recs] != expect:
            errors.append(f"{lid}: record ids are not #r1..#r{len(recs)} in order")
        union = {c for r in recs for c in r["categories"]}
        if set(x["categories"]) != union:
            errors.append(f"{lid}: letter categories {x['categories']} differ from record union {sorted(union)}")
        unit = any((r["record_kind"] == "claim" and r["checkable_from_label"]) or r["record_kind"] == "omission" for r in recs)
        expect_scope = bool(unit and x["exhibit_files"] and x["label"])
        if x["in_scope"] != expect_scope:
            errors.append(f"{lid}: in_scope {x['in_scope']} but the rule gives {expect_scope}")
        case_path = ROOT / "data" / "cases" / lid / "case.json"
        if not case_path.is_file():
            errors.append(f"{lid}: case.json missing")
            continue
        case = json.loads(case_path.read_text(encoding="utf-8"))
        if set(case) != {"letter", "records", "piece", "label_path"}:
            errors.append(f"{lid}: case.json keys {sorted(case)}")
        if case.get("letter") != x or case.get("records") != recs:
            errors.append(f"{lid}: case.json differs from the part files")
        if case.get("piece") is not None:
            errors.append(f"{lid}: case.json piece should be null")
        if case.get("label_path") != (x["label"]["path"] if x["label"] else None):
            errors.append(f"{lid}: case.json label_path does not match the letter label")

    summary = {
        "letters": len(letters), "records": len(records), "in_scope": sum(1 for x in letters if x.get("in_scope")),
        "pydantic": pyd, "errors": len(errors),
    }
    print(json.dumps(summary, indent=1))
    for e in errors:
        print("ERROR", e)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
