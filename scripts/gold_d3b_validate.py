"""Validate part d3b of the gold set (data/gold/parts/d3b.*.jsonl and the case manifests).

  python scripts/gold_d3b_validate.py

Checks, against the DESIGN.md section 3.4 shapes (pydantic, extra keys forbidden):
* every line parses as JSON and validates as GoldLetter or GoldRecord; no duplicate ids,
* every record's letter_id exists; record ids are <letter_id>#r1, #r2, ... in order,
* categories are valid codes; a letter's categories are the union of its records' categories,
* claim records carry claim_text, other kinds do not; omissions list omitted_risks, other kinds do not,
* verified has exactly claim_in_letter, quote_in_letter, claim_in_exhibit; quote_in_letter is true for every
  record and claim_in_letter is true for every claim (None otherwise); claim_in_exhibit is None when the
  letter has no downloaded exhibit,
* presentation records are not checkable; claims that are not checkable need another reference,
* label is None or exactly {setid, version, published_date, effective_date, path}, the XML exists and its
  setId, versionNumber and effectiveTime match; every label_section_id exists in that XML,
* exhibit files exist; in_scope follows the brief's rule; case.json matches the jsonl content,
* prose fields (fda_reasoning, location, scope_note, material_description) contain no en or em dashes.
Exits 1 and lists every problem if anything fails.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Literal

from lxml import etree
from pydantic import BaseModel, ConfigDict, ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gold_tools as g  # noqa: E402

ROOT = g.ROOT
PART = "d3b"
Category = Literal["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"]
CODES = ["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"]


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


def load_jsonl(path: Path, problems: list[str]) -> list[dict]:
    out = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            problems.append(f"{path.name}:{i}: blank line")
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError as e:
            problems.append(f"{path.name}:{i}: not JSON ({e})")
    return out


def main() -> int:
    problems: list[str] = []
    parts = ROOT / "data" / "gold" / "parts"
    letters = load_jsonl(parts / f"{PART}.letters.jsonl", problems)
    records = load_jsonl(parts / f"{PART}.records.jsonl", problems)

    for x in letters:
        try:
            GoldLetter.model_validate(x)
        except ValidationError as e:
            problems.append(f"letter {x.get('letter_id')}: {e}")
    for x in records:
        try:
            GoldRecord.model_validate(x)
        except ValidationError as e:
            problems.append(f"record {x.get('record_id')}: {e}")
    if problems:
        print("\n".join(problems)); return 1

    by_letter: dict[str, list[dict]] = {}
    ids = [x["letter_id"] for x in letters]
    if len(ids) != len(set(ids)):
        problems.append("duplicate letter_id")
    rids = [x["record_id"] for x in records]
    if len(rids) != len(set(rids)):
        problems.append("duplicate record_id")
    for r in records:
        if r["letter_id"] not in ids:
            problems.append(f"{r['record_id']}: letter_id not in letters")
        by_letter.setdefault(r["letter_id"], []).append(r)

    dash = re.compile("[–—]")
    for L in letters:
        lid = L["letter_id"]
        recs = by_letter.get(lid, [])
        if not recs:
            problems.append(f"{lid}: no records")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", L["date"]) or not lid.startswith(L["date"] + "_"):
            problems.append(f"{lid}: bad date or letter_id prefix")
        for n, r in enumerate(recs, start=1):
            if r["record_id"] != f"{lid}#r{n}":
                problems.append(f"{r['record_id']}: expected {lid}#r{n}")
        cats = [c for c in CODES if any(c in r["categories"] for r in recs)]
        if cats != L["categories"]:
            problems.append(f"{lid}: categories {L['categories']} != union of records {cats}")
        for f in L["exhibit_files"]:
            if not f.startswith(f"data/cases/{lid}/") or not (ROOT / f).exists():
                problems.append(f"{lid}: exhibit file missing or misplaced: {f}")
        has_pdf = any(f.endswith(".pdf") for f in L["exhibit_files"])
        if (L["exhibit_text_layer"] is None) == has_pdf:
            problems.append(f"{lid}: exhibit_text_layer inconsistent with exhibit files")
        gradable = any(r["record_kind"] == "omission" or (r["record_kind"] == "claim" and r["checkable_from_label"]) for r in recs)
        if L["in_scope"] != (gradable and has_pdf):
            problems.append(f"{lid}: in_scope {L['in_scope']} does not follow the rule")
        if not L["scope_note"].strip():
            problems.append(f"{lid}: empty scope_note")
        for fld in ("scope_note", "material_description"):
            if dash.search(L[fld]):
                problems.append(f"{lid}: en or em dash in {fld}")
        sec_ids: set[str] = set()
        lbl = L["label"]
        if lbl is not None:
            if set(lbl) != {"setid", "version", "published_date", "effective_date", "path"}:
                problems.append(f"{lid}: label keys {sorted(lbl)}")
            xml = ROOT / lbl["path"]
            if not xml.exists():
                problems.append(f"{lid}: label XML missing {lbl['path']}")
            else:
                root = etree.parse(str(xml)).getroot()
                got = (root.find("v3:setId", g.NS).get("root"), int(root.find("v3:versionNumber", g.NS).get("value")),
                       root.find("v3:effectiveTime", g.NS).get("value")[:8])
                if got != (lbl["setid"], lbl["version"], lbl["effective_date"]):
                    problems.append(f"{lid}: label XML {got} != {lbl}")
                if lbl["published_date"] and lbl["published_date"] > L["date"]:
                    problems.append(f"{lid}: label published after the letter date")
                sec_ids = {s["id"] for s in g.iter_sections(str(xml))}
        for r in recs:
            rid = r["record_id"]
            v = r["verified"]
            if set(v) != {"claim_in_letter", "quote_in_letter", "claim_in_exhibit"}:
                problems.append(f"{rid}: verified keys {sorted(v)}")
                continue
            if v["quote_in_letter"] is not True:
                problems.append(f"{rid}: quote_in_letter is not true")
            if r["record_kind"] == "claim":
                if not r["claim_text"]:
                    problems.append(f"{rid}: claim without claim_text")
                if v["claim_in_letter"] is not True:
                    problems.append(f"{rid}: claim_in_letter is not true")
                if has_pdf and v["claim_in_exhibit"] is None:
                    problems.append(f"{rid}: claim_in_exhibit missing although an exhibit exists")
                if not r["checkable_from_label"] and not r["needs_other_reference"]:
                    problems.append(f"{rid}: claim not checkable but needs_other_reference false")
            else:
                if r["claim_text"] is not None or v["claim_in_letter"] is not None:
                    problems.append(f"{rid}: non-claim record carries a claim")
            if not has_pdf and v["claim_in_exhibit"] is not None:
                problems.append(f"{rid}: claim_in_exhibit set without an exhibit")
            if (r["record_kind"] == "omission") != bool(r["omitted_risks"]):
                problems.append(f"{rid}: omitted_risks must be listed for omissions only")
            if r["record_kind"] == "presentation" and r["checkable_from_label"]:
                problems.append(f"{rid}: presentation marked checkable")
            if not r["categories"]:
                problems.append(f"{rid}: no categories")
            for sid in r["label_section_ids"]:
                if sid not in sec_ids:
                    problems.append(f"{rid}: section id {sid} not in pinned label")
            if r["label_section_ids"] and not r["label_sections_cited"]:
                problems.append(f"{rid}: section ids without a cited section")
            for fld in ("fda_reasoning", "location"):
                if r[fld] and dash.search(r[fld]):
                    problems.append(f"{rid}: en or em dash in {fld}")
        case = ROOT / "data" / "cases" / lid / "case.json"
        if not case.exists():
            problems.append(f"{lid}: case.json missing")
        else:
            c = json.loads(case.read_text(encoding="utf-8"))
            if set(c) != {"letter", "records", "piece", "label_path"}:
                problems.append(f"{lid}: case.json keys {sorted(c)}")
            elif c["letter"] != L or c["records"] != recs or c["piece"] is not None or \
                    c["label_path"] != (lbl["path"] if lbl else None):
                problems.append(f"{lid}: case.json differs from the part files")

    kinds: dict[str, int] = {}
    for r in records:
        kinds[r["record_kind"]] = kinds.get(r["record_kind"], 0) + 1
    print(json.dumps({"letters": len(letters), "in_scope": sum(L["in_scope"] for L in letters), "records": len(records),
                      "by_kind": kinds, "problems": len(problems)}))
    if problems:
        print("\n".join(problems))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
