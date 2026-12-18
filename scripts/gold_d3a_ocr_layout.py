"""Layout-aware OCR cache for part d3a exhibits.

Storyboards print VIDEO and AUDIO side by side and webpages put stat blocks next to each other, so a plain OCR pass
reads across columns line by line and a voiceover claim never appears as one contiguous string. This script OCRs each
page with RapidOCR (in overlapping horizontal strips when the page is tall), keeps the text boxes, and writes, per page,
two reading orders into the cache that gold_tools find-in-exhibit reads (exhibit-<n>.ocr.json):

  1. column order: the page is cut into bands at full-width lines, and each band is read column by column,
  2. the engine's own row order.

Both are faithful transcriptions of the same page, so matching against either is fair. The boxes are kept under the
extra key "boxes" (gold_tools ignores it). A previous cache is kept as exhibit-<n>.ocr.prev.json.

  python scripts/gold_d3a_ocr_layout.py <exhibit.pdf> [--scale 1.25] [--min-dpi 170]
"""
from __future__ import annotations

import argparse
import json
import shutil
import time
from pathlib import Path

import pymupdf


def native_dpi(page: pymupdf.Page) -> float:
    best = None
    for img in page.get_images(full=True):
        for r in page.get_image_rects(img[0]):
            if r.width > 0:
                dpi = 72.0 * img[2] / r.width
                if best is None or r.width * r.height > best[1]:
                    best = (dpi, r.width * r.height)
    return best[0] if best else 72.0


def ocr_boxes(eng, page: pymupdf.Page, dpi: int, tile_px: int = 2000, overlap_px: int = 160, tile_above: int = 4000):
    """OCR boxes (x0, y0, x1, y1, text) in full-page pixels at dpi; tall pages are read in overlapping strips."""
    zoom = dpi / 72.0
    rect = page.rect
    H = rect.height * zoom
    starts = [0.0]
    if H > tile_above:
        while starts[-1] + tile_px < H:
            starts.append(starts[-1] + tile_px - overlap_px)
    boxes = []
    for k, s in enumerate(starts):
        e = min(H, s + tile_px) if len(starts) > 1 else H
        lo = 0.0 if k == 0 else s + overlap_px / 2
        hi = H if k == len(starts) - 1 else e - overlap_px / 2
        clip = pymupdf.Rect(rect.x0, rect.y0 + s / zoom, rect.x1, rect.y0 + e / zoom)
        res = eng(page.get_pixmap(dpi=dpi, clip=clip).tobytes("png"))
        if res.boxes is None:
            continue
        for b, t in zip(res.boxes, res.txts):
            xs = [float(p[0]) for p in b]
            ys = [float(p[1]) + s for p in b]
            cy = (min(ys) + max(ys)) / 2
            if lo <= cy < hi:
                boxes.append((min(xs), min(ys), max(xs), max(ys), t))
    return boxes, rect.width * zoom, H


def _order_band(band, W, bins: int = 200):
    if not band:
        return []
    cov = [0] * bins
    for b in band:
        for i in range(max(0, int(b[0] / W * bins)), min(bins, int(b[2] / W * bins) + 1)):
            cov[i] += 1
    runs, cur = [], None
    for i, c in enumerate(cov):
        if c and cur is None:
            cur = [i, i]
        elif c:
            cur[1] = i
        elif cur is not None:
            runs.append(cur)
            cur = None
    if cur is not None:
        runs.append(cur)
    merged = []
    for r in runs:  # gaps narrower than 1% of the width are word spacing, not gutters
        if merged and r[0] - merged[-1][1] <= 2:
            merged[-1][1] = r[1]
        else:
            merged.append(list(r))

    def col(b):
        cx = (b[0] + b[2]) / 2 / W * bins
        for j, (a, z) in enumerate(merged):
            if a - 1 <= cx <= z + 1:
                return j
        return min(range(len(merged)), key=lambda j: abs((merged[j][0] + merged[j][1]) / 2 - cx))

    return sorted(band, key=lambda b: (col(b), b[1], b[0]))


