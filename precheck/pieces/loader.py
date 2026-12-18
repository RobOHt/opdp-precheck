"""PDF or image -> Piece (docs/DESIGN.md section 3.2).

Per page:

1. Read the PDF text layer as lines with boxes (PyMuPDF "dict" output).
2. Decide whether OCR is needed (`ocr="auto"`): the text layer is short, mostly invisible (the hidden
   layer an OCR program adds over a scan, which is how FDA exhibits usually arrive), not English (a
   scrambled font encoding), or the page is mostly images (a headline set in artwork has no text layer).
3. Choose the better reading by `text_quality` (plausible words, zero for text that is not English;
   missing words cost more than typos), preferring a visible text layer unless OCR reads clearly more.
   Lines of the other reading that fall where the chosen one has nothing are added, which marks the
   page "mixed".
4. Put the lines in reading order (XY-cut) and join them into `Piece.text`.

Page images (JPEG, about `IMAGE_WIDTH_PX` wide) are rendered on request for the web viewer.
"""
from __future__ import annotations

import hashlib
import logging
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import pymupdf

from ..models import BBox, PageInfo, Piece, TextBlock
from ..paths import REPO_ROOT, data_dir
from ..text import normalize_ws
from .layout import MIN_ENGLISH, area, containment, english_similarity, reading_order, text_quality
from .ocr import OCRCache, OCRLine, clean_lines, ocr_settings, recognize_page

log = logging.getLogger(__name__)

OcrMode = Literal["auto", "always", "never"]
IMAGE_WIDTH_PX = 1100
MIN_TEXT_CHARS = 40          # fewer text layer characters than this means "no text layer"
HIDDEN_SHARE = 0.5           # more hidden text than this means an OCR layer over an image
IMAGE_COVER = 0.3            # images covering more of the page than this may hold text
OCR_ADVANTAGE = 1.1          # OCR must read 10% more plausible words to replace a visible text layer
_MAGIC = ((b"%PDF", "application/pdf", "pdf"), (b"\x89PNG", "image/png", "png"),
          (b"\xff\xd8\xff", "image/jpeg", "jpeg"))


class PieceError(ValueError):
    """The input is not a readable PDF, PNG or JPEG."""


@dataclass(frozen=True)
class _Line:
    text: str
    bbox: BBox
    source: Literal["text_layer", "ocr"]
    confidence: float | None


def sniff_media_type(data: bytes) -> tuple[str, str]:
    """(media type, PyMuPDF file type) from the leading bytes."""
    for magic, media_type, filetype in _MAGIC:
        if data.startswith(magic):
            return media_type, filetype
    raise PieceError("unsupported file type: expected a PDF, PNG or JPEG")


def piece_id_for(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def _text_layer(page: pymupdf.Page) -> tuple[list[_Line], float]:
    """Text layer lines and the share of characters that are invisible."""
    lines: list[_Line] = []
    for block in page.get_text("dict")["blocks"]:
        if block.get("type") != 0:
            continue
        for line in block["lines"]:
            text = normalize_ws("".join(span["text"] for span in line["spans"]))
            if text:
                lines.append(_Line(text, tuple(line["bbox"]), "text_layer", None))
    total = hidden = 0
    for span in page.get_texttrace():
        n = len(span.get("chars", ()))
        total += n
        if span.get("type") == 3 or span.get("opacity", 1.0) == 0:
            hidden += n
    return lines, (hidden / total if total else 0.0)


def _image_cover(page: pymupdf.Page) -> float:
    page_area = area(tuple(page.rect))
    if page_area <= 0:
        return 0.0
    covered = sum(area(tuple(pymupdf.Rect(info["bbox"]) & page.rect)) for info in page.get_image_info())
    return min(1.0, covered / page_area)


def _choose(text_lines: list[_Line], hidden: float, ocr_lines: list[_Line]) -> tuple[list[_Line], str]:
    """Pick the primary reading of a page and fill gaps from the other one."""
    text_score = text_quality(" ".join(ln.text for ln in text_lines))
    ocr_score = text_quality(" ".join(ln.text for ln in ocr_lines))
    visible_text = hidden <= HIDDEN_SHARE and text_score > 0
    if visible_text and text_score * OCR_ADVANTAGE >= ocr_score:
        primary, secondary = text_lines, ocr_lines
    else:
        # A hidden text layer is someone else's OCR; it only competes on quality, never fills gaps.
        primary, secondary = ocr_lines, (text_lines if visible_text else [])
        if not ocr_lines:
            primary, secondary = text_lines, []
    # Gap fillers need two real words, so printer's marks ("CMY") and stray glyphs stay out.
    added = [ln for ln in secondary
             if text_quality(ln.text) >= 2 and all(containment(ln.bbox, p.bbox) < 0.3 for p in primary)]
    lines = primary + added
    sources = {ln.source for ln in lines}
    return lines, ("mixed" if len(sources) > 1 else (sources.pop() if sources else "text_layer"))


def _render(page: pymupdf.Page, path: Path) -> None:
    zoom = IMAGE_WIDTH_PX / max(1.0, page.rect.width)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False, colorspace=pymupdf.csRGB)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pix.tobytes("jpg", jpg_quality=82))


