"""Build gold set part d2 (the 29 letters issued in 2026) from scripts/gold_d2_specs.py.

  python scripts/gold_d2_build.py [--only LETTER_ID ...] [--no-exhibits] [--cache DIR]

For every record it checks the claim and the FDA quote against the letter text with gold_tools.contains
(case, whitespace, quote and dash normalization). When that exact check fails it tries, in order, fallbacks
for known text-extraction artifacts and reports which one matched:
  hyphen     hyphens ignored on both sides (pdftotext drops the hyphen of "NON-\\nOPIOID" or "CD30-\\nexpressing")
  bullet     sub-bullet glyphs ("o", "•") removed (nested bullets that the letter prints inside one quotation)
  pagebreak  the text continues after a page header or footnote block (gap must contain a "Page N" marker)
  ocr        RapidOCR of letter pages that have no text layer (spec "ocr_pages"), exact or ratio >= 0.9
Every claim is then searched in the exhibit PDFs (text layer first, then the cached OCR, as in
gold_tools find-in-exhibit); claim_in_exhibit is True at ratio >= 0.85, or as set by a visual check in the spec.

Writes data/cases/<letter_id>/case.json, data/gold/parts/d2.letters.jsonl, d2.records.jsonl and
d2.verify_report.json (unless --only is given, which only prints the report).
"""
from __future__ import annotations

import argparse
import json
import logging
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gold_tools as g  # noqa: E402
import gold_d2_specs as specs  # noqa: E402

ROOT = g.ROOT
R = ROOT / "data" / "sources"  # public FDA inputs vendored into the repo
CURATED = R / "opdp_letters_2023_2026_curated.jsonl"
TXT = R / "letters" / "txt"
PDFS = R / "letters"
PARTS = ROOT / "data" / "gold" / "parts"
CASES = ROOT / "data" / "cases"
CATS = ["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"]
FOUND = 0.85
LETTER_KEYS = ["letter_id", "date", "letter_type", "company", "brand", "generic", "letter_url", "material_type",
               "material_description", "exhibit_urls", "exhibit_files", "exhibit_text_layer", "label", "in_scope",
               "scope_note", "categories"]

logging.getLogger("RapidOCR").setLevel(logging.WARNING)


# ------------------------------------------------------------------ letter checks

def _strip(x: str) -> str:
    return re.sub(r"[^a-z0-9%]+", " ", x).strip()


def _flat(x: str, debullet: bool = False) -> str:
    """Normalized, hyphen-free, punctuation-free form used by the fallbacks."""
    n = g.norm(x)
    if debullet:
        n = re.sub(r"(?<=\s)[o•◦▪](?=\s)", " ", f" {n} ")
    return _strip(n.replace("-", ""))


def _pagebreak(hay: str, needle: str) -> bool:
    toks = needle.split()
    for k in range(len(toks) - 1, 0, -1):
        pre, post = " ".join(toks[:k]), " ".join(toks[k:])
        if len(pre) < 15:
            break
        i = hay.find(pre)
        while i != -1:
            j = i + len(pre)
            m = hay.find(post, j)
            if m != -1 and m - j <= 3000 and re.search(r"\bpage \d+\b", hay[j:m]):
                return True
            i = hay.find(pre, i + 1)
    return False


def letter_check(text: str, s: str, ocr_text: str | None) -> tuple[bool, str]:
    if not s:
        return False, "empty"
    if g.contains(text, s):
        return True, "exact"
    ns = _flat(s)
    if ns and ns in _flat(text):
        return True, "hyphen"
    hb = _flat(text, debullet=True)
    if ns and ns in hb:
        return True, "bullet"
    if _pagebreak(hb, ns):
        return True, "pagebreak"
    if ocr_text:
        if g.contains(ocr_text, s) or (ns and ns in _flat(ocr_text, debullet=True)):
            return True, "ocr"
        if ns and ns.replace(" ", "") in _flat(ocr_text, debullet=True).replace(" ", ""):
            return True, "ocr_nospace"  # OCR often drops a space next to a symbol, e.g. "LIGHTER™by"
        r = g.best_ratio(ocr_text, s)
        if r >= 0.9:
            return True, f"ocr_fuzzy:{r:.3f}"
    return False, "missing"


def letter_ocr(spec: dict, cache_dir: Path) -> str | None:
    if not spec["ocr_pages"]:
        return None
    pdf = PDFS / (Path(spec["text_file"]).stem + ".pdf")
    cache_dir.mkdir(parents=True, exist_ok=True)
    copy = cache_dir / pdf.name
    if not copy.exists():
        shutil.copyfile(pdf, copy)
    pages = g._ocr_pages(str(copy))
    return "\n".join(pages[i] for i in spec["ocr_pages"])


# ------------------------------------------------------------------ exhibits

_pages: dict[str, dict] = {}


def _exhibit(pdf: Path) -> dict:
    key = str(pdf)
    if key not in _pages:
        _pages[key] = {"text": g._text_layer_pages(key), "ocr": None}
    return _pages[key]


