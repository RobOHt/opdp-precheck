"""Test doubles: a pipeline that returns precheck shaped documents, and a dispatcher that only records."""

from __future__ import annotations

import copy
import hashlib
import uuid
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from service.app.errors import PermanentError
from service.app.pipeline import IngestedPiece, LabelNotFound, LabelPin, Mode, Rendition, VaultPayload

FAKE_SETID = "bb6dba23-e7a6-4765-a1e6-b9e277ce0381"
FAKE_BRAND = "NIKTIMVO"
NODES = ("extract", "retrieve", "measure", "judge", "verify", "risk", "assemble")

PIECE_LINES = (
    "NIKTIMVO delivered fast and lasting responses.",
    "Seventy-five percent of patients responded by cycle 7.",
    "See full Prescribing Information.",
)


def jpeg_bytes(seed: str) -> bytes:
    """Distinct bytes that start like a JPEG; the service only stores them."""
    return b"\xff\xd8\xff\xe0" + hashlib.sha256(seed.encode()).digest() + b"\xff\xd9"


def piece_document(data: bytes, filename: str, media_type: str, pages: int = 2) -> dict[str, Any]:
    blocks: list[dict[str, Any]] = []
    spans: list[list[Any]] = []
    offset = 0
    for n, text in enumerate(PIECE_LINES):
        block_id = f"b{n % pages}-{n}"
        blocks.append(
            {
                "id": block_id,
                "page": n % pages,
                "bbox": [72.0, 72.0 + 30 * n, 540.0, 96.0 + 30 * n],
                "text": text,
                "source": "text_layer",
                "confidence": None,
            }
        )
        spans.append([block_id, offset, offset + len(text)])
        offset += len(text) + 1
    return {
        "id": hashlib.sha256(data).hexdigest()[:16],
        "filename": filename,
        "media_type": media_type,
        "pages": [
            {"index": i, "width": 612.0, "height": 792.0, "source": "text_layer", "image": None} for i in range(pages)
        ],
        "blocks": blocks,
        "text": "\n".join(PIECE_LINES),
        "block_spans": spans,
    }


def label_document(setid: str, version: int) -> dict[str, Any]:
    return {
        "setid": setid,
        "version": version,
        "effective_date": "20250115",
        "published_date": "2025-01-20",
        "title": "NIKTIMVO (axatilimab-csfr) injection, for intravenous use",
        "brand": FAKE_BRAND,
        "generic": "axatilimab-csfr",
        "source_url": f"https://dailymed.nlm.nih.gov/dailymed/getFile.cfm?type=zip&setid={setid}&version={version}",
        "sections": [
            {
                "id": "s1",
                "code": "34067-9",
                "code_name": "INDICATIONS & USAGE SECTION",
                "title": "1 INDICATIONS AND USAGE",
                "number": "1",
                "parent_id": None,
                "level": 1,
            },
            {
                "id": "s14",
                "code": "34092-7",
                "code_name": "CLINICAL STUDIES SECTION",
                "title": "14 CLINICAL STUDIES",
                "number": "14",
                "parent_id": None,
                "level": 1,
            },
        ],
        "passages": [
            {
                "id": "s1#p0",
                "section_id": "s1",
                "kind": "paragraph",
                "text": "NIKTIMVO is indicated for chronic graft-versus-host disease after failure of at least two "
                "prior lines of systemic therapy in patients weighing at least 40 kg.",
                "ordinal": 0,
            },
            {
                "id": "s14#p0",
                "section_id": "s14",
                "kind": "paragraph",
                "text": "The overall response rate through Cycle 7 Day 1 was 75% (95% CI: 64, 84).",
                "ordinal": 0,
            },
        ],
    }


