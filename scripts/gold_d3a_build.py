"""Build part d3a of the gold set from scripts/gold_d3a_data.py.

For every letter it restores the letter's exact characters in claims and quotes, verifies each string verbatim against
the letter text (gold_tools normalization), checks each claim on the exhibit (gold_tools find-in-exhibit logic: text
layer first, then the cached OCR), checks label section ids and omitted risk titles against the pinned SPL XML, and
writes data/cases/<letter_id>/case.json plus data/gold/parts/d3a.letters.jsonl and d3a.records.jsonl.

  python scripts/gold_d3a_build.py [--report <path>]

Letter text: the shared txt in the research folder is tried first. When a string is not found there, the build uses a
re-extraction of the letter PDF (data/cases/<letter_id>/letter_text.txt): PyMuPDF text with page headers and
"Reference ID" lines removed, real hyphens at line breaks kept, and RapidOCR for pages without a text layer.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gold_tools as gt  # noqa: E402
import gold_d3a_data as D  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RDOM = ROOT / "data" / "sources"  # public FDA inputs vendored into the repo
CURATED = RDOM / "opdp_letters_2023_2026_curated.jsonl"
LETTERS_DIR = RDOM / "letters"
CASES = ROOT / "data" / "cases"
PARTS = ROOT / "data" / "gold" / "parts"
CATS = ["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"]
FOUND = 0.85      # gold_tools find-in-exhibit threshold
CONFIRM = 0.80    # brief: 0.8 or more plus a look at the page counts as found


# ------------------------------------------------------------------ letter text

def curated_rows() -> dict[str, dict]:
    rows = {}
    for line in CURATED.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        rows[r["text_file"]] = r
    return rows


def primary_text(text_file: str) -> str:
    return (LETTERS_DIR / "txt" / text_file).read_text(encoding="utf-8", errors="ignore")


_PAGE_LINE = re.compile(r"^\s*Page \d+\s*$")
_REF_LINE = re.compile(r"^\s*Reference ID:\s*\d+\s*$")
_APP_LINE = re.compile(r"\b(?:NDA|BLA|ANDA)\s*\d{5,6}\b")


def alt_text(letter_id: str, text_file: str) -> str | None:
    """Re-extract the letter PDF: no page headers, real line-end hyphens kept, OCR for image-only pages."""
    pdf = LETTERS_DIR / (Path(text_file).stem + ".pdf")
    if not pdf.exists():
        return None
    import pymupdf

    ocr_cache = CASES / letter_id / "letter_ocr.json"
    ocr_cache.parent.mkdir(parents=True, exist_ok=True)
    ocr = json.loads(ocr_cache.read_text(encoding="utf-8")) if ocr_cache.exists() else {}
    pages = []
    doc = pymupdf.open(str(pdf))
    for i, page in enumerate(doc):
        t = page.get_text("text")
        if len(t.strip()) < 50:
            key = str(i)
            if key not in ocr:
                from rapidocr import RapidOCR

                res = RapidOCR()(page.get_pixmap(dpi=200).tobytes("png"))
                ocr[key] = "\n".join(res.txts or [])
                ocr_cache.write_text(json.dumps(ocr), encoding="utf-8")
            t = ocr[key]
        lines = [ln for ln in t.split("\n") if ln.strip() and not _REF_LINE.match(ln)]
        if i > 0:
            # running header on later pages: addressee, company, "NDA/BLA nnnnnn / MA n" and "Page N", in any order
            head = [j for j, ln in enumerate(lines[:6]) if _PAGE_LINE.match(ln) or _APP_LINE.search(ln)]
            if head:
                lines = lines[max(head) + 1:]
        pages.append("\n".join(lines))
    text = "\n".join(pages)
    text = re.sub(r"(\w)-[ \t]*\n[ \t]*(\w)", r"\1-\2", text)  # keep real hyphens at line breaks (Word letters do not soft-hyphenate)
    text = text.replace("\xad\n", "-").replace("\xad", "-")
    return text


class LetterText:
    def __init__(self, letter_id: str, text_file: str):
        self.letter_id, self.text_file = letter_id, text_file
        self.primary = primary_text(text_file)
        self._alt: str | None = None
        self.alt_used: list[str] = []

    @property
    def alt(self) -> str | None:
        if self._alt is None:
            self._alt = alt_text(self.letter_id, self.text_file) or ""
        return self._alt or None

    def found(self, s: str) -> bool:
        if gt.contains(self.primary, s):
            return True
        if self.alt and gt.contains(self.alt, s):
            self.alt_used.append(s)
            return True
        return False

    def exact(self, s: str) -> str:
        """Return the letter's own characters for s (quotes, dashes, case), whitespace collapsed; s if not located."""
        for which in ("primary", "alt"):
            hay = self.primary if which == "primary" else self.alt  # alt is built only when needed
            if not hay:
                continue
            m = _loose_regex(s, re.S).search(hay) or _loose_regex(s, re.S | re.I).search(hay)
            if m:
                return re.sub(r"\s+", " ", m.group(0)).strip()
        return s

    def save_alt_if_used(self) -> str | None:
        """Keep the re-extracted text next to the case only when a record was verified against it."""
        if not self.alt_used or not self._alt:
            return None
        out = CASES / self.letter_id / "letter_text.txt"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(self._alt, encoding="utf-8")
        return str(out.relative_to(ROOT)).replace("\\", "/")


