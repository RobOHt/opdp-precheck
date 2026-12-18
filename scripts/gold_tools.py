"""Shared helpers for building the gold set (data/gold, data/cases, data/raw/labels).

Every data contributor uses these so exhibits, pinned labels and quote checks are done the same way.

  python scripts/gold_tools.py exhibits <letter_id> <url> [<url> ...]
      Download the FDA-attached promotional exhibits into data/cases/<letter_id>/exhibit-<n>.<ext>
      and print, per file, the page count and text layer characters per page (JSON).

  python scripts/gold_tools.py label <brand> <as_of YYYY-MM-DD> [--setid SETID] [--company TEXT]
      Find the DailyMed SPL for the brand, pick the version in force on as_of (the latest version
      published on or before that date), download it, extract the SPL XML to
      data/raw/labels/<setid>/v<version>.xml, and print JSON with setid, version, published_date,
      effective_date, title, path, plus the candidate setids it considered.

  python scripts/gold_tools.py sections <xml_path> [--grep TEXT]
      List the label's sections as JSON lines: id, LOINC code, title, level, parent id.

  python scripts/gold_tools.py verify <text_file> [--claim TEXT] [--quote TEXT]
      Check that each given string appears verbatim in the text file after normalization
      (case, whitespace, curly quotes, dashes, soft hyphens and line break hyphenation). Prints JSON.

  python scripts/gold_tools.py find-in-exhibit <file> <text> [--mode auto|text|ocr]
      Look for the text in an exhibit and print the best match ratio and page (JSON). auto (default)
      tries the PDF text layer first and falls back to RapidOCR, whose output is cached next to the
      file as <name>.ocr.json. FDA exhibit text layers are often partial OCR with missing words, so a
      miss in the text layer alone does not mean the claim is absent. A ratio of 0.85 or more counts as found.
"""
from __future__ import annotations

import argparse
import difflib
import io
import json
import re
import sys
import time
import unicodedata
import zipfile
from datetime import date, datetime
from pathlib import Path

import httpx
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "data" / "cases"
RAW_LABELS = ROOT / "data" / "raw" / "labels"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"}
DM = "https://dailymed.nlm.nih.gov/dailymed"
NS = {"v3": "urn:hl7-org:v3"}


# ---------------------------------------------------------------- normalization

_QUOTES = {"‘": "'", "’": "'", "‚": "'", "‛": "'", "′": "'",
           "“": '"', "”": '"', "„": '"', "″": '"', "«": '"', "»": '"'}
_DASHES = {"‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "―": "-", "−": "-"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "")
    s = s.replace("­", "")  # soft hyphen
    for k, v in {**_QUOTES, **_DASHES}.items():
        s = s.replace(k, v)
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)  # line break hyphenation
    s = s.replace("®", "").replace("™", "").replace("©", "")  # (R) TM (C)
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()


def contains(hay: str, needle: str) -> bool:
    n = norm(needle)
    if not n:
        return False
    h = norm(hay)
    if n in h:
        return True
    # tolerate footnote markers and stray punctuation differences
    strip = lambda x: re.sub(r"[^a-z0-9%]+", " ", x).strip()
    return strip(n) in strip(h)


def best_ratio(hay: str, needle: str) -> float:
    """Best SequenceMatcher ratio of needle against same-length windows of hay (normalized)."""
    h, n = norm(hay), norm(needle)
    if not n or not h:
        return 0.0
    if n in h:
        return 1.0
    sm = difflib.SequenceMatcher(None, h, n, autojunk=False)
    best = 0.0
    for blk in sm.get_matching_blocks():
        if blk.size < 4:
            continue
        start = max(0, blk.a - blk.b - 10)
        window = h[start:start + len(n) + 20]
        r = difflib.SequenceMatcher(None, window, n, autojunk=False).ratio()
        best = max(best, r)
    return best


# ---------------------------------------------------------------- http

def get(url: str, **kw) -> httpx.Response:
    last = None
    for attempt in range(5):
        try:
            r = httpx.get(url, headers=UA, follow_redirects=True, timeout=90, **kw)
            if r.status_code in (429, 500, 502, 503, 504):
                raise httpx.HTTPStatusError(f"status {r.status_code}", request=r.request, response=r)
            return r
        except (httpx.HTTPError,) as e:  # noqa: PERF203
            last = e
            time.sleep(2 * (attempt + 1))
    raise SystemExit(f"GET failed after retries: {url}: {last}")


# ---------------------------------------------------------------- exhibits