def report_document(piece: dict[str, Any], label: dict[str, Any], mode: Mode, llm_calls: int) -> dict[str, Any]:
    setid, version = label["setid"], label["version"]
    link = {
        "anchor": f"{setid}:v{version}:s14#p0",
        "passage_id": "s14#p0",
        "section_id": "s14",
        "section_title": "14 CLINICAL STUDIES",
        "rank": 1,
        "score": 3.2,
        "quote": "The overall response rate through Cycle 7 Day 1 was 75%",
    }
    return {
        "run": {
            "run_id": uuid.uuid4().hex,
            "pipeline_version": "fake-1",
            "mode": mode,
            "provider": "fake" if mode == "llm" else None,
            "model": "fake-model" if mode == "llm" else None,
            "started_at": "2026-12-17T12:00:00+00:00",
            "duration_ms": 12,
            "llm_calls": llm_calls,
            "cost_usd": 0.001 if mode == "llm" else None,
            "steps": list(NODES),
        },
        "piece_id": piece["id"],
        "label": {
            "setid": setid,
            "version": version,
            "effective_date": label["effective_date"],
            "title": label["title"],
            "brand": label["brand"],
        },
        "claims": [
            {
                "id": "c1",
                "text": PIECE_LINES[0],
                "start": 0,
                "end": len(PIECE_LINES[0]),
                "page": 0,
                "bbox": [72.0, 72.0, 540.0, 96.0],
                "kind": "efficacy",
            },
            {
                "id": "c2",
                "text": PIECE_LINES[1],
                "start": len(PIECE_LINES[0]) + 1,
                "end": len(PIECE_LINES[0]) + 1 + len(PIECE_LINES[1]),
                "page": 1,
                "bbox": [72.0, 102.0, 540.0, 126.0],
                "kind": "efficacy",
            },
        ],
        "findings": [
            {
                "id": "f1",
                "claim_id": "c1",
                "verdict": "overstated",
                "categories": ["EFF"],
                "severity": "must_fix",
                "message": "The claim of fast and lasting responses overstates what the label shows.",
                "measurements": [{"check": "timing_claim", "status": "flag", "detail": "fast: no label time point"}],
                "evidence": [link],
                "omitted": [],
                "suggestion": None,
            },
            {
                "id": "f2",
                "claim_id": "c2",
                "verdict": "supported",
                "categories": [],
                "severity": "pass",
                "message": "The response rate matches Clinical Studies.",
                "measurements": [{"check": "numbers_match", "status": "pass", "detail": "75% found"}],
                "evidence": [link],
                "omitted": [],
                "suggestion": None,
            },
            {
                "id": "f3",
                "claim_id": None,
                "verdict": "risk_omitted",
                "categories": ["RISK"],
                "severity": "must_fix",
                "message": "The piece omits infusion related reactions.",
                "measurements": [],
                "evidence": [],
                "omitted": ["5.1 Infusion-Related Reactions"],
                "suggestion": None,
            },
        ],
        "summary": {"must_fix": 2, "review": 0, "pass": 1, "by_category": {"EFF": 1, "RISK": 1}},
    }


