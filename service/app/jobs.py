"""Background jobs, as plain functions over :class:`~service.app.runtime.Services`.

Celery delivers each job at least once, so every job here is safe to run again:

* it takes an idempotency lock on the row it works on and stops if another worker holds it;
* it reads the row's state first, so a second delivery of finished work does nothing;
* it raises :class:`TransientError` to ask for a retry (the Celery task retries with
  exponential backoff and jitter), and records a permanent failure on the row instead
  of raising, so clients can see what went wrong.

The Celery wrappers live in :mod:`service.app.worker`.
"""

from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from enum import StrEnum
from typing import Any

from pydantic import ValidationError
from sqlalchemy import delete, func, select, update
from sqlalchemy.exc import IntegrityError

from service.app.catalog import ensure_label, label_document, piece_document, resolve_pin
from service.app.checks import save_report
from service.app.errors import PermanentError, TransientError, is_transient
from service.app.events import EventView
from service.app.locks import held_lock, lock_key
from service.app.models import (
    Check,
    IngestStatus,
    Label,
    LabelDrift,
    LabelPassage,
    Page,
    Piece,
    RunStatus,
    VaultPush,
    utcnow,
)
from service.app.runtime import Services
from service.app.schemas import ReportOut
from service.app.storage import ObjectNotFound, page_image_key
from service.app.vault import VaultError

logger = logging.getLogger(__name__)

_MAX_DETAIL = 2000


class Outcome(StrEnum):
    DONE = "done"
    """The work finished, successfully or with a failure recorded on the row."""
    SKIPPED = "skipped"
    """Nothing to do: already finished, gone, or held by another worker."""
    WAITING = "waiting"
    """An input is being prepared by another worker; run again shortly."""


@dataclass(frozen=True)
class Attempt:
    number: int
    """1 for the first delivery, 2 for the first retry, and so on."""
    maximum: int

    @property
    def final(self) -> bool:
        return self.number >= self.maximum


def as_failure(exc: BaseException) -> TransientError | PermanentError:
    """Sort any exception into retry later (transient) or give up (permanent)."""
    if isinstance(exc, (TransientError, PermanentError)):
        return exc
    failure: TransientError | PermanentError
    if is_transient(exc):
        failure = TransientError(f"{type(exc).__name__}: {exc}")
    elif isinstance(exc, VaultError):
        failure = PermanentError("vault_rejected", str(exc))
    elif isinstance(exc, ObjectNotFound):
        failure = PermanentError("object_missing", f"Stored object {exc} is missing.")
    else:
        logger.error("unexpected job error", exc_info=exc)
        failure = PermanentError("internal_error", f"{type(exc).__name__}: {exc}")
    failure.__cause__ = exc
    return failure


def error_doc(code: str, message: str) -> dict[str, Any]:
    return {"code": code, "message": message[:_MAX_DETAIL]}


def final_error(failure: TransientError | PermanentError, attempt: Attempt) -> PermanentError:
    if isinstance(failure, PermanentError):
        return failure
    return PermanentError("retries_exhausted", f"Gave up after {attempt.number} attempts. Last error: {failure}")


def should_retry(failure: TransientError | PermanentError, attempt: Attempt) -> bool:
    return isinstance(failure, TransientError) and not attempt.final


# Pieces and labels


def _settle_ingest_failure(
    services: Services,
    model: type[Piece] | type[Label],
    row_id: object,
    failure: TransientError | PermanentError,
    attempt: Attempt,
) -> Outcome:
    """Queue the row again and raise (retry due), or mark it failed."""
    retry = should_retry(failure, attempt)
    if retry:
        status, error = IngestStatus.QUEUED, error_doc("retrying", str(failure))
    else:
        final = final_error(failure, attempt)
        status, error = IngestStatus.FAILED, error_doc(final.code, final.message)
    with services.session_factory.begin() as session:
        session.execute(
            update(model)
            .where(model.id == row_id)
            .values(status=status, error=error)
            .execution_options(synchronize_session=False)
        )
    if retry:
        raise failure
    logger.warning("%s %s failed", model.__tablename__, row_id, extra={"error": str(failure)})
    return Outcome.DONE


