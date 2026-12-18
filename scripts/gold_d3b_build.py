"""Build part d3b of the gold set from scripts/gold_d3b_data.py.

  python scripts/gold_d3b_build.py [--no-ocr]

For every letter it:
* checks the pinned label XML (setid, version, effective date) and resolves omitted risk titles and section ids,
* verifies every claim and FDA quote verbatim against the letter text with the shared normalization
  (gold_tools.contains); when the extracted .txt joined a hyphenated word across a line break, it falls back
  to the letter PDF's own text with line-break hyphens kept (reported as source "pdf"),
* checks every claim against the downloaded exhibit with the shared matcher (text layer first, then the cached
  RapidOCR text; ratio 0.85 or more counts as found), applying EXHIBIT_OVERRIDES made after looking at the page,
* writes data/gold/parts/d3b.letters.jsonl, d3b.records.jsonl, d3b.verify_report.json and
  data/cases/<letter_id>/case.json.
--no-ocr skips OCR for exhibits whose OCR cache does not exist yet (claim_in_exhibit then comes from the
text layer only); use it only for a dry run.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gold_tools as g  # noqa: E402
from gold_d3b_data import EXHIBIT_OVERRIDES, LABELS, LETTERS  # noqa: E402

ROOT = g.ROOT
DOMAIN = ROOT / "data" / "sources"  # public FDA inputs vendored into the repo
LETTER_DIR = DOMAIN / "letters"
CURATED = DOMAIN / "opdp_letters_2023_2026_curated.jsonl"
PARTS = ROOT / "data" / "gold" / "parts"
CODES = ["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"]
DASHES = ("\u2013", "\u2014")


def curated_rows() -> dict[str, dict]:
    rows = [json.loads(line) for line in CURATED.read_text(encoding="utf-8").splitlines() if line.strip()]
    return {r["text_file"]: r for r in rows}


def pdf_text_keep_hyphens(text_file: str) -> str | None:
    """The letter PDF's text with a hyphen at a line break kept as a hyphen ("forget-\\nyou" -> "forget-you")."""
    pdf = LETTER_DIR / (Path(text_file).stem + ".pdf")
    if not pdf.exists():
        return None
    import pymupdf

    text = "\n".join(p.get_text("text") for p in pymupdf.open(pdf))
    return re.sub(r"-[ \t]*\n[ \t]*", "-", text)


def section_index(xml_path: Path) -> list[dict]:
    return list(g.iter_sections(str(xml_path)))


def all_risk_titles(sections: list[dict]) -> list[str]:
    boxed = [s["title"] for s in sections if s["code"] == "34066-1" and s["level"] == 1 and s["title"]]
    contra = [s["title"] for s in sections if s["code"] == "34070-3" and s["level"] == 1]
    wp = [s for s in sections if s["code"] == "43685-7" and s["level"] == 1]
    assert len(contra) == 1 and len(wp) == 1, (contra, wp)
    children = [s["title"] for s in sections if s["parent_id"] == wp[0]["id"] and s["title"]]
    return boxed + contra + children


def resolve_omitted(entries: list[str], sections: list[dict]) -> list[str]:
    by_id = {s["id"]: s for s in sections}
    out: list[str] = []
    for e in entries:
        if e == "ALL":
            out += all_risk_titles(sections)
        elif e.startswith("@"):
            s = by_id[e[1:]]
            assert s["title"], f"section {e[1:]} has no title"
            out.append(s["title"])
        else:
            out.append(e)
    return out


def check_label(lbl: dict) -> None:
    root = etree.parse(str(ROOT / lbl["path"])).getroot()
    setid = root.find("v3:setId", g.NS).get("root")
    version = int(root.find("v3:versionNumber", g.NS).get("value"))
    eff = root.find("v3:effectiveTime", g.NS).get("value")[:8]
    assert (setid, version, eff) == (lbl["setid"], lbl["version"], lbl["effective_date"]), (lbl, setid, version, eff)


def text_layer_ok(path: Path) -> bool:
    """Same rule as gold_tools exhibits: usable when the average page has at least 50 characters."""
    import pymupdf

    doc = pymupdf.open(path)
    chars = [len(p.get_text("text").strip()) for p in doc]
    return sum(chars) > 200 * max(1, doc.page_count) * 0.25


def find_in_exhibit(path: Path, claim: str, allow_ocr: bool) -> dict:
    r, pg = g._best_in_pages(g._text_layer_pages(str(path)), claim)
    out = {"ratio": round(r, 3), "page": pg, "mode": "text_layer"}
    if r >= 0.85:
        return out
    if not allow_ocr and not path.with_suffix(".ocr.json").exists():
        out["mode"] = "text_layer_only_no_ocr"
        return out
    r2, pg2 = g._best_in_pages(g._ocr_pages(str(path)), claim)
    if r2 >= r:
        out = {"ratio": round(r2, 3), "page": pg2, "mode": "ocr", "text_layer_ratio": round(r, 3)}
    return out


def prose_ok(*fields: str) -> None:
    for f in fields:
        assert not any(d in (f or "") for d in DASHES), f"en or em dash in prose: {f[:80]}"


