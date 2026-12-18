"""Warm the OCR cache for part d3b exhibits that carry claim records (part d3b).

Runs the shared tool's own OCR routine (scripts/gold_tools.py _ocr_pages: RapidOCR at 170 DPI, cached
next to the file as <name>.ocr.json), so find-in-exhibit later reads exactly the same text.

  python scripts/gold_d3b_ocr.py <exhibit.pdf> [<exhibit.pdf> ...]
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gold_tools as g  # noqa: E402


def main(paths: list[str]) -> None:
    for p in paths:
        cache = Path(p).with_suffix(".ocr.json")
        if cache.exists():
            print(f"cached  {p}", flush=True)
            continue
        t0 = time.time()
        pages = g._ocr_pages(p)
        print(f"ocr     {p}  pages={len(pages)}  chars={[len(x) for x in pages]}  {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
