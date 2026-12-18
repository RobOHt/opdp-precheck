"""Warm the OCR cache (exhibit-<n>.ocr.json, same format as gold_tools) for part d3a exhibits.

Runs RapidOCR once per exhibit through gold_tools._ocr_pages so find-in-exhibit can reuse the cache.

  python scripts/gold_d3a_ocr.py [letter_id ...]
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gold_tools  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "data" / "cases"

D3A_LETTERS = [
    "2025-09-09_ANKTIVA_188898", "2025-09-09_APRETUDE_189906", "2025-09-09_ATTRUBY_188687",
    "2025-09-09_AUVELITY_188689", "2025-09-09_BIMZELX_188691", "2025-09-09_BIMZELX_188693",
    "2025-09-09_BIMZELX_188695", "2025-09-09_CALQUENCE_188697", "2025-09-09_CAMZYOS_188699",
    "2025-09-09_CONTRAVE_188701", "2025-09-09_COTEMPLA-XR-ODT_WL716604", "2025-09-09_FASENRA_188717",
    "2025-09-09_FRUZAQLA_188744", "2025-09-09_FYARRO_188963", "2025-09-09_ICLUSIG_188900",
    "2025-09-09_INGREZZA_188721", "2025-09-09_JEUVEAU_188902", "2025-09-09_JUBLIA_188749",
    "2025-09-09_KESIMPTA_188723", "2025-09-09_KISQALI_188751", "2025-09-09_DANZITEN_188703",
    "2025-09-09_FRUZAQLA_188752", "2025-09-09_ADZENYS-XR-ODT_WL716599",
]


def main(argv: list[str]) -> None:
    letters = argv or D3A_LETTERS
    for lid in letters:
        for pdf in sorted((CASES / lid).glob("exhibit-*.pdf")):
            t = time.time()
            cached = pdf.with_suffix(".ocr.json").exists()
            pages = gold_tools._ocr_pages(str(pdf))
            print(f"{lid} {pdf.name} pages={len(pages)} chars={sum(len(p) for p in pages)} "
                  f"{'cached' if cached else f'{time.time() - t:.0f}s'}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
