"""Add a tiled OCR pass to an oversized exhibit's find-in-exhibit cache (part d3b).

The shared tool OCRs a whole page at 170 DPI in one image. On poster sized pages (the TAZVERIK webpage
exhibit is 33 x 47 inches, about 5600 x 8000 pixels at 170 DPI) RapidOCR then misses much of the small
text. This helper renders the page at the same DPI in overlapping tiles, OCRs each tile, and appends the
tile text to the page text already in <name>.ocr.json (so the cache holds both passes; nothing is removed).
The cache keeps the shape gold_tools reads ({"dpi", "engine", "pages": [...]}).

  python scripts/gold_d3b_ocr_tiles.py <exhibit.pdf> [--dpi 170] [--tile 1800] [--overlap 250]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gold_tools as g  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--dpi", type=int, default=170)
    ap.add_argument("--tile", type=int, default=1800, help="tile edge in pixels")
    ap.add_argument("--overlap", type=int, default=250, help="tile overlap in pixels")
    a = ap.parse_args()

    import pymupdf
    from rapidocr import RapidOCR

    base = g._ocr_pages(a.pdf)  # whole page pass (cached by the shared tool)
    cache = Path(a.pdf).with_suffix(".ocr.json")
    data = json.loads(cache.read_text(encoding="utf-8"))
    if data.get("tiled_pass"):
        print("tiled pass already in cache"); return
    eng = RapidOCR()
    pages = []
    for page, whole in zip(pymupdf.open(a.pdf), base):
        scale = 72.0 / a.dpi
        w, h = page.rect.width / scale, page.rect.height / scale
        step = a.tile - a.overlap
        lines: list[str] = []
        y0 = 0
        while y0 < h:
            x0 = 0
            while x0 < w:
                clip = pymupdf.Rect(x0 * scale, y0 * scale, min(w, x0 + a.tile) * scale, min(h, y0 + a.tile) * scale)
                res = eng(page.get_pixmap(dpi=a.dpi, clip=clip).tobytes("png"))
                lines.extend(res.txts or [])
                x0 += step
            y0 += step
        pages.append(whole + "\n" + "\n".join(lines))
        print(f"page {page.number}: {round(w)}x{round(h)}px, {len(lines)} tile lines")
    data.update(pages=pages, tiled_pass={"dpi": a.dpi, "tile_px": a.tile, "overlap_px": a.overlap,
                                         "note": "page text = whole page OCR + tiled OCR"})
    cache.write_text(json.dumps(data), encoding="utf-8")
    print(f"wrote {cache}")


if __name__ == "__main__":
    main()