def ingest_piece(services: Services, piece_id: str, attempt: Attempt) -> Outcome:
    """Text layer, OCR fallback, page images to object storage, pages and text to Postgres."""
    with held_lock(services.redis, lock_key("piece", piece_id), services.settings.lock_ttl_seconds) as acquired:
        if not acquired:
            return Outcome.SKIPPED
        with services.session_factory.begin() as session:
            piece = session.get(Piece, piece_id)
            if piece is None or piece.status in (IngestStatus.READY, IngestStatus.FAILED):
                return Outcome.SKIPPED
            piece.status = IngestStatus.PROCESSING
            piece.attempts += 1
            storage_key, filename, media_type = piece.storage_key, piece.filename, piece.media_type
        try:
            data = services.store.get(storage_key)
            ingested = services.pipeline.ingest_piece(data, filename, media_type)
            image_keys: list[str] = []
            for image in ingested.page_images:
                key = page_image_key(image)
                services.store.put(key, image, content_type="image/jpeg")
                image_keys.append(key)
            document = ingested.document
            pages = document["pages"]
        except Exception as exc:
            return _settle_ingest_failure(services, Piece, piece_id, as_failure(exc), attempt)

        with services.session_factory.begin() as session:
            piece = session.get(Piece, piece_id)
            if piece is None:
                return Outcome.SKIPPED
            if document.get("id") != piece.id:
                logger.warning("pipeline piece id differs from the content hash", extra={"piece_id": piece.id})
            session.execute(delete(Page).where(Page.piece_id == piece_id))
            for page in pages:
                index = int(page["index"])
                session.add(
                    Page(
                        piece_id=piece_id,
                        index=index,
                        width=float(page["width"]),
                        height=float(page["height"]),
                        source=str(page["source"]),
                        image_key=image_keys[index] if index < len(image_keys) else None,
                    )
                )
            piece.text = document["text"]
            piece.blocks = document["blocks"]
            piece.block_spans = document["block_spans"]
            piece.page_count = len(pages)
            piece.status = IngestStatus.READY
            piece.error = None
            piece.ingested_at = utcnow()
        return Outcome.DONE


def _passage_vectors(services: Services, passages: list[dict[str, Any]]) -> list[list[float] | None]:
    """Embeddings for the passages when the pipeline provides them, else no vectors (they are optional)."""
    vectors = services.pipeline.embed_passages([p["text"] for p in passages])
    if vectors is None:
        return [None] * len(passages)
    if len(vectors) != len(passages):
        logger.warning("embedder returned %s vectors for %s passages; skipping them", len(vectors), len(passages))
        return [None] * len(passages)
    return list(vectors)


def fetch_label(services: Services, label_id: int, attempt: Attempt) -> Outcome:
    """Fetch one DailyMed label version, parse it, and store its sections, passages and embeddings."""
    with held_lock(services.redis, lock_key("label", str(label_id)), services.settings.lock_ttl_seconds) as acquired:
        if not acquired:
            return Outcome.SKIPPED
        with services.session_factory.begin() as session:
            label = session.get(Label, label_id)
            if label is None or label.status in (IngestStatus.READY, IngestStatus.FAILED):
                return Outcome.SKIPPED
            label.status = IngestStatus.PROCESSING
            label.attempts += 1
            setid, version = label.setid, label.version
        try:
            document = services.pipeline.load_label(setid, version)
            if document.get("setid") != setid or document.get("version") != version:
                raise PermanentError(
                    "label_mismatch",
                    f"Asked for {setid} v{version}, got {document.get('setid')} v{document.get('version')}.",
                )
            passages = document["passages"]
            vectors = _passage_vectors(services, passages)
        except Exception as exc:
            return _settle_ingest_failure(services, Label, label_id, as_failure(exc), attempt)

        with services.session_factory.begin() as session:
            label = session.get(Label, label_id)
            if label is None:
                return Outcome.SKIPPED
            session.execute(delete(LabelPassage).where(LabelPassage.label_id == label_id))
            session.add_all(
                LabelPassage(
                    label_id=label_id,
                    passage_id=p["id"],
                    section_id=p["section_id"],
                    kind=p["kind"],
                    ordinal=p["ordinal"],
                    position=position,
                    text=p["text"],
                    embedding=vector,
                )
                for position, (p, vector) in enumerate(zip(passages, vectors, strict=True))
            )
            label.title = document["title"]
            label.brand = document["brand"]
            label.generic = document.get("generic")
            label.effective_date = document["effective_date"]
            label.published_date = document.get("published_date")
            label.source_url = document["source_url"]
            label.sections = document["sections"]
            label.passage_count = len(passages)
            label.status = IngestStatus.READY
            label.error = None
            label.fetched_at = utcnow()
        return Outcome.DONE