def cmd_exhibits(letter_id: str, urls: list[str]) -> None:
    import pymupdf  # noqa: WPS433

    out_dir = CASES / letter_id
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for i, url in enumerate(urls, start=1):
        r = get(url)
        ctype = r.headers.get("content-type", "")
        ext = "pdf" if ("pdf" in ctype or r.content[:4] == b"%PDF") else ("mp4" if "mp4" in ctype else "bin")
        path = out_dir / f"exhibit-{i}.{ext}"
        path.write_bytes(r.content)
        info = {"url": url, "file": str(path.relative_to(ROOT)).replace("\\", "/"), "bytes": len(r.content), "content_type": ctype}
        if ext == "pdf":
            doc = pymupdf.open(stream=r.content, filetype="pdf")
            chars = [len(p.get_text("text").strip()) for p in doc]
            info.update(pages=doc.page_count, text_chars_per_page=chars, text_layer=sum(chars) > 200 * max(1, doc.page_count) * 0.25)
        results.append(info)
    print(json.dumps(results, indent=1))


# ---------------------------------------------------------------- labels

def _parse_date(s: str) -> date | None:
    for fmt in ("%b %d, %Y", "%B %d, %Y", "%Y-%m-%d", "%m/%d/%Y", "%Y%m%d"):
        try:
            return datetime.strptime(s.strip(), fmt).date()
        except ValueError:
            continue
    return None


def cmd_label(brand: str, as_of: str, setid: str | None, company: str | None) -> None:
    as_of_d = date.fromisoformat(as_of)
    candidates = []
    if not setid:
        page, seen = 1, 0
        while True:
            j = get(f"{DM}/services/v2/spls.json", params={"drug_name": brand, "pagesize": 100, "page": page}).json()
            for row in j.get("data", []):
                candidates.append({"setid": row["setid"], "title": row.get("title", ""), "published_date": row.get("published_date"), "spl_version": row.get("spl_version")})
            seen += len(j.get("data", []))
            meta = j.get("metadata", {})
            if seen >= int(meta.get("total_elements", 0) or 0) or not j.get("data"):
                break
            page += 1
        if not candidates:
            raise SystemExit(json.dumps({"error": "no DailyMed SPL found", "brand": brand}))
        b = brand.lower()
        def score(c):
            t = c["title"].lower()
            s = 0
            if t.startswith(b) or f" {b} " in f" {t} ":
                s += 3
            if company and company.lower().split(",")[0].split(" ")[0] in t:
                s += 2
            if "kit" in t:
                s -= 1
            return s
        candidates.sort(key=score, reverse=True)
        setid = candidates[0]["setid"]
    hist_json = get(f"{DM}/services/v2/spls/{setid}/history.json", params={"pagesize": 100}).json()
    hist = hist_json.get("data", {})
    hist = hist.get("history", []) if isinstance(hist, dict) else hist
    versions = []
    for h in hist:
        d = _parse_date(h.get("published_date", ""))
        versions.append({"version": int(h["spl_version"]), "published_date": d.isoformat() if d else None})
    in_force = [v for v in versions if v["published_date"] and date.fromisoformat(v["published_date"]) <= as_of_d]
    if not in_force:
        raise SystemExit(json.dumps({"error": "no version published on or before as_of", "setid": setid, "versions": versions[:10]}))
    pick = max(in_force, key=lambda v: v["version"])
    dest = RAW_LABELS / setid / f"v{pick['version']}.xml"
    if not dest.exists():
        r = get(f"{DM}/getFile.cfm", params={"type": "zip", "setid": setid, "version": pick["version"]})
        if r.content[:2] != b"PK":
            raise SystemExit(json.dumps({"error": "zip download failed", "setid": setid, "version": pick["version"], "head": r.text[:200]}))
        z = zipfile.ZipFile(io.BytesIO(r.content))
        xml_names = [n for n in z.namelist() if n.lower().endswith(".xml")]
        if not xml_names:
            raise SystemExit(json.dumps({"error": "no xml in zip", "names": z.namelist()}))
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(z.read(xml_names[0]))
    root = etree.parse(str(dest)).getroot()
    eff = root.find("v3:effectiveTime", NS)
    title_el = root.find("v3:title", NS)
    title = " ".join("".join(title_el.itertext()).split()) if title_el is not None else ""
    print(json.dumps({
        "setid": setid, "version": pick["version"], "published_date": pick["published_date"],
        "effective_date": eff.get("value")[:8] if eff is not None else None, "title": title[:300],
        "path": str(dest.relative_to(ROOT)).replace("\\", "/"),
        "source_url": f"{DM}/getFile.cfm?type=zip&setid={setid}&version={pick['version']}",
        "versions_available": len(versions), "candidates": candidates[:8],
    }, indent=1))