@dataclass
class FakePipeline:
    """Deterministic stand in for precheck. Queue exceptions with :meth:`fail_next`."""

    pages: int = 2
    llm_calls: int = 2
    latest_version: int = 5
    """The version resolve_label returns (change it to simulate a new DailyMed version)."""
    vectors: bool = False
    calls: Counter[str] = field(default_factory=Counter)
    _failures: defaultdict[str, list[BaseException]] = field(default_factory=lambda: defaultdict(list))
    report_override: Callable[[dict[str, Any]], dict[str, Any]] | None = None

    def fail_next(self, method: str, *errors: BaseException) -> None:
        self._failures[method].extend(errors)

    def _enter(self, method: str) -> None:
        self.calls[method] += 1
        if self._failures[method]:
            raise self._failures[method].pop(0)

    def ingest_piece(self, data: bytes, filename: str, media_type: str) -> IngestedPiece:
        self._enter("ingest_piece")
        document = piece_document(data, filename, media_type, pages=self.pages)
        images = [jpeg_bytes(f"{document['id']}:{i}") for i in range(self.pages)]
        return IngestedPiece(document=document, page_images=images)

    def resolve_label(self, brand_or_setid: str, as_of: date) -> LabelPin:
        self._enter("resolve_label")
        if brand_or_setid.upper() not in (FAKE_BRAND, FAKE_SETID.upper()):
            raise LabelNotFound(f"No DailyMed label for {brand_or_setid!r}")
        return LabelPin(setid=FAKE_SETID, version=self.latest_version)

    def load_label(self, setid: str, version: int) -> dict[str, Any]:
        self._enter("load_label")
        return label_document(setid, version)

    def embed_passages(self, texts: list[str]) -> list[list[float]] | None:
        self._enter("embed_passages")
        if not self.vectors:
            return None
        return [[float(len(text) % 7), 1.0, 0.5] for text in texts]

    def run_check(
        self,
        piece: dict[str, Any],
        label: dict[str, Any],
        *,
        mode: Mode,
        max_llm_calls: int,
        on_event: Callable[[dict[str, Any]], None],
        before_model_call: Callable[[], None],
    ) -> dict[str, Any]:
        self._enter("run_check")
        calls = 0
        for node in NODES:
            on_event({"type": "step", "node": node, "status": "start", "detail": ""})
            if node == "judge" and mode == "llm":
                for _ in range(min(self.llm_calls, max_llm_calls)):
                    before_model_call()
                    calls += 1
            on_event({"type": "step", "node": node, "status": "done", "detail": f"{node} finished"})
        report = report_document(piece, label, mode, calls)
        return self.report_override(report) if self.report_override else report

    def build_vault_payload(
        self,
        report: dict[str, Any],
        piece: dict[str, Any],
        label: dict[str, Any],
        *,
        piece_doc_version_id: str,
        label_doc_version_id: str,
    ) -> VaultPayload:
        """The shape of precheck.vault.build_payload: anchor batches with keys, then piece batches whose
        references hold ``{{anchor:<id>}}`` placeholders."""
        self._enter("build_vault_payload")
        anchors: dict[str, dict[str, Any]] = {}
        piece_annotations: list[dict[str, Any]] = []
        for finding in report["findings"]:
            for link in finding["evidence"]:
                anchors.setdefault(
                    link["anchor"],
                    {
                        "type__sys": "anchor__sys",
                        "document_version_id__sys": label_doc_version_id,
                        "anchor_name__sys": f"{link['section_title']} {link['passage_id']}"[:140],
                        "placemark": {"type__sys": "text__sys", "text_start_index__sys": 0, "text_end_index__sys": 10},
                    },
                )
            if finding["claim_id"] and finding["evidence"]:
                piece_annotations.append(
                    {
                        "type__sys": "document_link__sys",
                        "document_version_id__sys": piece_doc_version_id,
                        "title__sys": finding["claim_id"],
                        "placemark": {
                            "type__sys": "text__sys",
                            "style__sys": "text_link__sys",
                            "page_number__sys": 1,
                            "coordinates__sys": [72.0, 720.0, 540.0, 720.0, 72.0, 696.0, 540.0, 696.0],
                        },
                        "references": [
                            {
                                "type__sys": "anchor__sys",
                                "document_version_id__sys": label_doc_version_id,
                                "annotation__sys": "{{anchor:" + link["anchor"] + "}}",
                            }
                            for link in finding["evidence"]
                        ],
                    }
                )
            if finding["severity"] != "pass":
                piece_annotations.append(
                    {
                        "type__sys": "note__sys",
                        "document_version_id__sys": piece_doc_version_id,
                        "comment__sys": finding["message"],
                        "placemark": {"type__sys": "sticky__sys", "page_number__sys": 1},
                    }
                )
        document = {
            "api_version": "v26.3",
            "batches": [
                {
                    "name": "label_anchors",
                    "document_version_id__sys": label_doc_version_id,
                    "annotations": list(anchors.values()),
                    "anchor_keys": list(anchors),
                },
                {
                    "name": "piece_annotations",
                    "document_version_id__sys": piece_doc_version_id,
                    "annotations": piece_annotations,
                },
            ],
        }
        return VaultPayload.from_document(document)

    def resolve_anchor_references(
        self, annotations: list[dict[str, Any]], anchor_ids: dict[str, str]
    ) -> list[dict[str, Any]]:
        resolved = copy.deepcopy(annotations)
        for annotation in resolved:
            for reference in annotation.get("references", []):
                key = reference["annotation__sys"].removeprefix("{{anchor:").removesuffix("}}")
                if key not in anchor_ids:
                    raise PermanentError("vault_payload_invalid", f"anchor {key} was not created")
                reference["annotation__sys"] = anchor_ids[key]
        return resolved

    def label_rendition(self, label: dict[str, Any]) -> Rendition:
        self._enter("label_rendition")
        text = "\n".join(p["text"] for p in label["passages"])
        return Rendition(
            data=text.encode("utf-8"), filename=f"{label['setid']}-v{label['version']}.txt", media_type="text/plain"
        )


@dataclass
class RecordingDispatcher:
    """Records what would be enqueued, without running anything."""

    sent: list[tuple[str, Any, float | None]] = field(default_factory=list)

    def ingest_piece(self, piece_id: str) -> None:
        self.sent.append(("ingest_piece", piece_id, None))

    def resolve_label(self, label_id: int) -> None:
        self.sent.append(("resolve_label", label_id, None))

    def run_check(self, check_id: uuid.UUID, *, countdown: float | None = None) -> None:
        self.sent.append(("run_check", check_id, countdown))

    def push_vault(self, push_id: uuid.UUID) -> None:
        self.sent.append(("push_vault", push_id, None))

    def names(self) -> list[str]:
        return [name for name, _, _ in self.sent]
