
import pymupdf
import pytest
from conftest import make_pdf

from precheck.pieces import PieceError, load_piece, piece_from_text
from precheck.pieces.layout import english_similarity, plausible_words, reading_order, text_quality
from precheck.pieces.loader import _choose, _Line
from precheck.pieces.ocr import MAX_RENDER_PX, OCRCache, OCRLine, clean_lines, render_zoom


def test_text_layer_piece_has_consistent_spans(piece_pdf, tmp_path):
    piece = load_piece(piece_pdf, render_dir=tmp_path / "pages", ocr_cache_root=tmp_path / "ocr")
    assert piece.media_type == "application/pdf" and len(piece.id) == 16
    assert [p.source for p in piece.pages] == ["text_layer", "text_layer"]
    assert piece.blocks[0].id == "b0-0" and piece.blocks[-1].page == 1
    for block_id, start, end in piece.block_spans:
        block = next(b for b in piece.blocks if b.id == block_id)
        assert piece.text[start:end] == block.text
    assert "75% of people (59 out of 79) experienced a response" in piece.text
    assert (tmp_path / "pages" / "0.jpg").exists() and piece.pages[0].image.endswith("0.jpg")


def test_reading_order_reads_columns_one_at_a_time():
    left = [(50, 100 + 15 * i, 280, 112 + 15 * i) for i in range(4)]
    right = [(320, 100 + 15 * i, 560, 112 + 15 * i) for i in range(4)]
    heading = [(50, 60, 560, 80)]
    order = reading_order(heading + right + left)  # input order deliberately scrambled
    assert order == [0, 5, 6, 7, 8, 1, 2, 3, 4]


def test_two_column_pdf_keeps_sentences_together(tmp_path):
    lines = [(50, 80, 11, "IMPORTANT SAFETY INFORMATION AND INDICATIONS FOR THIS PRODUCT PAGE")]
    lines += [(50, 120 + 14 * i, 10, t) for i, t in enumerate(["Drug X is a prescription", "medicine used to treat",
                                                             "adults with condition Y."])]
    lines += [(330, 120 + 14 * i, 10, t) for i, t in enumerate(["Serious infections can", "happen during treatment",
                                                              "with Drug X."])]
    path = tmp_path / "columns.pdf"
    make_pdf([lines], path)
    text = load_piece(path, ocr="never").text
    assert "Drug X is a prescription\nmedicine used to treat\nadults with condition Y." in text
    assert "Serious infections can\nhappen during treatment\nwith Drug X." in text


def test_rejects_unknown_and_empty_input(tmp_path):
    with pytest.raises(PieceError):
        load_piece(b"GIF89a....", "x.gif")
    with pytest.raises(PieceError):
        load_piece(b"", "empty.pdf")
    with pytest.raises(PieceError):
        load_piece(tmp_path / "missing.pdf")


def test_piece_from_text():
    piece = piece_from_text("Line one\n\n  Line   two  ")
    assert piece.text == "Line one\nLine two" and piece.media_type == "text/plain"
    assert piece.block_spans == [("b0-0", 0, 8), ("b0-1", 9, 17)]


def test_quality_rejects_scrambled_font_text():
    english = "Infusion-related reactions are common with this medicine and can be serious. " * 6
    shifted = "".join(chr((ord(c) - 97 + 3) % 26 + 97) if c.islower() else c for c in english)
    assert english_similarity(english) > 0.9 and english_similarity(shifted) < 0.8
    assert text_quality(shifted) == 0 and text_quality(english) == plausible_words(english) > 50
    assert english_similarity("short text") is None
    assert plausible_words(",1 ,1 ,1 7(9,0") == 0


def test_choose_prefers_ocr_over_a_hidden_or_scrambled_text_layer():
    ocr = [_Line("Niktimvo may offer fast and lasting responses", (0, 0, 100, 10), "ocr", 0.98)]
    hidden = [_Line("may offer fast and lasting", (0, 0, 100, 10), "text_layer", None)]
    lines, source = _choose(hidden, 1.0, ocr)
    assert source == "ocr" and lines == ocr
    visible = [_Line("Niktimvo may offer fast and lasting responses today", (0, 0, 100, 10), "text_layer", None),
               _Line("Footer text in the corner of the page", (0, 50, 100, 60), "text_layer", None)]
    lines, source = _choose(visible, 0.0, ocr)
    assert source == "text_layer" and len(lines) == 2


def test_render_zoom_caps_huge_pages():
    doc = pymupdf.open()
    doc.new_page(width=8460, height=6660)  # a 117 by 92 inch exhibit panel
    doc.new_page(width=612, height=792)
    panel, letter = doc[0], doc[1]
    assert round(render_zoom(panel) * 8460) <= MAX_RENDER_PX
    assert render_zoom(letter) == 2.0


def test_ocr_cache_is_keyed_by_settings(tmp_path):
    cache = OCRCache(tmp_path)
    lines = [OCRLine("A CHANCE TO STAY", (1.0, 2.0, 3.0, 4.0), 0.99)]
    cache.put("abc", 0, {"zoom": 2.0}, lines)
    assert cache.get("abc", 0, {"zoom": 2.0}) == lines
    assert cache.get("abc", 0, {"zoom": 1.0}) is None
    assert cache.get("abc", 1, {"zoom": 2.0}) is None


def test_clean_lines_drops_cjk_noise_and_overlap_duplicates():
    lines = [OCRLine("Niktimvo offered symptom improvement", (10, 10, 200, 20), 0.99),
             OCRLine("Niktimvo offered symptom", (10, 11, 150, 19), 0.9),     # cut copy from a strip overlap
             OCRLine("大", (300, 10, 310, 20), 0.6)]
    assert [ln.text for ln in clean_lines(lines)] == ["Niktimvo offered symptom improvement"]


def test_ocr_reads_an_image_only_page(tmp_path):
    """End to end through RapidOCR: a page with no text layer."""
    source = pymupdf.open()
    page = source.new_page(width=400, height=120)
    page.insert_text((20, 60), "Fast and lasting responses", fontsize=24, fontname="helv")
    png = page.get_pixmap(dpi=144).tobytes("png")
    piece = load_piece(png, "ad.png", ocr_cache_root=tmp_path / "ocr")
    assert piece.media_type == "image/png" and piece.pages[0].source == "ocr"
    assert "lasting responses" in piece.text.lower()
    assert any((tmp_path / "ocr" / piece.id).glob("p0.json"))