def main(allow_ocr: bool) -> int:
    cur = curated_rows()
    letters_out, records_out, report, problems = [], [], [], []
    for spec in LETTERS:
        lid = spec["letter_id"]
        row = cur[spec["text_file"]]
        lbl = LABELS[spec["label"]]
        check_label(lbl)
        sections = section_index(ROOT / lbl["path"])
        sec_ids = {s["id"] for s in sections}
        txt = (LETTER_DIR / "txt" / spec["text_file"]).read_text(encoding="utf-8", errors="ignore")
        pdf_txt = pdf_text_keep_hyphens(spec["text_file"]) if not spec["text_file"].startswith("WL_") else None

        def in_letter(s: str) -> tuple[bool, str | None]:
            if g.contains(txt, s):
                return True, "txt"
            if pdf_txt is not None and g.contains(pdf_txt, s):
                return True, "pdf"
            return False, None

        case_dir = ROOT / "data" / "cases" / lid
        exhibit_urls = [u for u, _ in spec["exhibits"]]
        exhibit_files = [f"data/cases/{lid}/{f}" for _, f in spec["exhibits"] if f]
        for f in exhibit_files:
            assert (ROOT / f).exists(), f
        pdf_exhibits = [ROOT / f for f in exhibit_files if f.endswith(".pdf")]
        text_layer = (any(text_layer_ok(p) for p in pdf_exhibits) if pdf_exhibits else None)
        overrides = EXHIBIT_OVERRIDES.get(lid, {})
        prose_ok(spec["material_description"], spec["scope_note"])

        recs = []
        for n, r in enumerate(spec["records"], start=1):
            rid = f"{lid}#r{n}"
            prose_ok(r["fda_reasoning"], r["location"])
            for c in r["categories"]:
                assert c in CODES, (rid, c)
            for sid in r["label_section_ids"]:
                assert sid in sec_ids, (rid, sid)
            rep = {"record_id": rid}
            claim = r["claim_text"]
            if claim is not None:
                ok, src = in_letter(claim)
                rep["claim_source"] = src
                claim_in_letter = ok
            else:
                claim_in_letter = None
            qok, qsrc = in_letter(r["fda_quote"])
            rep["quote_source"] = qsrc
            claim_in_exhibit = None
            if claim is not None and pdf_exhibits:
                fe = find_in_exhibit(pdf_exhibits[0], claim, allow_ocr)
                rep["exhibit"] = fe
                claim_in_exhibit = fe["ratio"] >= 0.85
                if n in overrides:
                    claim_in_exhibit = overrides[n][0]
                    rep["exhibit"]["override"] = overrides[n][1]
            if claim is not None and not claim_in_letter:
                problems.append(f"{rid}: claim not in letter: {claim[:80]}")
            if not qok:
                problems.append(f"{rid}: quote not in letter: {r['fda_quote'][:80]}")
            rec = {
                "record_id": rid, "letter_id": lid, "record_kind": r["record_kind"], "claim_text": claim,
                "location": r["location"], "categories": r["categories"], "fda_reasoning": r["fda_reasoning"],
                "fda_quote": r["fda_quote"], "label_sections_cited": r["label_sections_cited"],
                "label_section_ids": r["label_section_ids"],
                "omitted_risks": resolve_omitted(r["omitted_risks"], sections) if r["record_kind"] == "omission" else [],
                "checkable_from_label": r["checkable_from_label"], "needs_other_reference": r["needs_other_reference"],
                "verified": {"claim_in_letter": claim_in_letter, "quote_in_letter": qok, "claim_in_exhibit": claim_in_exhibit},
            }
            recs.append(rec)
            report.append(rep)

        gradable = any(x["record_kind"] == "omission" or (x["record_kind"] == "claim" and x["checkable_from_label"]) for x in recs)
        in_scope = bool(gradable and pdf_exhibits)
        cats = [c for c in CODES if any(c in x["categories"] for x in recs)]
        letter = {
            "letter_id": lid, "date": "2025-09-09", "letter_type": row["letter_type"], "company": row["company"],
            "brand": spec["brand"], "generic": row["generic"] or None, "letter_url": row["letter_url"],
            "material_type": row["material_type_curated"], "material_description": spec["material_description"],
            "exhibit_urls": exhibit_urls, "exhibit_files": exhibit_files, "exhibit_text_layer": text_layer,
            "label": lbl, "in_scope": in_scope, "scope_note": spec["scope_note"], "categories": cats,
        }
        letters_out.append(letter)
        records_out += recs
        case_dir.mkdir(parents=True, exist_ok=True)
        (case_dir / "case.json").write_text(json.dumps(
            {"letter": letter, "records": recs, "piece": None, "label_path": lbl["path"]},
            ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    PARTS.mkdir(parents=True, exist_ok=True)
    (PARTS / "d3b.letters.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in letters_out), encoding="utf-8")
    (PARTS / "d3b.records.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in records_out), encoding="utf-8")
    (PARTS / "d3b.verify_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    kinds = {}
    for x in records_out:
        kinds[x["record_kind"]] = kinds.get(x["record_kind"], 0) + 1
    print(json.dumps({"letters": len(letters_out), "in_scope": sum(x["in_scope"] for x in letters_out),
                      "records": len(records_out), "by_kind": kinds,
                      "claims_in_exhibit": sum(1 for x in records_out if x["verified"]["claim_in_exhibit"] is True),
                      "claims_not_in_exhibit": [x["record_id"] for x in records_out if x["verified"]["claim_in_exhibit"] is False],
                      "pdf_fallback": [r["record_id"] for r in report if "pdf" in (r.get("claim_source"), r.get("quote_source"))],
                      "problems": problems}, indent=1))
    return 1 if problems else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-ocr", action="store_true")
    a = ap.parse_args()
    raise SystemExit(main(allow_ocr=not a.no_ocr))