def _image_ref(path: Path) -> str:
    try:
        return path.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return f"{path.parent.name}/{path.name}"


def load_piece(source: str | Path | bytes, filename: str | None = None, *, ocr: OcrMode = "auto",
               render_dir: Path | None = None, ocr_cache_root: Path | None = None,
               on_page: Callable[[int, int, str], None] | None = None) -> Piece:
    """Load a promotional piece from a path or bytes.

    `render_dir`: when given, each page is rendered to `<render_dir>/<page index>.jpg` and
    `PageInfo.image` holds that path (repository relative when inside the repository).
    `on_page(index, count, source)` is called after each page, for progress reporting.
    """
    if isinstance(source, bytes):
        data = source
        name = filename or "piece"
    else:
        path = Path(source)
        try:
            data = path.read_bytes()
        except OSError as exc:
            raise PieceError(f"cannot read {path}: {exc}") from exc
        name = filename or path.name
    if not data:
        raise PieceError("empty file")
    media_type, filetype = sniff_media_type(data)
    piece_id = piece_id_for(data)
    cache = OCRCache(ocr_cache_root or data_dir() / "raw" / "ocr")
    try:
        doc = pymupdf.open(stream=data, filetype=filetype)
    except (RuntimeError, ValueError) as exc:
        raise PieceError(f"cannot open {name}: {exc}") from exc

    pages: list[PageInfo] = []
    blocks: list[TextBlock] = []
    with doc:
        for index, page in enumerate(doc):
            text_lines, hidden = _text_layer(page)
            chars = sum(len(ln.text) for ln in text_lines)
            similarity = english_similarity(" ".join(ln.text for ln in text_lines))
            wants_ocr = ocr == "always" or (ocr == "auto" and (
                chars < MIN_TEXT_CHARS or hidden > HIDDEN_SHARE or _image_cover(page) > IMAGE_COVER
                or (similarity is not None and similarity < MIN_ENGLISH)))
            ocr_lines: list[_Line] = []
            if wants_ocr:
                settings = ocr_settings(page)
                cached = cache.get(piece_id, index, settings)
                if cached is None:
                    cached = recognize_page(page)
                    cache.put(piece_id, index, settings, cached)
                ocr_lines = [_from_ocr(ln) for ln in clean_lines(cached)]
                lines, page_source = _choose(text_lines, hidden, ocr_lines)
            else:
                lines, page_source = text_lines, "text_layer"
            order = reading_order([ln.bbox for ln in lines])
            for n, i in enumerate(order):
                ln = lines[i]
                blocks.append(TextBlock(id=f"b{index}-{n}", page=index,
                                        bbox=tuple(round(v, 2) for v in ln.bbox),
                                        text=ln.text, source=ln.source, confidence=ln.confidence))
            image = None
            if render_dir is not None:
                image_path = render_dir / f"{index}.jpg"
                _render(page, image_path)
                image = _image_ref(image_path)
            pages.append(PageInfo(index=index, width=round(page.rect.width, 2),
                                  height=round(page.rect.height, 2), source=page_source, image=image))
            if on_page is not None:
                on_page(index, doc.page_count, page_source)
    return _assemble(piece_id, name, media_type, pages, blocks)


def _from_ocr(line: OCRLine) -> _Line:
    return _Line(line.text, line.bbox, "ocr", line.score)


def _assemble(piece_id: str, filename: str, media_type: str, pages: list[PageInfo],
              blocks: list[TextBlock]) -> Piece:
    parts: list[str] = []
    spans: list[tuple[str, int, int]] = []
    pos = 0
    for block in blocks:
        if parts:
            pos += 1  # the joining newline
        spans.append((block.id, pos, pos + len(block.text)))
        parts.append(block.text)
        pos += len(block.text)
    return Piece(id=piece_id, filename=filename, media_type=media_type, pages=pages, blocks=blocks,
                 text="\n".join(parts), block_spans=spans)


def piece_from_text(text: str, filename: str = "pasted.txt") -> Piece:
    """A one page Piece from plain text (one block per non-empty line), for pasted copy and controls.

    Boxes are synthetic (12 point lines on a US letter page) so downstream code can treat it like a PDF.
    """
    lines = [normalize_ws(line) for line in text.splitlines()]
    lines = [line for line in lines if line]
    if not lines:
        raise PieceError("no text")
    blocks = [TextBlock(id=f"b0-{n}", page=0, bbox=(36.0, 36.0 + 14 * n, min(576.0, 36.0 + 6 * len(line)),
                                                     48.0 + 14 * n),
                        text=line, source="text_layer", confidence=None)
              for n, line in enumerate(lines)]
    height = max(792.0, 72.0 + 14 * len(lines))
    page = PageInfo(index=0, width=612.0, height=height, source="text_layer", image=None)
    return _assemble(piece_id_for(text.encode("utf-8")), filename, "text/plain", [page], blocks)
