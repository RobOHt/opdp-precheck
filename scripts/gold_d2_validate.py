"""Validate gold set part d2 (data/gold/parts/d2.letters.jsonl, d2.records.jsonl and the case manifests).

  python scripts/gold_d2_validate.py

Checks: every line parses; letters and records validate against precheck.models (extra keys forbidden);
the 29 letters match the curated 2026 rows; record ids are f"{letter_id}#r{n}" and unique; every record's
letter exists; claim_text is set exactly for claims; verified has the three keys with claim_in_letter True
for claims (None otherwise), quote_in_letter True, claim_in_exhibit None when there is no exhibit PDF or no
claim; omitted_risks only on omissions; label dicts carry exactly setid, version, published_date,
effective_date, path and the XML exists; every label_section_id resolves in the pinned XML (as printed by
gold_tools sections); exhibit files exist; letter categories equal the union of its records' categories;
in_scope follows the brief's rule (ALA-3000 excepted, no label); case.json matches the jsonl lines and the
CaseManifest model; prose fields carry no em or en dashes. Exits 1 on any failure.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
import gold_tools as g  # noqa: E402
from precheck.models import CATEGORIES, CaseManifest, GoldLetter, GoldRecord  # noqa: E402

PARTS = ROOT / "data" / "gold" / "parts"
CURATED = ROOT / "data" / "sources" / "opdp_letters_2023_2026_curated.jsonl"
LABEL_KEYS = {"setid", "version", "published_date", "effective_date", "path"}
VERIFIED_KEYS = {"claim_in_letter", "quote_in_letter", "claim_in_exhibit"}
DASHES = ("\u2013", "\u2014")
NO_LABEL_OK = {"2026-08-21_ALA-3000_194514"}

errors: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def load_jsonl(path: Path) -> list[dict]:
    out = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            err(f"{path.name}:{i} blank line")
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError as e:
            err(f"{path.name}:{i} does not parse: {e}")
    return out


def main() -> int:
    letters = load_jsonl(PARTS / "d2.letters.jsonl")
    records = load_jsonl(PARTS / "d2.records.jsonl")

    # expected letters: every curated row issued in 2026
    rows = [json.loads(x) for x in CURATED.read_text(encoding="utf-8").splitlines() if x.strip()]
    expected = {r["text_file"] for r in rows if r["issued_date"].endswith("2026")}
    if len(expected) != 29:
        err(f"curated file has {len(expected)} 2026 rows, expected 29")
    if len(letters) != len(expected):
        err(f"{len(letters)} letters written, {len(expected)} expected")

    by_id: dict[str, dict] = {}
    section_ids: dict[str, set[str]] = {}
    for L in letters:
        lid = L.get("letter_id", "?")
        try:
            GoldLetter.model_validate(L)
        except Exception as e:  # noqa: BLE001
            err(f"letter {lid}: model: {e}")
        if lid in by_id:
            err(f"duplicate letter {lid}")
        by_id[lid] = L
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", L.get("date", "")) or not lid.startswith(L.get("date", "#")):
            err(f"letter {lid}: bad date {L.get('date')}")
        if not L.get("letter_url", "").startswith("https://www.fda.gov/"):
            err(f"letter {lid}: bad letter_url")
        for f in L.get("exhibit_files", []):
            if not (ROOT / f).exists() or not f.startswith(f"data/cases/{lid}/exhibit-"):
                err(f"letter {lid}: exhibit file missing or misplaced: {f}")
        if L.get("exhibit_files") and L.get("exhibit_text_layer") is None:
            err(f"letter {lid}: exhibit files but exhibit_text_layer is None")
        if not L.get("exhibit_files") and L.get("exhibit_text_layer") is not None:
            err(f"letter {lid}: no exhibit files but exhibit_text_layer set")
        lab = L.get("label")
        if lab is None:
            if lid not in NO_LABEL_OK:
                err(f"letter {lid}: label is null")
        else:
            if set(lab) != LABEL_KEYS:
                err(f"letter {lid}: label keys {sorted(lab)}")
            elif not (ROOT / lab["path"]).exists():
                err(f"letter {lid}: label XML missing {lab['path']}")
            else:
                section_ids[lid] = {s["id"] for s in g.iter_sections(str(ROOT / lab["path"]))}
                if f"/{lab['setid']}/v{lab['version']}.xml" not in lab["path"]:
                    err(f"letter {lid}: label path does not match setid/version")
        for field in ("scope_note", "material_description"):
            if any(d in L.get(field, "") for d in DASHES):
                err(f"letter {lid}: dash in {field}")

    seen_rids = set()
    per_letter: dict[str, list[dict]] = {}
    for rec in records:
        rid = rec.get("record_id", "?")
        try:
            GoldRecord.model_validate(rec)
        except Exception as e:  # noqa: BLE001
            err(f"record {rid}: model: {e}")
            continue
        lid = rec["letter_id"]
        if lid not in by_id:
            err(f"record {rid}: unknown letter {lid}")
            continue
        if rid in seen_rids:
            err(f"record {rid}: duplicate id")
        seen_rids.add(rid)
        per_letter.setdefault(lid, []).append(rec)
        n = len(per_letter[lid])
        if rid != f"{lid}#r{n}":
            err(f"record {rid}: expected id {lid}#r{n}")
        kind = rec["record_kind"]
        if not rec["categories"] or any(c not in CATEGORIES for c in rec["categories"]):
            err(f"record {rid}: bad categories {rec['categories']}")
        if len(set(rec["categories"])) != len(rec["categories"]):
            err(f"record {rid}: duplicate categories")
        if not rec["fda_reasoning"].strip() or not rec["fda_quote"].strip():
            err(f"record {rid}: empty reasoning or quote")
        for field in ("fda_reasoning", "location"):
            if any(d in (rec.get(field) or "") for d in DASHES):
                err(f"record {rid}: dash in {field}")
        if (kind == "claim") != (rec["claim_text"] is not None):
            err(f"record {rid}: claim_text must be set exactly for claims")
        if kind == "claim" and not rec["claim_text"].strip():
            err(f"record {rid}: empty claim_text")
        if kind != "omission" and rec["omitted_risks"]:
            err(f"record {rid}: omitted_risks on a {kind} record")
        if rec["checkable_from_label"] and rec["needs_other_reference"]:
            err(f"record {rid}: checkable_from_label and needs_other_reference both true")
        v = rec["verified"]
        if set(v) != VERIFIED_KEYS:
            err(f"record {rid}: verified keys {sorted(v)}")
            continue
        if v["quote_in_letter"] is not True:
            err(f"record {rid}: quote_in_letter is {v['quote_in_letter']}")
        if kind == "claim" and v["claim_in_letter"] is not True:
            err(f"record {rid}: claim_in_letter is {v['claim_in_letter']}")
        if kind != "claim" and v["claim_in_letter"] is not None:
            err(f"record {rid}: claim_in_letter must be None for a {kind} record")
        has_pdf = any(f.endswith(".pdf") for f in by_id[lid]["exhibit_files"])
        if kind == "claim" and has_pdf and not isinstance(v["claim_in_exhibit"], bool):
            err(f"record {rid}: claim_in_exhibit must be a bool when an exhibit exists")
        if (kind != "claim" or not has_pdf) and v["claim_in_exhibit"] is not None:
            err(f"record {rid}: claim_in_exhibit must be None (no exhibit or no claim)")
        ids = section_ids.get(lid)
        if rec["label_section_ids"] and ids is None:
            err(f"record {rid}: section ids but no label")
        for sid in rec["label_section_ids"]:
            if ids is not None and sid not in ids:
                err(f"record {rid}: section id {sid} not in pinned label")
        if rec["label_section_ids"] and not rec["label_sections_cited"]:
            err(f"record {rid}: section ids without a cited section")

    for lid, L in by_id.items():
        recs = per_letter.get(lid, [])
        if not recs:
            err(f"letter {lid}: no records")
            continue
        union = {c for r in recs for c in r["categories"]}
        if set(L["categories"]) != union or len(L["categories"]) != len(union):
            err(f"letter {lid}: categories {L['categories']} != union {sorted(union)}")
        rule = (L["label"] is not None and any(f.endswith(".pdf") for f in L["exhibit_files"]) and any(
            (r["record_kind"] == "claim" and r["checkable_from_label"]) or r["record_kind"] == "omission" for r in recs))
        if L["in_scope"] != rule:
            err(f"letter {lid}: in_scope {L['in_scope']} disagrees with the rule ({rule})")
        if not L["in_scope"] and not L["scope_note"].strip():
            err(f"letter {lid}: out of scope without a scope_note")
        case_path = ROOT / "data" / "cases" / lid / "case.json"
        if not case_path.exists():
            err(f"letter {lid}: case.json missing")
            continue
        case = json.loads(case_path.read_text(encoding="utf-8"))
        try:
            CaseManifest.model_validate(case)
        except Exception as e:  # noqa: BLE001
            err(f"letter {lid}: case.json model: {e}")
        if case.get("letter") != L or case.get("records") != recs or case.get("piece") is not None:
            err(f"letter {lid}: case.json differs from the jsonl lines")
        if case.get("label_path") != (L["label"]["path"] if L["label"] else None):
            err(f"letter {lid}: case.json label_path mismatch")

    claims = [r for r in records if r["record_kind"] == "claim"]
    print(f"letters={len(letters)} in_scope={sum(L['in_scope'] for L in letters)} records={len(records)} "
          f"claims={len(claims)} omissions={sum(r['record_kind'] == 'omission' for r in records)} "
          f"presentations={sum(r['record_kind'] == 'presentation' for r in records)} "
          f"checkable_claims={sum(r['checkable_from_label'] for r in claims)} "
          f"claims_in_exhibit={sum(r['verified']['claim_in_exhibit'] is True for r in claims)}/"
          f"{sum(r['verified']['claim_in_exhibit'] is not None for r in claims)}")
    if errors:
        print(f"FAILED with {len(errors)} error(s):")
        for e in errors:
            print("  " + e)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