def iter_sections(xml_path: str):
    root = etree.parse(xml_path).getroot()
    counter = 0

    def walk(el, parent_id, level):
        nonlocal counter
        for sec in el.iterfind("v3:component/v3:section", NS):
            counter += 1
            sid = sec.get("ID") or f"sec-{counter}"
            code_el = sec.find("v3:code", NS)
            title_el = sec.find("v3:title", NS)
            title = " ".join("".join(title_el.itertext()).split()) if title_el is not None else ""
            yield {"id": sid, "code": code_el.get("code") if code_el is not None else None,
                   "code_name": code_el.get("displayName") if code_el is not None else None,
                   "title": title, "level": level, "parent_id": parent_id}
            yield from walk(sec, sid, level + 1)

    body = root.find(".//v3:structuredBody", NS)
    yield from walk(body, None, 1)


def cmd_sections(xml_path: str, grep: str | None) -> None:
    for s in iter_sections(xml_path):
        if grep and grep.lower() not in (s["title"] + " " + (s["code_name"] or "")).lower():
            continue
        print(json.dumps(s))


# ---------------------------------------------------------------- verify

def cmd_verify(text_file: str, claims: list[str], quotes: list[str]) -> None:
    text = Path(text_file).read_text(encoding="utf-8", errors="ignore")
    out = {"claims": [{"text": c[:120], "found": contains(text, c), "ratio": round(best_ratio(text, c), 3)} for c in claims],
           "quotes": [{"text": q[:120], "found": contains(text, q), "ratio": round(best_ratio(text, q), 3)} for q in quotes]}
    print(json.dumps(out, indent=1))


MAX_OCR_PX = 4000  # long side cap; oversized pages (exhibit panels over 100 inches) crash at a fixed DPI


def _ocr_dpi(page) -> int:
    long_side_in = max(page.rect.width, page.rect.height) / 72.0
    return max(24, min(170, int(MAX_OCR_PX / max(long_side_in, 1e-6))))


def _ocr_pages(path: str) -> list[str]:
    """RapidOCR every page at up to 170 DPI (capped so the long side stays under MAX_OCR_PX),
    cached next to the file as <name>.ocr.json."""
    import pymupdf

    cache = Path(path).with_suffix(".ocr.json")
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))["pages"]
    from rapidocr import RapidOCR

    eng = RapidOCR()
    pages, dpis = [], []
    for p in pymupdf.open(path):
        dpi = _ocr_dpi(p)
        res = eng(p.get_pixmap(dpi=dpi).tobytes("png"))
        pages.append("\n".join(res.txts or []))
        dpis.append(dpi)
    cache.write_text(json.dumps({"dpi": dpis, "engine": "rapidocr", "pages": pages}), encoding="utf-8")
    return pages


def _text_layer_pages(path: str) -> list[str]:
    import pymupdf

    return [p.get_text("text") for p in pymupdf.open(path)]


def _best_in_pages(pages: list[str], text: str) -> tuple[float, int | None]:
    best = (0.0, None)
    for i, pt in enumerate(pages):
        r = 1.0 if contains(pt, text) else best_ratio(pt, text)
        if r > best[0]:
            best = (r, i)
    return best


def cmd_find(path: str, text: str, mode: str) -> None:
    """mode: auto (text layer, then OCR if not found), text, ocr."""
    out = {}
    if mode in ("auto", "text"):
        r, pg = _best_in_pages(_text_layer_pages(path), text)
        out = {"ratio": round(r, 3), "page": pg, "found": r >= 0.85, "mode": "text_layer"}
        if out["found"] or mode == "text":
            print(json.dumps(out)); return
    r, pg = _best_in_pages(_ocr_pages(path), text)
    ocr_out = {"ratio": round(r, 3), "page": pg, "found": r >= 0.85, "mode": "ocr"}
    if out and out["ratio"] > ocr_out["ratio"]:
        ocr_out["text_layer_ratio"] = out["ratio"]
    print(json.dumps(ocr_out))


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("exhibits"); p.add_argument("letter_id"); p.add_argument("urls", nargs="+")
    p = sub.add_parser("label"); p.add_argument("brand"); p.add_argument("as_of"); p.add_argument("--setid"); p.add_argument("--company")
    p = sub.add_parser("sections"); p.add_argument("xml_path"); p.add_argument("--grep")
    p = sub.add_parser("verify"); p.add_argument("text_file"); p.add_argument("--claim", action="append", default=[]); p.add_argument("--quote", action="append", default=[])
    p = sub.add_parser("find-in-exhibit"); p.add_argument("file"); p.add_argument("text"); p.add_argument("--mode", choices=["auto", "text", "ocr"], default="auto")
    a = ap.parse_args(argv)
    if a.cmd == "exhibits":
        cmd_exhibits(a.letter_id, a.urls)
    elif a.cmd == "label":
        cmd_label(a.brand, a.as_of, a.setid, a.company)
    elif a.cmd == "sections":
        cmd_sections(a.xml_path, a.grep)
    elif a.cmd == "verify":
        cmd_verify(a.text_file, a.claim, a.quote)
    elif a.cmd == "find-in-exhibit":
        cmd_find(a.file, a.text, a.mode)


if __name__ == "__main__":
    main()