# Checks


def _record(services: Services, check_id: uuid.UUID, attempt: Attempt, **fields: Any) -> None:
    detail = fields.pop("detail", None)
    services.events.record(
        check_id, detail=str(detail)[:_MAX_DETAIL] if detail else None, attempt=attempt.number, **fields
    )


def _ensure_piece(services: Services, check_id: uuid.UUID, piece_id: str, attempt: Attempt) -> bool:
    """True when the piece is ingested. Ingests it here if nobody else is doing it."""
    with services.session_factory() as session:
        status = session.scalar(select(Piece.status).where(Piece.id == piece_id))
    if status is IngestStatus.QUEUED or status is IngestStatus.PROCESSING:
        _record(services, check_id, attempt, type="step", node="ingest_piece", status="start")
        ingest_piece(services, piece_id, attempt)
        with services.session_factory() as session:
            status = session.scalar(select(Piece.status).where(Piece.id == piece_id))
        if status is IngestStatus.READY:
            _record(services, check_id, attempt, type="step", node="ingest_piece", status="done")
    if status is IngestStatus.FAILED:
        raise PermanentError("piece_failed", "The piece could not be ingested.")
    if status is None:
        raise PermanentError("piece_not_found", f"Piece {piece_id} no longer exists.")
    return status is IngestStatus.READY


def _pin_label(services: Services, check_id: uuid.UUID, request: dict[str, Any], attempt: Attempt) -> int:
    """Resolve ``{brand or setid, as_of}`` to a label version and record it on the check."""
    brand_or_setid = str(request.get("setid") or request.get("brand"))
    as_of = date.fromisoformat(str(request["as_of"]))
    pin = resolve_pin(services, brand_or_setid, as_of)
    label, _ = ensure_label(services, pin.setid, pin.version)
    with services.session_factory.begin() as session:
        check = session.get(Check, check_id)
        if check is not None:
            check.label_id = label.id
    _record(
        services,
        check_id,
        attempt,
        type="step",
        node="resolve_label",
        status="done",
        detail=f"{brand_or_setid} as of {as_of}: {pin.setid} v{pin.version}",
    )
    return label.id


def _ensure_label(services: Services, check_id: uuid.UUID, label_id: int, attempt: Attempt) -> bool:
    """True when the label is fetched. Fetches it here if nobody else is doing it."""
    with services.session_factory() as session:
        status = session.scalar(select(Label.status).where(Label.id == label_id))
    if status is IngestStatus.QUEUED or status is IngestStatus.PROCESSING:
        _record(services, check_id, attempt, type="step", node="fetch_label", status="start")
        fetch_label(services, label_id, attempt)
        with services.session_factory() as session:
            status = session.scalar(select(Label.status).where(Label.id == label_id))
        if status is IngestStatus.READY:
            _record(services, check_id, attempt, type="step", node="fetch_label", status="done")
    if status is IngestStatus.FAILED:
        with services.session_factory() as session:
            error = session.scalar(select(Label.error).where(Label.id == label_id)) or {}
        raise PermanentError(
            str(error.get("code") or "label_failed"), str(error.get("message") or "Label fetch failed.")
        )
    return status is IngestStatus.READY


def _wait_for_inputs(services: Services, check_id: uuid.UUID, attempt: Attempt) -> Outcome:
    with services.session_factory.begin() as session:
        check = session.get(Check, check_id)
        if check is None:
            return Outcome.SKIPPED
        check.dependency_waits += 1
        waits = check.dependency_waits
    if waits > services.settings.dependency_max_waits:
        failure = PermanentError("inputs_timeout", "The piece or label was still being prepared after the wait limit.")
        return _settle_check_failure(services, check_id, failure, attempt)
    if waits == 1:
        _record(
            services,
            check_id,
            attempt,
            type="status",
            status="waiting",
            detail="Waiting for another worker to finish preparing the piece or label.",
        )
    return Outcome.WAITING


