"""Tiled OCR for oversized exhibit pages, writing the find-in-exhibit cache (part d2).

RapidOCR shrinks any input whose longest side exceeds 2000 px (config.yaml, Global.max_side_len), so
scripts/gold_tools.py, which renders whole pages at 170 DPI, loses the text of tall webpage captures and
large storyboards (VYEPTI pages are 1794 x 9010 pt). This helper renders each page at a DPI where one PDF
point is about one source pixel (72 DPI by default) and OCRs it in overlapping tiles no larger than 1950 px,
using full-width strips when the page is narrow enough so text lines stay whole. It writes <name>.ocr.json
next to the PDF in the shape gold_tools reads ({"dpi", "engine", "pages": [...]}).

  python scripts/gold_d2_ocr_tiles.py <exhibit.pdf> [--dpi 72] [--tile 1950] [--overlap 250]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def tiles(w: int, h: int, tile: int, overlap: int):
    step = tile - overlap
    xs = [0] if w <= tile else list(range(0, w - overlap, step))
    ys = [0] if h <= tile else list(range(0, h - overlap, step))
    for y0 in ys:
        for x0 in xs:
            yield x0, y0, min(w, x0 + tile), min(h, y0 + tile)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--dpi", type=int, default=72)
    ap.add_argument("--tile", type=int, default=1950)
    ap.add_argument("--overlap", type=int, default=250)
    a = ap.parse_args()

    import pymupdf
    from rapidocr import RapidOCR

    eng = RapidOCR()
    pages = []
    scale = 72.0 / a.dpi
    for page in pymupdf.open(a.pdf):
        full = page.get_pixmap(dpi=a.dpi)
        w, h = full.width, full.height
        lines: list[str] = []
        n = 0
        for x0, y0, x1, y1 in tiles(w, h, a.tile, a.overlap):
            ox, oy = page.rect.x0, page.rect.y0
            clip = pymupdf.Rect(ox + x0 * scale, oy + y0 * scale, ox + x1 * scale, oy + y1 * scale)
            pix = page.get_pixmap(dpi=a.dpi, clip=clip)
            res = eng(pix.tobytes("png"))
            lines.extend(res.txts or [])
            n += 1
        pages.append("\n".join(lines))
        print(f"page {page.number}: {w}x{h}px, {n} tiles, {len(lines)} lines")
    out = Path(a.pdf).with_suffix(".ocr.json")
    out.write_text(json.dumps({"dpi": a.dpi, "engine": "rapidocr", "tiled": True, "tile_px": a.tile,
                               "overlap_px": a.overlap, "pages": pages}), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
