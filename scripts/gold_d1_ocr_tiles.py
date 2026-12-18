"""OCR an oversized exhibit PDF in tiles and write the find-in-exhibit cache (part d1).

scripts/gold_tools.py renders every page at 170 DPI before OCR, which fails for poster sized
exhibits (the HEMADY exhibit panel is 117 x 92 inches, about 314 million pixels at 170 DPI).
This helper renders each page at a lower DPI, cuts it into overlapping tiles, runs RapidOCR on
each tile and writes <name>.ocr.json next to the PDF in the same shape gold_tools reads
({"dpi", "engine", "pages": [page text, ...]}), so `gold_tools.py find-in-exhibit` uses it.

  python scripts/gold_d1_ocr_tiles.py <exhibit.pdf> [--dpi 60] [--tile 2400] [--overlap 200]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--dpi", type=int, default=60)
    ap.add_argument("--tile", type=int, default=2400, help="tile edge in pixels")
    ap.add_argument("--overlap", type=int, default=200, help="tile overlap in pixels")
    a = ap.parse_args()

    import pymupdf
    from rapidocr import RapidOCR

    eng = RapidOCR()
    pages = []
    for page in pymupdf.open(a.pdf):
        pix = page.get_pixmap(dpi=a.dpi)
        w, h = pix.width, pix.height
        step = a.tile - a.overlap
        lines: list[str] = []
        for y0 in range(0, max(1, h - a.overlap), step):
            for x0 in range(0, max(1, w - a.overlap), step):
                clip_px = (x0, y0, min(w, x0 + a.tile), min(h, y0 + a.tile))
                scale = 72.0 / a.dpi
                clip = pymupdf.Rect(clip_px[0] * scale, clip_px[1] * scale, clip_px[2] * scale, clip_px[3] * scale)
                tile = page.get_pixmap(dpi=a.dpi, clip=clip)
                res = eng(tile.tobytes("png"))
                lines.extend(res.txts or [])
        pages.append("\n".join(lines))
        print(f"page {page.number}: {w}x{h}px, {len(lines)} lines")
    out = Path(a.pdf).with_suffix(".ocr.json")
    out.write_text(json.dumps({"dpi": a.dpi, "engine": "rapidocr", "tiled": True, "tile_px": a.tile,
                               "overlap_px": a.overlap, "pages": pages}), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