def _settle_check_failure(
    services: Services, check_id: uuid.UUID, failure: TransientError | PermanentError, attempt: Attempt
) -> Outcome:
    """Queue the check again and raise (retry due), or mark it failed. Records the event either way."""
    retry = should_retry(failure, attempt)
    with services.session_factory.begin() as session:
        check = session.get(Check, check_id)
        if check is None:
            return Outcome.SKIPPED
        if retry:
            check.status = RunStatus.QUEUED
            event = services.events.add(
                session,
                check_id,
                type="retry",
                status=RunStatus.QUEUED.value,
                detail=f"{str(failure)[:_MAX_DETAIL]} Retrying (attempt {attempt.number + 1} of {attempt.maximum}).",
                attempt=attempt.number,
            )
        else:
            final = final_error(failure, attempt)
            check.status = RunStatus.FAILED
            check.error = error_doc(final.code, final.message)
            check.finished_at = utcnow()
            event = services.events.add(
                session,
                check_id,
                type="status",
                status=RunStatus.FAILED.value,
                detail=final.message[:_MAX_DETAIL],
                attempt=attempt.number,
            )
        view = EventView.of(event)
    services.events.announce(check_id, view)
    if retry:
        raise failure
    logger.warning("check %s failed", check_id, extra={"error": str(failure)})
    return Outcome.DONE


def _validated_report(document: dict[str, Any]) -> ReportOut:
    try:
        return ReportOut.model_validate(document)
    except ValidationError as exc:
        raise PermanentError(
            "report_contract_mismatch", f"The pipeline returned a report the v1 API cannot serve: {exc}"
        ) from exc


def run_check(services: Services, check_id: uuid.UUID, attempt: Attempt) -> Outcome:
    """Prepare the inputs, run the pipeline, and save the report, claims and findings."""
    with held_lock(services.redis, lock_key("check", str(check_id)), services.settings.lock_ttl_seconds) as acquired:
        if not acquired:
            logger.info("check %s is held by another worker; skipping this delivery", check_id)
            return Outcome.SKIPPED
        return _run_check(services, check_id, attempt)


def _run_check(services: Services, check_id: uuid.UUID, attempt: Attempt) -> Outcome:
    with services.session_factory() as session:
        check = session.get(Check, check_id)
        if check is None or check.status.terminal:
            return Outcome.SKIPPED
        piece_id, label_id, label_request, mode = check.piece_id, check.label_id, check.label_request, check.mode

    try:
        piece_ready = _ensure_piece(services, check_id, piece_id, attempt)
        if label_id is None:
            label_id = _pin_label(services, check_id, label_request, attempt)
        label_ready = _ensure_label(services, check_id, label_id, attempt)
    except Exception as exc:
        return _settle_check_failure(services, check_id, as_failure(exc), attempt)
    if not (piece_ready and label_ready):
        return _wait_for_inputs(services, check_id, attempt)

    with services.session_factory.begin() as session:
        check = session.get(Check, check_id)
        if check is None or check.status.terminal:
            return Outcome.SKIPPED
        check.status = RunStatus.RUNNING
        check.attempts += 1
        check.started_at = check.started_at or utcnow()
        started = services.events.add(
            session,
            check_id,
            type="status",
            status=RunStatus.RUNNING.value,
            detail=f"Attempt {attempt.number} of {attempt.maximum}, {mode.value} mode.",
            attempt=attempt.number,
        )
        started_view = EventView.of(started)
        piece_doc = piece_document(session, piece_id)
        label_doc = label_document(session, label_id)
    services.events.announce(check_id, started_view)

    def on_event(event: dict[str, Any]) -> None:
        _record(
            services,
            check_id,
            attempt,
            type=str(event.get("type") or "step")[:16],
            node=str(event["node"])[:64] if event.get("node") else None,
            status=str(event["status"])[:16] if event.get("status") else None,
            detail=event.get("detail"),
        )

    try:
        document = services.pipeline.run_check(
            piece_doc,
            label_doc,
            mode=mode.value,
            max_llm_calls=services.settings.max_llm_calls,
            on_event=on_event,
            before_model_call=services.acquire_model_call,
        )
        report = _validated_report(document)
    except Exception as exc:
        return _settle_check_failure(services, check_id, as_failure(exc), attempt)

    with services.session_factory.begin() as session:
        check = session.get(Check, check_id)
        if check is None:
            return Outcome.SKIPPED
        save_report(session, check, report, document)
        check.status = RunStatus.SUCCEEDED
        check.error = None
        check.finished_at = utcnow()
        summary = report.summary
        finished = services.events.add(
            session,
            check_id,
            type="status",
            status=RunStatus.SUCCEEDED.value,
            detail=(
                f"{len(report.claims)} claims: {summary.must_fix} must fix, "
                f"{summary.review} to review, {summary.pass_} pass."
            ),
            attempt=attempt.number,
        )
        finished_view = EventView.of(finished)
    services.events.announce(check_id, finished_view)
    return Outcome.DONE