def _loose_regex(s: str, flags: int) -> re.Pattern:
    parts = []
    for ch in unicodedata.normalize("NFC", s):
        if ch in "'‘’′":
            parts.append("['‘’′]")
        elif ch in '"“”″':
            parts.append('["“”″]')
        elif ch in "-‐‑‒–—":
            parts.append("[-‐‑‒–—\xad]")
        elif ch == "…":
            parts.append(r"(?:…|\.\.\.)")
        elif ch.isspace():
            parts.append(r"\s+")
        else:
            parts.append(re.escape(ch))
    pat = re.sub(r"(\\s\+)+", r"\\s+", "".join(parts))
    return re.compile(pat, flags)


# ------------------------------------------------------------------ exhibits

def exhibit_info(letter_id: str) -> tuple[list[str], bool | None]:
    import pymupdf

    files = sorted((CASES / letter_id).glob("exhibit-*.pdf"))
    if not files:
        return [], None
    layer = True
    for f in files:
        doc = pymupdf.open(str(f))
        chars = [len(p.get_text("text").strip()) for p in doc]
        layer = layer and (sum(chars) > 200 * max(1, doc.page_count) * 0.25)  # gold_tools exhibits rule
    return [str(f.relative_to(ROOT)).replace("\\", "/") for f in files], layer


def _ocr_segments(page_text: str) -> list[str]:
    """The page, each reading order in it, and each column run (gold_d3a_ocr_layout writes three blocks)."""
    parts = page_text.split("\n\n")
    segs = [page_text] + parts
    if len(parts) >= 3:
        segs += [ln for ln in parts[2].split("\n") if ln.strip()]
    return segs


def find_in_exhibit(pdf: Path, text: str) -> dict:
    """gold_tools cmd_find in auto mode, returned instead of printed.

    On layout OCR caches the same gold_tools scoring (contains, then best_ratio) is also applied to each reading order
    and column run separately, because best_ratio aligns once against a whole page and can lock onto the wrong copy."""
    r, pg = gt._best_in_pages(gt._text_layer_pages(str(pdf)), text)
    best = {"ratio": round(r, 3), "page": pg, "mode": "text_layer"}
    if r >= FOUND:
        return best
    pages = gt._ocr_pages(str(pdf))
    r2, pg2 = gt._best_in_pages(pages, text)
    for i, pt in enumerate(pages):
        if r2 >= 1.0:
            break
        for seg in _ocr_segments(pt)[1:]:
            s = 1.0 if gt.contains(seg, text) else gt.best_ratio(seg, text)
            if s > r2:
                r2, pg2 = s, i
    if r2 >= r:
        best = {"ratio": round(r2, 3), "page": pg2, "mode": "ocr"}
    return best


# ------------------------------------------------------------------ label checks

_SECTION_CACHE: dict[str, dict[str, str]] = {}


def label_sections(path: str) -> dict[str, str]:
    if path not in _SECTION_CACHE:
        _SECTION_CACHE[path] = {s["id"]: s["title"] for s in gt.iter_sections(str(ROOT / path))}
    return _SECTION_CACHE[path]


def _title_key(t: str) -> str:
    return re.sub(r"\s+", " ", gt.norm(t)).strip()


# ------------------------------------------------------------------ build

