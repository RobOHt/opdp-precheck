"""RapidOCR on rendered pages, with a per page cache.

Promotional exhibits are often screenshots embedded at screen resolution (72 dpi), so pages are
rendered at `ZOOM` times their point size before recognition. RapidOCR shrinks any image whose long side
exceeds its limit, which turns small print into noise on a tall web page, so the render is processed in
overlapping horizontal strips; lines found twice in an overlap are reduced to the most complete reading.

Results are cached per file hash and page under `data/raw/ocr/<piece id>/p<page>.json`, keyed by the
engine version and rendering settings, so a page is recognized once.
"""
from __future__ import annotations

import json
import os
import re
import threading
from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

import numpy as np
import pymupdf

from ..models import BBox
from .layout import area, containment

ZOOM = 2.0          # render scale (pixels per PDF point); 144 dpi
MAX_RENDER_PX = 4000  # long side cap: a 117 x 92 inch exhibit panel renders near 34 dpi, where its
                      # large display type is still legible, instead of a gigapixel image
STRIP_PX = 1600     # strip height in pixels
OVERLAP_PX = 160    # strip overlap; taller than any text line at this zoom
MIN_SCORE = 0.5     # RapidOCR line confidence below this is dropped
# The default RapidOCR model reads Chinese and English; US promotional pieces are English, so CJK
# characters in a result are recognition noise (an icon read as a glyph).
_CJK = re.compile("[\u3000-\u9fff\uac00-\ud7af\uf900-\ufaff]")


class OCRUnavailable(RuntimeError):
    """RapidOCR is not installed (install the `ocr` extra)."""


@dataclass(frozen=True)
class OCRLine:
    text: str
    bbox: BBox       # PDF points, origin top left
    score: float


def engine_id() -> str:
    try:
        return f"rapidocr-{version('rapidocr')}"
    except PackageNotFoundError:
        return "rapidocr-unknown"


_engine: Any = None
_engine_lock = threading.Lock()
# Recognition is serialized: onnxruntime already uses every core, and the RapidOCR wrapper keeps
# per call state that is not documented as thread safe.
_run_lock = threading.Lock()


def _get_engine() -> Any:
    global _engine
    with _engine_lock:
        if _engine is None:
            try:
                from rapidocr import RapidOCR
            except ImportError as exc:  # pragma: no cover - depends on the environment
                raise OCRUnavailable("RapidOCR is not installed: pip install 'opdp-precheck[ocr]'") from exc
            # Strips stay under 4096 px on the long side, so RapidOCR never shrinks them; the angle
            # classifier is off because promotional pages are upright and it doubles the time.
            _engine = RapidOCR(params={"Global.max_side_len": 4096, "Global.use_cls": False,
                                       "Global.log_level": "error"})
        return _engine


def _strips(height: int) -> list[tuple[int, int]]:
    if height <= STRIP_PX + OVERLAP_PX:
        return [(0, height)]
    out, top = [], 0
    while True:
        bottom = min(height, top + STRIP_PX)
        out.append((top, bottom))
        if bottom >= height:
            return out
        top = bottom - OVERLAP_PX


def _dedupe(lines: list[OCRLine]) -> list[OCRLine]:
    """Drop lines read twice in a strip overlap, keeping the larger (uncut) box."""
    kept: list[OCRLine] = []
    for line in sorted(lines, key=lambda ln: -area(ln.bbox)):
        if all(containment(line.bbox, other.bbox) < 0.6 for other in kept):
            kept.append(line)
    return kept


def clean_lines(lines: list[OCRLine]) -> list[OCRLine]:
    """Post-process recognized lines: strip CJK noise and drop lines read twice in a strip overlap.

    Applied when lines are used rather than before caching, so changing it never forces a re-run of OCR.
    """
    cleaned = []
    for line in lines:
        text = " ".join(_CJK.sub("", line.text).split())
        if text:
            cleaned.append(OCRLine(text=text, bbox=line.bbox, score=line.score))
    return _dedupe(cleaned)


def render_zoom(page: pymupdf.Page) -> float:
    """Pixels per point for OCR: ZOOM, reduced so the rendered long side stays within MAX_RENDER_PX."""
    long_side = max(page.rect.width, page.rect.height, 1.0)
    return round(min(ZOOM, MAX_RENDER_PX / long_side), 4)


def ocr_settings(page: pymupdf.Page) -> dict:
    """Everything that changes the engine's output for this page; part of the cache key."""
    return {"engine": engine_id(), "zoom": render_zoom(page), "strip_px": STRIP_PX, "overlap_px": OVERLAP_PX,
            "min_score": MIN_SCORE}


def recognize_page(page: pymupdf.Page) -> list[OCRLine]:
    """Run OCR on one page and return the engine's lines (score filtered) in PDF points."""
    engine = _get_engine()
    zoom = render_zoom(page)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False, colorspace=pymupdf.csRGB)
    rgb = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
    bgr = np.ascontiguousarray(rgb[:, :, ::-1])
    x_off, y_off = page.rect.x0, page.rect.y0
    lines: list[OCRLine] = []
    for top, bottom in _strips(pix.h):
        with _run_lock:
            result = engine(bgr[top:bottom])
        if result.boxes is None or result.txts is None:
            continue
        for box, text, score in zip(result.boxes, result.txts, result.scores, strict=True):
            text = " ".join(str(text).split())
            if not text or float(score) < MIN_SCORE:
                continue
            xs = [float(p[0]) for p in box]
            ys = [float(p[1]) + top for p in box]
            bbox = (x_off + min(xs) / zoom, y_off + min(ys) / zoom,
                    x_off + max(xs) / zoom, y_off + max(ys) / zoom)
            lines.append(OCRLine(text=text, bbox=bbox, score=round(float(score), 4)))
    return lines


class OCRCache:
    """JSON cache of OCR lines per (file hash, page), valid only for the settings it was made with."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def _path(self, piece_id: str, page: int) -> Path:
        return self.root / piece_id / f"p{page}.json"

    def get(self, piece_id: str, page: int, settings: dict) -> list[OCRLine] | None:
        path = self._path(piece_id, page)
        if not path.exists():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        if payload.get("settings") != settings:
            return None
        return [OCRLine(text=ln["text"], bbox=tuple(ln["bbox"]), score=ln["score"]) for ln in payload["lines"]]

    def put(self, piece_id: str, page: int, settings: dict, lines: list[OCRLine]) -> None:
        path = self._path(piece_id, page)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"settings": settings,
                   "lines": [{"text": ln.text, "bbox": [round(v, 2) for v in ln.bbox], "score": ln.score}
                             for ln in lines]}
        # Unique per writer: two letters can carry the same exhibit file and OCR it in parallel.
        tmp = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)
