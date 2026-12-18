"""Veeva Vault PromoMats annotation payloads for a report (docs/DESIGN.md section 9).

Two kinds of batch for `POST /api/v26.3/objects/documents/annotations/batch`:

1. On the label rendition: one `anchor__sys` per label passage that a finding quotes, placed by text
   indices into the label text rendition (`label_text`), and by page and coordinates when a label PDF
   rendition is given.
2. On the piece: one `document_link__sys` per claim with verified evidence, covering the claim's lines
   (8 coordinates per rectangle, 72 dpi points, origin bottom left) and referencing the anchors; plus one
   `note__sys` per finding that is not a pass, so the reviewer sees the message in Vault.

Anchor ids are assigned by Vault when the anchors are created, so piece batches reference anchors with
the placeholder `{{anchor:<anchor id>}}`; `resolve_references` swaps in the real ids before sending.
"""
from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from ..labels.spl import section_by_id
from ..models import Finding, Label, Piece, Report

API_VERSION = "v26.3"
BATCH_ENDPOINT = f"/api/{API_VERSION}/objects/documents/annotations/batch"
MAX_BATCH = 500
MAX_NAME = 140
MAX_TITLE = 255


def placeholder(anchor: str) -> str:
    return "{{anchor:" + anchor + "}}"


def label_text(label: Label) -> tuple[str, dict[str, int]]:
    """The label as plain text (section titles and passages, one per line, highlights left out) and the
    start offset of each passage in it. Anchor text indices point into this text."""
    lines: list[str] = []
    offsets: dict[str, int] = {}
    position = 0
    by_section: dict[str, list] = {}
    for passage in label.passages:
        if passage.kind != "highlights":
            by_section.setdefault(passage.section_id, []).append(passage)
    for section in label.sections:
        entries = [(None, section.title)] if section.title else []
        entries += [(p.id, p.text) for p in by_section.get(section.id, [])]
        for passage_id, text in entries:
            if passage_id is not None:
                offsets[passage_id] = position
            lines.append(text)
            position += len(text) + 1
    return "\n".join(lines), offsets


def _rectangles(boxes: list[tuple[float, float, float, float]], page_height: float) -> list[float]:
    coords: list[float] = []
    for x0, y0, x1, y1 in boxes:
        top, bottom = page_height - y0, page_height - y1
        coords += [round(v, 2) for v in (x0, top, x1, top, x0, bottom, x1, bottom)]
    return coords


def _claim_boxes(piece: Piece, start: int, end: int, page: int) -> list[tuple[float, float, float, float]]:
    blocks = {b.id: b for b in piece.blocks}
    return [blocks[bid].bbox for bid, b_start, b_end in piece.block_spans
            if b_start < end and b_end > start and blocks[bid].page == page]


def _anchor_name(label: Label, finding_quote: str, section_id: str) -> str:
    section = section_by_id(label).get(section_id)
    prefix = (section.number or section.title) if section else ""
    return f"{prefix} {finding_quote}".strip()[:MAX_NAME]


def _pdf_placement(label_pdf: Path, quote: str) -> tuple[int, list[float]] | None:
    """Page number (1 based) and coordinates of the quote in a label PDF rendition, if found."""
    import pymupdf

    with pymupdf.open(label_pdf) as doc:
        probe = quote[:120]
        for page in doc:
            rects = page.search_for(probe)
            if rects:
                height = page.rect.height
                return page.number + 1, _rectangles([(r.x0, r.y0, r.x1, r.y1) for r in rects], height)
    return None


def _note_text(finding: Finding) -> str:
    verdict = finding.verdict.replace("_", " ")
    return f"Pre-MLR check, {verdict} ({', '.join(finding.categories) or 'no category'}): {finding.message}"


def _split(annotations: list[dict], name: str, doc_version: str, keys: list[str] | None = None) -> list[dict]:
    out = []
    for i in range(0, max(len(annotations), 1), MAX_BATCH):
        chunk = annotations[i:i + MAX_BATCH]
        if not chunk:
            continue
        batch: dict[str, Any] = {"name": name if i == 0 else f"{name}_{i // MAX_BATCH + 1}",
                                 "document_version_id__sys": doc_version, "annotations": chunk}
        if keys is not None:
            batch["anchor_keys"] = keys[i:i + MAX_BATCH]
        out.append(batch)
    return out