def column_order(boxes, W):
    out, band = [], []
    for b in sorted(boxes, key=lambda b: (b[1], b[0])):
        if (b[2] - b[0]) >= 0.45 * W:
            out.extend(_order_band(band, W))
            band = []
            out.append(b)
        else:
            band.append(b)
    out.extend(_order_band(band, W))
    return out


def column_runs(boxes, max_lines: int = 12, max_boxes: int = 25) -> list[str]:
    """For each box, the boxes stacked below it in the same column (x overlap), read top to bottom.

    Stat cards (heading over value) and storyboard audio columns read this way even when a centered heading or a
    neighbouring column breaks the band-level column split."""
    if not boxes:
        return []
    heights = sorted(b[3] - b[1] for b in boxes)
    reach = heights[len(heights) // 2] * max_lines
    runs = []
    for a in boxes:
        aw = a[2] - a[0]
        below = []
        for b in boxes:
            if b is a or b[1] < a[1] or b[1] > a[1] + reach:
                continue
            ov = min(a[2], b[2]) - max(a[0], b[0])
            if ov > 0.3 * min(aw, b[2] - b[0]):
                below.append(b)
        below.sort(key=lambda b: (b[1], b[0]))
        runs.append(" ".join([a[4]] + [b[4] for b in below[:max_boxes]]))
    return runs


def page_text(boxes, W) -> str:
    """Three faithful reading orders of the same page: column order, row order, column runs."""
    col_text = "\n".join(b[4] for b in column_order(boxes, W))
    row_text = "\n".join(b[4] for b in sorted(boxes, key=lambda b: (round(b[1] / 12), b[0])))
    return col_text + "\n\n" + row_text + "\n\n" + "\n".join(column_runs(boxes))


def relinearize(pdf: Path) -> None:
    """Rebuild the cached page text from the stored boxes (no OCR)."""
    cache = pdf.with_suffix(".ocr.json")
    j = json.loads(cache.read_text(encoding="utf-8"))
    doc = pymupdf.open(str(pdf))
    pages = []
    for page, dpi, boxes in zip(doc, j["dpi"], j["boxes"]):
        W = page.rect.width * dpi / 72.0
        pages.append(page_text([tuple(b) for b in boxes], W))
    j["pages"] = pages
    cache.write_text(json.dumps(j), encoding="utf-8")
    print(json.dumps({"file": str(pdf), "relinearized_pages": len(pages)}), flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--scale", type=float, default=1.25, help="multiple of the embedded image's native DPI")
    ap.add_argument("--min-dpi", type=int, default=170)
    ap.add_argument("--relinearize", action="store_true", help="rebuild the text from the cached boxes, no OCR")
    ap.add_argument("--tile-above", type=int, default=4000, help="read the page in strips when taller than this (px)")
    ap.add_argument("--tile-px", type=int, default=2000)
    a = ap.parse_args()

    pdf = Path(a.pdf)
    if a.relinearize:
        relinearize(pdf)
        return

    from rapidocr import RapidOCR

    cache = pdf.with_suffix(".ocr.json")
    if cache.exists():
        shutil.copyfile(cache, pdf.with_suffix(".ocr.prev.json"))
    eng = RapidOCR()
    pages, dpis, all_boxes = [], [], []
    t = time.time()
    for page in pymupdf.open(str(pdf)):
        dpi = int(round(min(max(native_dpi(page) * a.scale, a.min_dpi), 400)))
        boxes, W, _ = ocr_boxes(eng, page, dpi, tile_px=a.tile_px, tile_above=a.tile_above)
        pages.append(page_text(boxes, W))
        dpis.append(dpi)
        all_boxes.append([[round(b[0]), round(b[1]), round(b[2]), round(b[3]), b[4]] for b in boxes])
    cache.write_text(json.dumps({"dpi": dpis, "engine": "rapidocr-layout", "pages": pages, "boxes": all_boxes}),
                     encoding="utf-8")
    print(json.dumps({"file": str(pdf), "pages": len(pages), "boxes": [len(b) for b in all_boxes], "dpi": dpis,
                      "seconds": round(time.time() - t)}), flush=True)


if __name__ == "__main__":
    main()
