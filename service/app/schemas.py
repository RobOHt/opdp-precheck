"""Request and response models of the v1 HTTP API.

The ``Report*`` models are the v1 wire shape of precheck's ``Report`` (docs/DESIGN.md
section 3.3). The worker validates every report against them before saving it, so a
change in the library that would break API clients fails the check loudly instead of
reaching them. Fields the library adds later are stored with the report and only
appear in the API once they are added here.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from service.app.models import CheckMode, IngestStatus, RunStatus

SetId = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)]
PieceId = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{16}$")]

Category = Literal["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"]
Verdict = Literal[
    "supported",
    "overstated",
    "unsupported",
    "needs_other_reference",
    "risk_omitted",
    "indication_incomplete",
    "not_assessed",
]
Severity = Literal["must_fix", "review", "pass"]
ClaimKind = Literal[
    "efficacy",
    "safety",
    "dosing",
    "administration",
    "mechanism",
    "indication",
    "comparative",
    "quality_of_life",
    "other",
]


class ErrorInfo(BaseModel):
    code: str
    message: str
    details: list[dict[str, Any]] | None = None


# Pieces


class PieceOut(BaseModel):
    piece_id: str = Field(description="First 16 hex characters of the SHA-256 of the file.")
    status: IngestStatus
    pages: int | None = Field(description="Page count, known once ingestion has finished.")
    filename: str
    media_type: str
    size_bytes: int
    sha256: str
    created_at: datetime
    ingested_at: datetime | None
    error: ErrorInfo | None = None


class PageOut(BaseModel):
    index: int
    width: float = Field(description="PDF points.")
    height: float = Field(description="PDF points.")
    source: str = Field(description="text_layer, ocr or mixed.")
    image_url: str | None = Field(description="Presigned GET URL of the rendered page (JPEG).")


class PagesOut(BaseModel):
    piece_id: str
    expires_in_seconds: int
    pages: list[PageOut]


# Labels


class LabelResolveIn(BaseModel):
    """Exactly one of ``brand`` or ``setid``, and the date the label must have been in force."""

    model_config = ConfigDict(extra="forbid")

    brand: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)] | None = None
    setid: SetId | None = None
    as_of: date

    @model_validator(mode="after")
    def _one_of(self) -> LabelResolveIn:
        if (self.brand is None) == (self.setid is None):
            raise ValueError("give exactly one of brand or setid")
        return self

    @property
    def brand_or_setid(self) -> str:
        return self.setid or self.brand or ""


class LabelOut(BaseModel):
    setid: str
    version: int
    status: IngestStatus
    title: str | None = None
    brand: str | None = None
    effective_date: str | None = None
    published_date: str | None = None
    passages: int = 0
    error: ErrorInfo | None = None


class LabelDriftOut(BaseModel):
    setid: str
    in_use_version: int
    latest_version: int
    detected_at: datetime


# Checks


class PinnedLabelSpec(BaseModel):
    """A label version chosen by the caller."""

    model_config = ConfigDict(extra="forbid")

    setid: SetId
    version: int = Field(ge=1)


class AsOfLabelSpec(BaseModel):
    """The label version in force on a date, for a brand or a setid. Resolved by the worker."""

    model_config = ConfigDict(extra="forbid")

    brand: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)] | None = None
    setid: SetId | None = None
    as_of: date

    @model_validator(mode="after")
    def _one_of(self) -> AsOfLabelSpec:
        if (self.brand is None) == (self.setid is None):
            raise ValueError("give exactly one of brand or setid")
        return self

    @property
    def brand_or_setid(self) -> str:
        return self.setid or self.brand or ""


class CheckCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "piece_id": "3f2a9c0d1b7e4a55",
                    "label": {"brand": "NIKTIMVO", "as_of": "2026-04-22"},
                    "mode": "rules",
                }
            ]
        },
    )

    piece_id: PieceId
    label: PinnedLabelSpec | AsOfLabelSpec
    mode: CheckMode = Field(description="rules: deterministic checks only. llm: adds model judgment (costs money).")


class CheckAccepted(BaseModel):
    check_id: uuid.UUID
    status: RunStatus


class EventOut(BaseModel):
    seq: int
    type: str = Field(description="status, step or retry.")
    node: str | None
    status: str | None
    detail: str | None
    attempt: int
    at: datetime


class Timings(BaseModel):
    queued_ms: int | None = Field(description="From creation to the first attempt starting.")
    run_ms: int | None = Field(description="From the first attempt starting to the end, including retries.")
    pipeline_ms: int | None = Field(description="Time spent in the pipeline on the successful attempt.")


class LabelRef(BaseModel):
    setid: str
    version: int
    status: IngestStatus


class CheckOut(BaseModel):
    check_id: uuid.UUID
    status: RunStatus
    mode: CheckMode
    piece_id: str
    label: LabelRef | None = Field(description="The pinned label, once resolved.")
    label_request: dict[str, Any]
    attempts: int
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    timings: Timings
    progress: list[EventOut]
    summary: dict[str, Any] | None
    llm_calls: int | None
    cost_usd: float | None
    error: ErrorInfo | None = None


# Report (wire shape of precheck.models.Report)


class _Lenient(BaseModel):
    model_config = ConfigDict(extra="ignore")


class ReportClaim(_Lenient):
    id: str
    text: str
    start: int
    end: int
    page: int | None
    bbox: tuple[float, float, float, float] | None
    kind: ClaimKind


class ReportLink(_Lenient):
    anchor: str
    passage_id: str
    section_id: str
    section_title: str
    rank: int
    score: float
    quote: str | None


class ReportMeasurement(_Lenient):
    check: str
    status: Literal["pass", "flag", "info"]
    detail: str


class ReportFinding(_Lenient):
    id: str
    claim_id: str | None
    verdict: Verdict
    categories: list[Category]
    severity: Severity
    message: str
    measurements: list[ReportMeasurement]
    evidence: list[ReportLink]
    omitted: list[str] = []
    suggestion: str | None = None


class ReportRun(_Lenient):
    run_id: str
    pipeline_version: str
    mode: Literal["rules", "llm"]
    provider: str | None
    model: str | None
    started_at: str
    duration_ms: int
    llm_calls: int
    cost_usd: float | None
    steps: list[str]


class ReportSummary(_Lenient):
    model_config = ConfigDict(extra="ignore", populate_by_name=True, serialize_by_alias=True)

    must_fix: int
    review: int
    pass_: int = Field(alias="pass")
    by_category: dict[str, int]


class ReportOut(_Lenient):
    run: ReportRun
    piece_id: str
    label: dict[str, Any] = Field(description='{"setid", "version", "effective_date", "title", "brand"}')
    claims: list[ReportClaim]
    findings: list[ReportFinding]
    summary: ReportSummary


# Vault


class VaultPayloadOut(BaseModel):
    piece_doc_version_id: str
    label_doc_version_id: str
    placeholders: bool = Field(description="True when no push has created the Vault documents yet.")
    payload: dict[str, Any] = Field(description="Annotation batches as precheck.vault.build_payload returns them.")


class VaultPushOut(BaseModel):
    push_id: uuid.UUID
    check_id: uuid.UUID
    status: RunStatus
    target: str
    attempts: int
    piece_document_version_id: str | None
    label_document_version_id: str | None
    anchors_created: int
    annotations_created: int
    annotation_ids: list[str]
    created_at: datetime
    finished_at: datetime | None
    error: ErrorInfo | None = None


# Health


class HealthOut(BaseModel):
    status: Literal["ok"]
    version: str


class DependencyStatus(BaseModel):
    ok: bool
    latency_ms: float
    error: str | None = None


class ReadyOut(BaseModel):
    status: Literal["ready", "unavailable"]
    checks: dict[str, DependencyStatus]
