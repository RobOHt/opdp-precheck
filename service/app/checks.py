"""Checks: creation with ``Idempotency-Key`` semantics, status views and saving reports.

A client may send ``Idempotency-Key`` with ``POST /v1/checks``. The key is stored with
the check (unique) together with a hash of the normalized request body:

* same key, same body: the existing check is returned (200), nothing new is queued;
* same key, different body: 409 ``idempotency_key_reused``;
* two requests racing with the same key: the unique constraint picks one winner and
  the loser answers as a replay of it.

Bodies are compared after validation and normalization, so key order, whitespace or an
omitted default do not make two identical requests look different.
"""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from service.app.catalog import ensure_label
from service.app.errors import BadRequest, Conflict, NotFound
from service.app.models import (
    Check,
    CheckEvent,
    Claim,
    Finding,
    IngestStatus,
    Label,
    Piece,
    RunStatus,
    utcnow,
)
from service.app.runtime import Services
from service.app.schemas import (
    CheckCreate,
    CheckOut,
    ErrorInfo,
    EventOut,
    LabelRef,
    PinnedLabelSpec,
    ReportOut,
    Timings,
)

_IDEMPOTENCY_KEY = re.compile(r"^[\x21-\x7e]{1,255}$")


def validate_idempotency_key(value: str | None) -> str | None:
    if value is None:
        return None
    if not _IDEMPOTENCY_KEY.match(value):
        raise BadRequest("Idempotency-Key must be 1 to 255 visible ASCII characters.", code="invalid_idempotency_key")
    return value


def request_hash(body: CheckCreate) -> str:
    canonical = json.dumps(body.model_dump(mode="json", exclude_none=True), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class CreatedCheck:
    check: Check
    created: bool


def create_check(services: Services, body: CheckCreate, *, idempotency_key: str | None) -> CreatedCheck:
    fingerprint = request_hash(body)
    if idempotency_key is not None:
        replayed = _replay(services, idempotency_key, fingerprint)
        if replayed is not None:
            return CreatedCheck(replayed, created=False)

    with services.session_factory() as session:
        piece = session.get(Piece, body.piece_id)
    if piece is None:
        raise NotFound(f"Piece {body.piece_id} was not found.", code="piece_not_found")
    if piece.status is IngestStatus.FAILED:
        raise Conflict("The piece could not be ingested. Upload it again to retry.", code="piece_failed")

    label_id: int | None = None
    if isinstance(body.label, PinnedLabelSpec):
        label, _ = ensure_label(services, body.label.setid, body.label.version)
        label_id = label.id

    check = Check(
        idempotency_key=idempotency_key,
        request_hash=fingerprint,
        piece_id=body.piece_id,
        label_id=label_id,
        label_request=body.label.model_dump(mode="json", exclude_none=True),
        mode=body.mode,
        status=RunStatus.QUEUED,
        event_seq=1,
    )
    try:
        with services.session_factory.begin() as session:
            session.add(check)
            session.flush()
            session.add(CheckEvent(check_id=check.id, seq=1, type="status", status=RunStatus.QUEUED.value, attempt=0))
    except IntegrityError:
        if idempotency_key is None:
            raise
        replayed = _replay(services, idempotency_key, fingerprint)
        if replayed is None:
            raise
        return CreatedCheck(replayed, created=False)
    services.dispatcher.run_check(check.id)
    return CreatedCheck(check, created=True)


def _replay(services: Services, key: str, fingerprint: str) -> Check | None:
    with services.session_factory() as session:
        existing = session.scalar(select(Check).where(Check.idempotency_key == key))
    if existing is None:
        return None
    if existing.request_hash != fingerprint:
        raise Conflict(
            "This Idempotency-Key was already used with a different request body.", code="idempotency_key_reused"
        )
    return existing


def get_check(session: Session, check_id: uuid.UUID) -> Check:
    check = session.get(Check, check_id)
    if check is None:
        raise NotFound(f"Check {check_id} was not found.", code="check_not_found")
    return check


def _elapsed_ms(start: datetime | None, end: datetime | None) -> int | None:
    if start is None or end is None:
        return None
    return int((end - start).total_seconds() * 1000)


def error_info(error: dict[str, Any] | None) -> ErrorInfo | None:
    return ErrorInfo.model_validate(error) if error else None


def check_view(session: Session, check_id: uuid.UUID) -> CheckOut:
    check = get_check(session, check_id)
    label = session.get(Label, check.label_id) if check.label_id is not None else None
    events = session.scalars(select(CheckEvent).where(CheckEvent.check_id == check.id).order_by(CheckEvent.seq)).all()
    run_end = check.finished_at or (utcnow() if check.started_at else None)
    return CheckOut(
        check_id=check.id,
        status=check.status,
        mode=check.mode,
        piece_id=check.piece_id,
        label=LabelRef(setid=label.setid, version=label.version, status=label.status) if label else None,
        label_request=check.label_request,
        attempts=check.attempts,
        created_at=check.created_at,
        started_at=check.started_at,
        finished_at=check.finished_at,
        timings=Timings(
            queued_ms=_elapsed_ms(check.created_at, check.started_at),
            run_ms=_elapsed_ms(check.started_at, run_end),
            pipeline_ms=check.pipeline_ms,
        ),
        progress=[
            EventOut(
                seq=e.seq,
                type=e.type,
                node=e.node,
                status=e.status,
                detail=e.detail,
                attempt=e.attempt,
                at=e.created_at,
            )
            for e in events
        ],
        summary=check.summary,
        llm_calls=check.llm_calls,
        cost_usd=check.cost_usd,
        error=error_info(check.error),
    )


def save_report(session: Session, check: Check, report: ReportOut, document: dict[str, Any]) -> None:
    """Store the report on the check and its claims and findings as rows (replacing any earlier ones)."""
    session.execute(delete(Claim).where(Claim.check_id == check.id))
    session.execute(delete(Finding).where(Finding.check_id == check.id))
    session.add_all(
        Claim(
            check_id=check.id,
            claim_key=claim.id,
            text=claim.text,
            start_offset=claim.start,
            end_offset=claim.end,
            page=claim.page,
            bbox=list(claim.bbox) if claim.bbox else None,
            kind=claim.kind,
        )
        for claim in report.claims
    )
    session.add_all(
        Finding(
            check_id=check.id,
            finding_key=finding.id,
            claim_key=finding.claim_id,
            verdict=finding.verdict,
            severity=finding.severity,
            categories=list(finding.categories),
            message=finding.message,
            measurements=[m.model_dump(mode="json") for m in finding.measurements],
            evidence=[link.model_dump(mode="json") for link in finding.evidence],
            omitted=list(finding.omitted),
            suggestion=finding.suggestion,
        )
        for finding in report.findings
    )
    run = report.run
    check.report = document
    check.summary = report.summary.model_dump(mode="json", by_alias=True)
    check.pipeline_version = run.pipeline_version
    check.provider = run.provider
    check.model = run.model
    check.llm_calls = run.llm_calls
    check.cost_usd = run.cost_usd
    check.pipeline_ms = run.duration_ms