def build_payload(report: Report, piece: Piece, label: Label, *, piece_doc_version_id: str,
                  label_doc_version_id: str, label_pdf: Path | None = None) -> dict:
    """Annotation batches that link each claim on the piece to its label evidence."""
    text, offsets = label_text(label)
    passages = {p.id: p for p in label.passages}
    claims = {c.id: c for c in report.claims}
    pages = {p.index: p for p in piece.pages}

    anchors: list[dict] = []
    anchor_keys: list[str] = []
    for finding in report.findings:
        for link in finding.evidence:
            if link.quote is None or link.anchor in anchor_keys or link.passage_id not in passages:
                continue
            passage = passages[link.passage_id]
            within = passage.text.find(link.quote)
            start = offsets.get(link.passage_id, 0) + max(within, 0)
            placemark: dict[str, Any] = {"type__sys": "text__sys", "text_start_index__sys": start,
                                         "text_end_index__sys": start + len(link.quote)}
            if label_pdf is not None:
                placed = _pdf_placement(label_pdf, link.quote)
                if placed is not None:
                    placemark["page_number__sys"], placemark["coordinates__sys"] = placed
            anchors.append({"type__sys": "anchor__sys", "document_version_id__sys": label_doc_version_id,
                            "anchor_name__sys": _anchor_name(label, link.quote, link.section_id),
                            "placemark": placemark})
            anchor_keys.append(link.anchor)

    piece_annotations: list[dict] = []
    for finding in report.findings:
        claim = claims.get(finding.claim_id) if finding.claim_id else None
        quoted = [link for link in finding.evidence if link.quote is not None]
        placemark: dict[str, Any] | None = None
        if claim is not None and claim.page is not None and claim.start >= 0:
            boxes = _claim_boxes(piece, claim.start, claim.end, claim.page)
            if boxes:
                placemark = {"type__sys": "text__sys", "style__sys": "text_link__sys",
                             "page_number__sys": claim.page + 1,
                             "coordinates__sys": _rectangles(boxes, pages[claim.page].height)}
        if claim is not None and quoted and placemark is not None:
            piece_annotations.append({
                "type__sys": "document_link__sys", "document_version_id__sys": piece_doc_version_id,
                "title__sys": claim.text[:MAX_TITLE], "placemark": placemark,
                "references": [{"type__sys": "anchor__sys", "document_version_id__sys": label_doc_version_id,
                                "annotation__sys": placeholder(link.anchor)} for link in quoted],
            })
        if finding.severity != "pass":
            note_mark = ({"type__sys": "text__sys", "page_number__sys": placemark["page_number__sys"],
                          "coordinates__sys": placemark["coordinates__sys"]} if placemark is not None else
                         {"type__sys": "sticky__sys", "page_number__sys": 1,
                          "coordinates__sys": [36.0, round(pages[0].height - 36.0, 2)] if pages else [36.0, 36.0]})
            piece_annotations.append({"type__sys": "note__sys", "document_version_id__sys": piece_doc_version_id,
                                      "comment__sys": _note_text(finding)[:4000], "placemark": note_mark})

    return {
        "api_version": API_VERSION,
        "endpoint": BATCH_ENDPOINT,
        "label": {"setid": label.setid, "version": label.version, "document_version_id__sys": label_doc_version_id,
                  "text_rendition_chars": len(text), "pdf_rendition": label_pdf is not None},
        "piece": {"id": piece.id, "document_version_id__sys": piece_doc_version_id},
        "batches": (_split(anchors, "label_anchors", label_doc_version_id, anchor_keys)
                    + _split(piece_annotations, "piece_annotations", piece_doc_version_id)),
    }


def resolve_references(annotations: list[dict], anchor_ids: dict[str, str]) -> list[dict]:
    """Copies of the annotations with `{{anchor:...}}` placeholders replaced by Vault annotation ids."""
    out = copy.deepcopy(annotations)
    for annotation in out:
        for ref in annotation.get("references", []):
            value = ref.get("annotation__sys", "")
            if value.startswith("{{anchor:") and value.endswith("}}"):
                key = value[len("{{anchor:"):-2]
                if key not in anchor_ids:
                    raise KeyError(f"anchor {key} was not created")
                ref["annotation__sys"] = anchor_ids[key]
    return out