def _tokens(x: str) -> list[str]:
    return _strip(g.norm(x).replace("-", " ")).split()


def token_coverage(pages: list[str], s: str) -> tuple[float, int | None]:
    """Diagnostic only: best share of the claim's tokens (with multiplicity) found together inside one window
    of 2n+10 page tokens, in any order. Layout (multi-column pages, a big number printed apart from its
    heading) scrambles OCR reading order, which the sequence ratio punishes; this does not."""
    from collections import Counter

    need = Counter(_tokens(s))
    n = sum(need.values())
    if not n:
        return 0.0, None
    best = (0.0, None)
    w = 2 * n + 10
    for i, pt in enumerate(pages):
        toks = _tokens(pt)
        for start in range(0, max(1, len(toks) - w + 1), 2):
            have = Counter(toks[start:start + w])
            cov = sum(min(c, have[t]) for t, c in need.items()) / n
            if cov > best[0]:
                best = (cov, i)
    return round(best[0], 3), best[1]


def find_in_exhibits(pdfs: list[Path], s: str) -> dict:
    best = {"ratio": 0.0, "file": None, "page": None, "mode": None}
    for pdf in pdfs:
        r, pg = g._best_in_pages(_exhibit(pdf)["text"], s)
        if r > best["ratio"]:
            best = {"ratio": round(r, 3), "file": pdf.name, "page": pg, "mode": "text_layer"}
    if best["ratio"] < FOUND:
        for pdf in pdfs:
            c = _exhibit(pdf)
            if c["ocr"] is None:
                c["ocr"] = g._ocr_pages(str(pdf))
            r, pg = g._best_in_pages(c["ocr"], s)
            if r > best["ratio"]:
                best = {"ratio": round(r, 3), "file": pdf.name, "page": pg, "mode": "ocr"}
    if best["ratio"] < FOUND:
        cov = (0.0, None, None)
        for pdf in pdfs:
            c = _exhibit(pdf)
            for src in ("text", "ocr"):
                if c[src] is None:
                    continue
                v, pg = token_coverage(c[src], s)
                if v > cov[0]:
                    cov = (v, pdf.name, pg)
        best["coverage"] = {"share": cov[0], "file": cov[1], "page": cov[2]}
    return best


WORDLIKE = re.compile(r"[A-Za-z][a-z]+|[A-Z]{2,}|\d[\d.,%]*")


def _wordlike_share(t: str) -> float:
    toks = [w.strip(".,;:()[]\"'“”’!?*®™") for w in t.split()]
    toks = [w for w in toks if w]
    return sum(1 for w in toks if WORDLIKE.fullmatch(w)) / len(toks) if toks else 0.0


def text_layer_flag(pdfs: list[Path]) -> tuple[bool | None, list[list]]:
    """True when every page of every exhibit PDF has a usable text layer: at least 50 characters, and at least
    60% of its tokens word-like (some FDA exhibits carry a junk OCR layer, e.g. "(lf nte,czo «M'CCMlllf")."""
    if not pdfs:
        return None, []
    import pymupdf

    per = []
    for p in pdfs:
        for pg in pymupdf.open(str(p)):
            t = pg.get_text("text")
            per.append([p.name, pg.number, len(t.strip()), round(_wordlike_share(t), 2)])
    return all(n >= 50 and s >= 0.6 for _, _, n, s in per), per


# ------------------------------------------------------------------ build

