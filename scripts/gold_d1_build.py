"""Build part d1 of the gold set from scripts/gold_d1_data.py.

For every letter it checks the curated records against the sources, then writes
  data/cases/<letter_id>/case.json
  data/gold/parts/d1.letters.jsonl
  data/gold/parts/d1.records.jsonl
  data/gold/parts/d1.verify_report.json   (match details: method, exhibit ratio, page, mode)

Checks (the same normalization as scripts/gold_tools.py):
  * claim_in_letter / quote_in_letter: gold_tools.contains() against the letter's extracted text
    (plus any OCR text of image only letter pages kept in the case folder). Two documented
    relaxations: a claim the letter prints across a page break is checked as its parts, in order
    (record key "parts"); and a word hyphenated in the letter but joined in the extracted text
    (for example "attention-grabbing" extracted as "attentiongrabbing") matches when both sides
    are compared with intra-word hyphens removed.
  * claim_in_exhibit: gold_tools find-in-exhibit logic over every downloaded exhibit PDF (text layer
    first, then the cached OCR); found at ratio >= 0.85. Below that, a claim counts as found only when
    its page was looked at (gold_d1_data.EXHIBIT_SEEN, with the reason the ratio is low: reading order
    across columns or storyboard frames, stylized type, or FDA's own bracketed insertions and
    elisions) and at least 80% of its word tokens occur on that page. The basis is recorded per
    record in d1.verify_report.json ("tool", "tool_ratio_0.80+look" or "look+token_coverage").
  * label_section_ids exist in the pinned SPL XML; omitted_risks are exact section titles there.

  python scripts/gold_d1_build.py [--no-exhibit]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import gold_tools as g  # noqa: E402
import gold_d1_data as D  # noqa: E402

PART = "d1"
CATS = ["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"]
OUT_DIR = ROOT / "data" / "gold" / "parts"


def _dehyphen(s: str) -> str:
    s = g.norm(s)
    return re.sub(r"(?<=[a-z0-9])-(?=[a-z0-9])", "", s)


def in_text(text: str, s: str) -> str | None:
    """Return the method that found s in text ('exact' or 'dehyphenated'), or None."""
    if g.contains(text, s):
        return "exact"
    if g.contains(_dehyphen(text), _dehyphen(s)):
        return "dehyphenated"
    return None


def _stripped(x: str) -> str:
    return re.sub(r"[^a-z0-9%]+", " ", g.norm(x)).strip()


def parts_in_order(text: str, parts: list[str]) -> bool:
    hay = _stripped(text)
    pos = 0
    for p in parts:
        i = hay.find(_stripped(p), pos)
        if i < 0:
            return False
        pos = i + len(_stripped(p))
    return True


def letter_text(L: dict) -> str:
    txt = Path(D.R_DOMAIN) / "letters" / "txt" / f"{L['stem']}.txt"
    text = txt.read_text(encoding="utf-8", errors="ignore")
    for extra in L.get("extra_text", []):
        text += "\n" + (ROOT / "data" / "cases" / L["letter_id"] / extra).read_text(encoding="utf-8")
    return text


def exhibit_files(L: dict) -> list[Path]:
    return sorted((ROOT / "data" / "cases" / L["letter_id"]).glob("exhibit-*.pdf"),
                  key=lambda p: int(re.search(r"exhibit-(\d+)", p.name).group(1)))


_STOP = {"the", "and", "of", "to", "in", "for", "with", "is", "are", "your", "you", "on", "or", "a", "an", "be", "that", "this"}


def text_layer_usable(files: list[Path]) -> bool | None:
    """True when the exhibits' text layer holds real English text: on average at least 5 common
    function words per page. Character counts alone mislead: the TEVIMBRA text layer has 7,500
    characters per page of font-encoded junk, and the HEMADY layer only printer marks."""
    if not files:
        return None
    import pymupdf

    stop = pages = 0
    for f in files:
        doc = pymupdf.open(f)
        pages += doc.page_count
        for p in doc:
            stop += sum(1 for w in re.findall(r"[A-Za-z]+", p.get_text("text")) if w.lower() in _STOP)
    return stop >= 5 * pages


_page_cache: dict[tuple[str, str], list[str]] = {}


def _pages(path: Path, mode: str) -> list[str]:
    key = (str(path), mode)
    if key not in _page_cache:
        _page_cache[key] = g._text_layer_pages(str(path)) if mode == "text_layer" else g._ocr_pages(str(path))
    return _page_cache[key]


def find_in_exhibits(files: list[Path], claim: str) -> dict:
    best = {"ratio": 0.0, "file": None, "page": None, "mode": None}
    for f in files:
        for mode in ("text_layer", "ocr"):
            r, pg = g._best_in_pages(_pages(f, mode), claim)
            if r > best["ratio"]:
                best = {"ratio": round(r, 3), "file": f.name, "page": pg, "mode": mode}
            if mode == "text_layer" and r >= 0.85:
                break
    return best


def token_coverage(path: Path, pages: list[int], claim: str) -> float:
    """Share of the claim's word tokens found on the given exhibit pages (text layer and OCR).

    Square brackets are dropped first, so FDA's alterations such as [d]oes or [PFS] count as words.
    A token counts when it occurs as a whole word, or (4 or more characters) inside the page text
    with spaces removed, which tolerates footnote letters glued to words and OCR joining words.
    """
    texts = []
    for mode in ("text_layer", "ocr"):
        pp = _pages(path, mode)
        texts += [pp[i] for i in pages if 0 <= i < len(pp)]
    hay = " " + _stripped(" ".join(texts)) + " "
    hay_ns = hay.replace(" ", "")
    toks = re.findall(r"[a-z0-9%]+", g.norm(claim.replace("[", "").replace("]", "")))
    if not toks:
        return 0.0
    if "".join(toks) in hay_ns:  # whole claim present once spaces are ignored (OCR joined words)
        return 1.0
    hit = sum(1 for t in toks if f" {t} " in hay or (len(t) >= 4 and t in hay_ns))
    return round(hit / len(toks), 3)


def label_sections(label: dict | None) -> dict[str, str]:
    if not label:
        return {}
    return {s["id"]: s["title"] for s in g.iter_sections(str(ROOT / label["path"]))}


def build(check_exhibits: bool = True) -> tuple[list[dict], list[dict], dict]:
    letters_out, records_out, report = [], [], {}
    for L in D.LETTERS:
        lid = L["letter_id"]
        text = letter_text(L)
        files = exhibit_files(L)
        label = D.LABELS[L["label_key"]] if L.get("label_key") else None
        secs = label_sections(label)
        titles = {" ".join(t.split()) for t in secs.values()}
        rep = {"records": [], "problems": []}
        recs = []
        for n, r in enumerate(L["records"], start=1):
            rid = f"{lid}#r{n}"
            rr = {"record_id": rid}
            claim = r["claim"]
            if r["kind"] == "claim":
                if not claim:
                    rep["problems"].append(f"{rid}: claim record without claim_text")
                if r.get("parts"):
                    ok = parts_in_order(text, r["parts"])
                    method = "parts" if ok else None
                    joined = _stripped(" ".join(r["parts"]))
                    if _stripped(claim) != joined:
                        rep["problems"].append(f"{rid}: parts do not join to claim_text")
                else:
                    method = in_text(text, claim)
                claim_in_letter = method is not None
                rr["claim_method"] = method
            else:
                if claim:
                    rep["problems"].append(f"{rid}: {r['kind']} record carries claim_text")
                claim_in_letter = None
            qm = in_text(text, r["quote"])
            rr["quote_method"] = qm
            claim_in_exhibit = None
            if r["kind"] == "claim" and files and check_exhibits:
                hit = find_in_exhibits(files, claim)
                seen = D.EXHIBIT_SEEN.get(rid)
                basis = None
                if hit["ratio"] >= 0.85:
                    basis = "tool"
                elif seen:
                    path = next((f for f in files if f.name == seen["file"]), None)
                    cov = token_coverage(path, seen["pages"], claim) if path else 0.0
                    seen = {**seen, "token_coverage": cov}
                    if cov >= 0.8:
                        basis = "tool_ratio_0.80+look" if hit["ratio"] >= 0.80 else "look+token_coverage"
                    elif seen.get("ocr_illegible"):
                        basis = "look (part of the claim is too small for OCR)"
                    else:
                        rep["problems"].append(f"{rid}: looked at exhibit but token coverage {cov} < 0.8")
                claim_in_exhibit = basis is not None
                rr["exhibit"] = {**hit, "basis": basis, "look": seen}
            for sid in r["ids"]:
                if sid not in secs:
                    rep["problems"].append(f"{rid}: section id {sid} not in pinned label")
            rr["ids"] = {sid: secs.get(sid) for sid in r["ids"]}
            if label:
                for t in r["omitted"]:
                    if " ".join(t.split()) not in titles:
                        rep["problems"].append(f"{rid}: omitted risk title not in label: {t}")
            if r["kind"] == "omission" and not r["omitted"]:
                rep["problems"].append(f"{rid}: omission without omitted_risks")
            for c in r["cats"]:
                if c not in CATS:
                    rep["problems"].append(f"{rid}: bad category {c}")
            if not claim_in_letter and claim_in_letter is not None:
                rep["problems"].append(f"{rid}: claim not found in letter text")
            if not qm:
                rep["problems"].append(f"{rid}: quote not found in letter text")
            recs.append({
                "record_id": rid,
                "letter_id": lid,
                "record_kind": r["kind"],
                "claim_text": claim if r["kind"] == "claim" else None,
                "location": r["loc"],
                "categories": [c for c in CATS if c in r["cats"]],
                "fda_reasoning": r["why"],
                "fda_quote": r["quote"],
                "label_sections_cited": r["cited"],
                "label_section_ids": r["ids"] if label else [],
                "omitted_risks": r["omitted"] if r["kind"] == "omission" else [],
                "checkable_from_label": bool(r["checkable"]),
                "needs_other_reference": bool(r["other"]),
                "verified": {"claim_in_letter": claim_in_letter, "quote_in_letter": qm is not None,
                             "claim_in_exhibit": claim_in_exhibit},
            })
            rep["records"].append(rr)
        cats = [c for c in CATS if any(c in r["categories"] for r in recs)]
        has_unit = any((r["record_kind"] == "claim" and r["checkable_from_label"]) or r["record_kind"] == "omission" for r in recs)
        in_scope = bool(has_unit and files and label)
        rel_files = [str(f.relative_to(ROOT)).replace("\\", "/") for f in files]
        letter = {
            "letter_id": lid,
            "date": L["date"],
            "letter_type": L["letter_type"],
            "company": L["company"],
            "brand": L["brand"],
            "generic": L["generic"],
            "letter_url": L["letter_url"],
            "material_type": L["material_type"],
            "material_description": L["material_description"],
            "exhibit_urls": L["exhibit_urls"],
            "exhibit_files": rel_files,
            "exhibit_text_layer": text_layer_usable(files),
            "label": dict(label) if label else None,
            "in_scope": in_scope,
            "scope_note": L["scope_note"],
            "categories": cats,
        }
        case = {"letter": letter, "records": recs, "piece": None, "label_path": label["path"] if label else None}
        case_dir = ROOT / "data" / "cases" / lid
        case_dir.mkdir(parents=True, exist_ok=True)
        (case_dir / "case.json").write_text(json.dumps(case, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        letters_out.append(letter)
        records_out.extend(recs)
        report[lid] = rep
    return letters_out, records_out, report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-exhibit", action="store_true", help="skip find-in-exhibit (faster dry run)")
    a = ap.parse_args()
    letters, records, report = build(check_exhibits=not a.no_exhibit)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_DIR / f"{PART}.letters.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        for x in letters:
            fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    with open(OUT_DIR / f"{PART}.records.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        for x in records:
            fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    (OUT_DIR / f"{PART}.verify_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    known = {r["record_id"] for r in records if r["record_kind"] == "claim"}
    stray = [k for k in D.EXHIBIT_SEEN if k not in known]
    problems = [p for rep in report.values() for p in rep["problems"]] + [f"EXHIBIT_SEEN key is not a claim record: {k}" for k in stray]
    kinds = {}
    for r in records:
        kinds[r["record_kind"]] = kinds.get(r["record_kind"], 0) + 1
    print(json.dumps({"letters": len(letters), "in_scope": sum(x["in_scope"] for x in letters), "records": len(records),
                      "by_kind": kinds, "problems": problems}, indent=1))


if __name__ == "__main__":
    main()