# Maintenance


@dataclass(frozen=True)
class Drift:
    setid: str
    in_use_version: int
    latest_version: int


def check_label_drift(services: Services, today: date) -> list[Drift]:
    """Record labels in use by checks that DailyMed has since replaced with a newer version."""
    with services.session_factory() as session:
        in_use = session.execute(
            select(Label.setid, func.max(Label.version))
            .join(Check, Check.label_id == Label.id)
            .group_by(Label.setid)
            .order_by(Label.setid)
        ).all()

    found: list[Drift] = []
    unreachable: list[str] = []
    for setid, version in in_use:
        try:
            latest = services.pipeline.resolve_label(setid, today).version
        except Exception as exc:
            if isinstance(exc, TransientError) or is_transient(exc):
                unreachable.append(setid)
            else:
                logger.warning("drift check failed for %s", setid, exc_info=True)
            continue
        if latest <= version:
            continue
        try:
            with services.session_factory.begin() as session:
                session.add(LabelDrift(setid=setid, in_use_version=version, latest_version=latest))
        except IntegrityError:
            continue  # recorded on an earlier night
        logger.warning(
            "label drift: %s v%s is in use, DailyMed has v%s",
            setid,
            version,
            latest,
            extra={"setid": setid, "in_use_version": version, "latest_version": latest},
        )
        found.append(Drift(setid=setid, in_use_version=version, latest_version=latest))
    if unreachable:
        # Retry the whole sweep later; drift already recorded is not recorded twice.
        raise TransientError(f"DailyMed unreachable for {len(unreachable)} labels: {', '.join(unreachable[:5])}")
    return found


def requeue_stalled(services: Services, now: datetime) -> dict[str, int]:
    """Enqueue work again that has sat queued too long, for example because enqueueing failed.

    A row is saved before its job is enqueued; if the broker was down at that moment the
    row would wait forever. Jobs are idempotent, so enqueueing one twice is harmless.
    """
    cutoff = now - timedelta(seconds=services.settings.stalled_after_seconds)
    found: dict[str, list[Any]] = {}
    with services.session_factory.begin() as session:
        for name, model in (("pieces", Piece), ("labels", Label), ("checks", Check), ("vault_pushes", VaultPush)):
            status = IngestStatus.QUEUED if model in (Piece, Label) else RunStatus.QUEUED
            ids = list(
                session.scalars(
                    select(model.id).where(model.status == status, model.updated_at < cutoff).limit(500)
                ).all()
            )
            if ids:
                session.execute(
                    update(model)
                    .where(model.id.in_(ids))
                    .values(updated_at=now)
                    .execution_options(synchronize_session=False)
                )
            found[name] = ids
    dispatch = services.dispatcher
    for piece_id in found["pieces"]:
        dispatch.ingest_piece(piece_id)
    for label_id in found["labels"]:
        dispatch.resolve_label(label_id)
    for check_id in found["checks"]:
        dispatch.run_check(check_id)
    for push_id in found["vault_pushes"]:
        dispatch.push_vault(push_id)
    counts = {name: len(ids) for name, ids in found.items()}
    if any(counts.values()):
        logger.warning("requeued stalled work", extra=counts)
    return counts