def build(report_path: Path | None) -> None:
    rows = curated_rows()
    letters_out, records_out, report = [], [], []
    problems: list[str] = []
    for L in D.LETTERS:
        lid = L["letter_id"]
        row = rows[L["text_file"]]
        lt = LetterText(lid, L["text_file"])
        label = D.LABELS[L["label_key"]]
        secs = label_sections(label["path"])
        titles = {_title_key(t) for t in secs.values() if t}
        exhibit_files, text_layer = exhibit_info(lid)
        exhibit_pdf = ROOT / exhibit_files[0] if exhibit_files else None
        if bool(L["exhibit_urls"]) != bool(exhibit_files):
            problems.append(f"{lid}: exhibit_urls and downloaded files disagree")

        recs = []
        for n, R in enumerate(L["records"], start=1):
            claim = lt.exact(R["claim"]) if R["claim"] else None
            if claim:
                claim = claim.rstrip(",;").rstrip()
            quote = lt.exact(R["quote"])
            v_claim = lt.found(claim) if claim else None
            v_quote = lt.found(quote)
            ex = None
            v_ex = None
            if claim and exhibit_pdf is not None:
                ex = find_in_exhibit(exhibit_pdf, claim)
                confirmed = any(lid == a and claim.startswith(b) for a, b in D.EXHIBIT_CONFIRMED)
                v_ex = ex["ratio"] >= FOUND or (ex["ratio"] >= CONFIRM and confirmed)
            for sid in R["ids"]:
                if sid not in secs:
                    problems.append(f"{lid}#r{n}: section id {sid} not in {label['path']}")
            for t in R["omitted"]:
                if _title_key(t) not in titles:
                    problems.append(f"{lid}#r{n}: omitted risk title not in label: {t}")
            if R["kind"] != "claim" and claim:
                problems.append(f"{lid}#r{n}: claim text on a {R['kind']} record")
            if v_claim is False or not v_quote:
                problems.append(f"{lid}#r{n}: letter check failed claim={v_claim} quote={v_quote}")
            rec = {
                "record_id": f"{lid}#r{n}",
                "letter_id": lid,
                "record_kind": R["kind"],
                "claim_text": claim,
                "location": R["location"],
                "categories": [c for c in CATS if c in R["cats"]],
                "fda_reasoning": R["reasoning"],
                "fda_quote": quote,
                "label_sections_cited": R["cited"],
                "label_section_ids": R["ids"],
                "omitted_risks": R["omitted"],
                "checkable_from_label": R["checkable"],
                "needs_other_reference": R["other_ref"],
                "verified": {"claim_in_letter": v_claim, "quote_in_letter": v_quote, "claim_in_exhibit": v_ex},
            }
            recs.append(rec)
            report.append({"record_id": rec["record_id"], "kind": R["kind"], "claim": claim, "exhibit": ex,
                           "claim_in_exhibit": v_ex, "checkable": R["checkable"]})

        cats = sorted({c for r in recs for c in r["categories"]}, key=CATS.index)
        gradable = any(r["record_kind"] == "omission" or (r["record_kind"] == "claim" and r["checkable_from_label"])
                       for r in recs)
        in_scope = bool(exhibit_files) and gradable
        brand = L["brand"]
        letter = {
            "letter_id": lid,
            "date": datetime.strptime(row["issued_date"], "%m/%d/%Y").date().isoformat(),
            "letter_type": row["letter_type"],
            "company": row["company"],
            "brand": brand,
            "generic": L["generic"],
            "letter_url": row["letter_url"],
            "material_type": L["material_type"],
            "material_description": L["material_description"],
            "exhibit_urls": L["exhibit_urls"],
            "exhibit_files": exhibit_files,
            "exhibit_text_layer": text_layer,
            "label": dict(label),
            "in_scope": in_scope,
            "scope_note": L["scope_note"],
            "categories": cats,
        }
        saved = lt.save_alt_if_used()
        if saved:
            report.append({"letter_id": lid, "verified_against": saved, "strings": lt.alt_used})
            if "letter_text.txt" not in L["scope_note"]:
                problems.append(f"{lid}: verified against letter_text.txt but the scope_note does not say so")
        elif "letter_text.txt" in L["scope_note"]:
            problems.append(f"{lid}: scope_note mentions letter_text.txt but nothing was verified against it")
        case = {"letter": letter, "records": recs, "piece": None, "label_path": label["path"]}
        (CASES / lid).mkdir(parents=True, exist_ok=True)
        (CASES / lid / "case.json").write_text(json.dumps(case, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        letters_out.append(letter)
        records_out.extend(recs)

    PARTS.mkdir(parents=True, exist_ok=True)
    with open(PARTS / f"{D.PART}.letters.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for x in letters_out:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    with open(PARTS / f"{D.PART}.records.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for x in records_out:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    if report_path:
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    kinds = {}
    for r in records_out:
        kinds[r["record_kind"]] = kinds.get(r["record_kind"], 0) + 1
    print(json.dumps({"letters": len(letters_out), "in_scope": sum(x["in_scope"] for x in letters_out),
                      "records": len(records_out), "by_kind": kinds, "problems": problems}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", type=Path)
    a = ap.parse_args()
    build(a.report)