def build_letter(spec: dict, row: dict, cache_dir: Path, do_exhibits: bool) -> tuple[dict, list[dict], list[dict]]:
    lid = spec["letter_id"]
    text = (TXT / spec["text_file"]).read_text(encoding="utf-8", errors="ignore")
    ocr_text = letter_ocr(spec, cache_dir)
    pdfs = sorted((CASES / lid).glob("exhibit-*.pdf"), key=lambda p: int(re.search(r"exhibit-(\d+)", p.name).group(1)))
    urls = [re.sub(r"\s*\([A-Za-z0-9]+\)\s*$", "", u).strip() for u in row["promo_material_urls"]]
    recs, report = [], []
    for n, r in enumerate(spec["records"], start=1):
        rid = f"{lid}#r{n}"
        cl_ok, cl_how = None, None
        if r["kind"] == "claim":
            cl_ok, cl_how = letter_check(text, r["claim"], ocr_text)
        q_ok, q_how = letter_check(text, r["quote"], ocr_text)
        ex, exinfo = None, None
        if r["kind"] == "claim" and pdfs:
            if do_exhibits:
                exinfo = find_in_exhibits(pdfs, r["claim"])
                ex = exinfo["ratio"] >= FOUND
            if r.get("exh") is not None:
                ex = bool(r["exh"])
        recs.append({
            "record_id": rid,
            "letter_id": lid,
            "record_kind": r["kind"],
            "claim_text": r["claim"] if r["kind"] == "claim" else None,
            "location": r["loc"],
            "categories": list(r["cats"]),
            "fda_reasoning": r["why"],
            "fda_quote": r["quote"],
            "label_sections_cited": list(r["cited"]),
            "label_section_ids": list(r["ids"]),
            "omitted_risks": list(r["omitted"]) if r["kind"] == "omission" else [],
            "checkable_from_label": bool(r["check"]),
            "needs_other_reference": bool(r["other"]),
            "verified": {"claim_in_letter": cl_ok, "quote_in_letter": q_ok, "claim_in_exhibit": ex},
        })
        report.append({"record_id": rid, "kind": r["kind"], "claim_check": cl_how, "quote_check": q_how,
                       "exhibit": exinfo, "exhibit_override": r.get("exh"), "note": r.get("note"),
                       "claim": (r["claim"] or "")[:90]})
    tl, per_page = text_layer_flag(pdfs)
    if spec.get("text_layer") is not None:
        tl = spec["text_layer"]
    cats = [c for c in CATS if any(c in rec["categories"] for rec in recs)]
    if spec["in_scope"] is not None:
        in_scope = spec["in_scope"]
    else:
        in_scope = bool(spec["label"]) and bool(pdfs) and any(
            (rec["record_kind"] == "claim" and rec["checkable_from_label"]) or rec["record_kind"] == "omission"
            for rec in recs)
    letter = {
        "letter_id": lid,
        "date": spec["date"],
        "letter_type": spec["letter_type"],
        "company": spec["company"],
        "brand": spec["brand"],
        "generic": spec["generic"],
        "letter_url": row["letter_url"],
        "material_type": spec["material_type"],
        "material_description": spec["material_description"],
        "exhibit_urls": urls,
        "exhibit_files": [str(p.relative_to(ROOT)).replace("\\", "/") for p in pdfs],
        "exhibit_text_layer": tl,
        "label": spec["label"],
        "in_scope": in_scope,
        "scope_note": spec["scope_note"],
        "categories": cats,
    }
    assert list(letter) == LETTER_KEYS
    return letter, recs, [{"letter_id": lid, "text_chars_per_page": per_page, "records": report}]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--no-exhibits", action="store_true")
    ap.add_argument("--cache", default=str(Path(tempfile.gettempdir()) / "gold_d2_letter_ocr"))
    a = ap.parse_args()

    rows = {}
    for line in CURATED.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        rows[row["text_file"]] = row
    letters, records, report = [], [], []
    for spec in specs.LETTERS:
        if a.only and spec["letter_id"] not in a.only:
            continue
        letter, recs, rep = build_letter(spec, rows[spec["text_file"]], Path(a.cache), not a.no_exhibits)
        letters.append(letter)
        records.extend(recs)
        report.extend(rep)
        if not a.only:
            case = {"letter": letter, "records": recs, "piece": None,
                    "label_path": letter["label"]["path"] if letter["label"] else None}
            (CASES / letter["letter_id"]).mkdir(parents=True, exist_ok=True)
            (CASES / letter["letter_id"] / "case.json").write_text(
                json.dumps(case, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # console summary: every record whose letter check needed a fallback or whose exhibit check is not clean
    for rep in report:
        for r in rep["records"]:
            ex = r["exhibit"]
            flags = []
            if r["claim_check"] not in (None, "exact"):
                flags.append(f"claim:{r['claim_check']}")
            if r["quote_check"] != "exact":
                flags.append(f"quote:{r['quote_check']}")
            if ex is not None and ex["ratio"] < FOUND:
                cov = ex.get("coverage") or {}
                flags.append(f"exhibit:{ex['ratio']}@{ex['file']}p{ex['page']}/{ex['mode']}"
                             f" cov:{cov.get('share')}@{cov.get('file')}p{cov.get('page')}"
                             + (f" override={r['exhibit_override']}" if r["exhibit_override"] is not None else ""))
            if flags:
                print(r["record_id"].split("_", 1)[1], "|", " ".join(flags), "|", r["claim"][:70])
    n_bad = sum(1 for rec in records if rec["verified"]["quote_in_letter"] is not True
                or (rec["record_kind"] == "claim" and rec["verified"]["claim_in_letter"] is not True))
    print(f"letters={len(letters)} records={len(records)} letter_check_failures={n_bad}")

    if not a.only:
        PARTS.mkdir(parents=True, exist_ok=True)
        with open(PARTS / "d2.letters.jsonl", "w", encoding="utf-8", newline="\n") as f:
            for letter in letters:
                f.write(json.dumps(letter, ensure_ascii=False) + "\n")
        with open(PARTS / "d2.records.jsonl", "w", encoding="utf-8", newline="\n") as f:
            for rec in records:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        (PARTS / "d2.verify_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n",
                                                     encoding="utf-8")
        print("wrote", PARTS / "d2.letters.jsonl", PARTS / "d2.records.jsonl", PARTS / "d2.verify_report.json")


if __name__ == "__main__":
    main()
