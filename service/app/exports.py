"""Exporting a check to Veeva Vault PromoMats as annotations.

A push creates two documents in Vault (the piece, and the label it was checked
against), uploads their viewable renditions, creates an ``anchor__sys`` on the label
for each linked passage, then ``document_link__sys`` and ``note__sys`` annotations on
the piece that point at those anchors.

Each step is saved on the ``vault_pushes`` row as soon as Vault confirms it, and
annotation batches are saved one at a time, so a retry resumes where the last attempt
stopped instead of creating duplicate documents. One gap remains: if Vault creates a
batch but the response is lost in transit, the retry creates that batch again, because
the batch API has no idempotency key.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from service.app.catalog import label_document, piece_document
from service.app.checks import error_info, get_check
from service.app.errors import Conflict, PermanentError, TransientError
from service.app.jobs import Attempt, Outcome, as_failure, error_doc, final_error, should_retry
from service.app.locks import held_lock, lock_key
from service.app.models import Check, Label, Piece, RunStatus, VaultPush, utcnow
from service.app.runtime import Services
from service.app.schemas import VaultPayloadOut, VaultPushOut
from service.app.vault import AnnotationResult, VaultDocument, chunked

PLACEHOLDER_PIECE_VERSION = "PIECE_DOCUMENT_VERSION_ID"
PLACEHOLDER_LABEL_VERSION = "LABEL_DOCUMENT_VERSION_ID"


def _succeeded_label_id(check: Check) -> int:
    """The label id of a check that has a report; 409 for checks still queued, running or failed."""
    if check.status is not RunStatus.SUCCEEDED or check.report is None or check.label_id is None:
        raise Conflict(f"Check {check.id} has not succeeded yet.", code="check_not_finished")
    return check.label_id


def request_push(services: Services, check_id: uuid.UUID) -> tuple[VaultPush, bool]:
    """Queue a push of the check to the configured Vault, unless one is queued, running or done."""
    with services.session_factory() as session:
        _succeeded_label_id(get_check(session, check_id))
    target = services.settings.vault_base_url
    existing = _active_push(services, check_id, target)
    if existing is not None:
        return existing, False
    push = VaultPush(check_id=check_id, target=target, status=RunStatus.QUEUED)
    try:
        with services.session_factory.begin() as session:
            session.add(push)
    except IntegrityError:
        winner = _active_push(services, check_id, target)
        if winner is None:
            raise
        return winner, False
    services.dispatcher.push_vault(push.id)
    return push, True


def _active_push(services: Services, check_id: uuid.UUID, target: str) -> VaultPush | None:
    with services.session_factory() as session:
        return session.scalar(
            select(VaultPush).where(
                VaultPush.check_id == check_id, VaultPush.target == target, VaultPush.status != RunStatus.FAILED
            )
        )


def latest_push(session: Session, check_id: uuid.UUID) -> VaultPush | None:
    return session.scalar(
        select(VaultPush).where(VaultPush.check_id == check_id).order_by(VaultPush.created_at.desc()).limit(1)
    )


def push_view(push: VaultPush) -> VaultPushOut:
    return VaultPushOut(
        push_id=push.id,
        check_id=push.check_id,
        status=push.status,
        target=push.target,
        attempts=push.attempts,
        piece_document_version_id=push.piece_document_version_id,
        label_document_version_id=push.label_document_version_id,
        anchors_created=len(push.anchor_ids or {}),
        annotations_created=len(push.annotation_ids or []),
        annotation_ids=list(push.annotation_ids or []),
        created_at=push.created_at,
        finished_at=push.finished_at,
        error=error_info(push.error),
    )


def preview_payload(
    services: Services,
    check_id: uuid.UUID,
    *,
    piece_doc_version_id: str | None,
    label_doc_version_id: str | None,
) -> VaultPayloadOut:
    """The annotation batches for a check. Without explicit version ids, uses the last successful push's."""
    with services.session_factory() as session:
        check = get_check(session, check_id)
        label_id = _succeeded_label_id(check)
        pushed = session.scalar(
            select(VaultPush)
            .where(VaultPush.check_id == check_id, VaultPush.status == RunStatus.SUCCEEDED)
            .order_by(VaultPush.finished_at.desc())
            .limit(1)
        )
        piece_vid = piece_doc_version_id or (pushed.piece_document_version_id if pushed else None)
        label_vid = label_doc_version_id or (pushed.label_document_version_id if pushed else None)
        piece_doc = piece_document(session, check.piece_id)
        label_doc = label_document(session, label_id)
        report = check.report or {}
    placeholders = piece_vid is None or label_vid is None
    payload = services.pipeline.build_vault_payload(
        report,
        piece_doc,
        label_doc,
        piece_doc_version_id=piece_vid or PLACEHOLDER_PIECE_VERSION,
        label_doc_version_id=label_vid or PLACEHOLDER_LABEL_VERSION,
    )
    return VaultPayloadOut(
        piece_doc_version_id=piece_vid or PLACEHOLDER_PIECE_VERSION,
        label_doc_version_id=label_vid or PLACEHOLDER_LABEL_VERSION,
        placeholders=placeholders,
        payload=payload.document,
    )


# The push job


@dataclass
class _PushState:
    report: dict[str, Any]
    piece_doc: dict[str, Any]
    label_doc: dict[str, Any]
    piece_id: str
    piece_storage_key: str
    piece_filename: str
    piece_media_type: str
    label_setid: str
    label_version: int
    label_brand: str
    piece_document: VaultDocument | None
    label_document: VaultDocument | None
    renditions_uploaded: bool
    anchor_ids: dict[str, str] = field(default_factory=dict)
    annotation_ids: list[str] = field(default_factory=list)


def _claim(services: Services, push_id: uuid.UUID) -> _PushState | None:
    with services.session_factory.begin() as session:
        push = session.get(VaultPush, push_id)
        if push is None or push.status.terminal:
            return None
        check = session.get(Check, push.check_id)
        if check is None or check.status is not RunStatus.SUCCEEDED or check.report is None or check.label_id is None:
            raise PermanentError("check_not_finished", "Only a succeeded check can be pushed.")
        piece = session.get(Piece, check.piece_id)
        label = session.get(Label, check.label_id)
        if piece is None or label is None:
            raise PermanentError("inputs_missing", "The check's piece or label no longer exists.")
        push.status = RunStatus.RUNNING
        push.attempts += 1
        push.started_at = push.started_at or utcnow()
        return _PushState(
            report=check.report,
            piece_doc=piece_document(session, piece.id),
            label_doc=label_document(session, label.id),
            piece_id=piece.id,
            piece_storage_key=piece.storage_key,
            piece_filename=piece.filename,
            piece_media_type=piece.media_type,
            label_setid=label.setid,
            label_version=label.version,
            label_brand=label.brand or label.setid,
            piece_document=(
                VaultDocument.from_version_id(push.piece_document_version_id)
                if push.piece_document_version_id
                else None
            ),
            label_document=(
                VaultDocument.from_version_id(push.label_document_version_id)
                if push.label_document_version_id
                else None
            ),
            renditions_uploaded=push.renditions_uploaded,
            anchor_ids=dict(push.anchor_ids or {}),
            annotation_ids=list(push.annotation_ids or []),
        )


def _save(services: Services, push_id: uuid.UUID, **values: Any) -> None:
    with services.session_factory.begin() as session:
        push = session.get(VaultPush, push_id)
        if push is None:
            raise PermanentError("push_missing", f"Vault push {push_id} no longer exists.")
        for name, value in values.items():
            setattr(push, name, value)


def _require_success(results: list[AnnotationResult], what: str) -> None:
    failed = [r for r in results if not r.ok or not r.id]
    if failed:
        raise PermanentError(
            "vault_annotation_rejected",
            f"Vault rejected {len(failed)} of {len(results)} {what} annotations: {failed[0].errors[:3]}",
        )


def push_vault(services: Services, push_id: uuid.UUID, attempt: Attempt) -> Outcome:
    with held_lock(services.redis, lock_key("vault-push", str(push_id)), services.settings.lock_ttl_seconds) as held:
        if not held:
            return Outcome.SKIPPED
        try:
            return _push(services, push_id)
        except Exception as exc:
            return _settle_push_failure(services, push_id, as_failure(exc), attempt)


def _push(services: Services, push_id: uuid.UUID) -> Outcome:
    state = _claim(services, push_id)
    if state is None:
        return Outcome.SKIPPED
    settings = services.settings
    piece_bytes = services.store.get(state.piece_storage_key)
    label_file = services.pipeline.label_rendition(state.label_doc)

    with services.vault_client() as vault:
        piece_document = state.piece_document
        if piece_document is None:
            piece_document = vault.create_document(
                file=piece_bytes,
                filename=state.piece_filename,
                media_type=state.piece_media_type,
                fields={**settings.vault_piece_fields, "name__v": f"{state.piece_filename} ({state.piece_id})"[:100]},
            )
            _save(
                services,
                push_id,
                piece_document_id=piece_document.id,
                piece_document_version_id=piece_document.version_id,
            )
        label_document = state.label_document
        if label_document is None:
            label_document = vault.create_document(
                file=label_file.data,
                filename=label_file.filename,
                media_type=label_file.media_type,
                fields={
                    **settings.vault_label_fields,
                    "name__v": f"{state.label_brand} label {state.label_setid} v{state.label_version}"[:100],
                },
            )
            _save(
                services,
                push_id,
                label_document_id=label_document.id,
                label_document_version_id=label_document.version_id,
            )
        if not state.renditions_uploaded:
            vault.add_rendition(
                piece_document, file=piece_bytes, filename=state.piece_filename, media_type=state.piece_media_type
            )
            vault.add_rendition(
                label_document, file=label_file.data, filename=label_file.filename, media_type=label_file.media_type
            )
            _save(services, push_id, renditions_uploaded=True)

        payload = services.pipeline.build_vault_payload(
            state.report,
            state.piece_doc,
            state.label_doc,
            piece_doc_version_id=piece_document.version_id,
            label_doc_version_id=label_document.version_id,
        )
        if len(payload.anchor_keys) != len(payload.label_annotations):
            raise PermanentError("vault_payload_invalid", "The payload has a different number of anchors and keys.")

        size = settings.vault_batch_size
        anchor_ids = dict(state.anchor_ids)
        for keys, batch in zip(
            chunked(payload.anchor_keys, size), chunked(payload.label_annotations, size), strict=True
        ):
            if all(key in anchor_ids for key in keys):
                continue  # created by an earlier attempt
            results = vault.create_annotation_batch(batch)
            anchor_ids.update({key: r.id for key, r in zip(keys, results, strict=True) if r.ok and r.id})
            _save(services, push_id, anchor_ids=dict(anchor_ids))
            _require_success(results, "anchor")

        links = services.pipeline.resolve_anchor_references(payload.piece_annotations, anchor_ids)
        annotation_ids = list(state.annotation_ids)
        for batch in chunked(links[len(annotation_ids) :], size):
            results = vault.create_annotation_batch(batch)
            annotation_ids.extend(r.id for r in results if r.ok and r.id)
            _save(services, push_id, annotation_ids=list(annotation_ids))
            _require_success(results, "piece")

    _save(services, push_id, status=RunStatus.SUCCEEDED, error=None, finished_at=utcnow())
    return Outcome.DONE


def _settle_push_failure(
    services: Services, push_id: uuid.UUID, failure: TransientError | PermanentError, attempt: Attempt
) -> Outcome:
    """Queue the push again and raise (retry due), or mark it failed."""
    retry = should_retry(failure, attempt)
    with services.session_factory.begin() as session:
        push = session.get(VaultPush, push_id)
        if push is None:
            return Outcome.SKIPPED
        if retry:
            push.status = RunStatus.QUEUED
            push.error = error_doc("retrying", str(failure))
        else:
            final = final_error(failure, attempt)
            push.status = RunStatus.FAILED
            push.error = error_doc(final.code, final.message)
            push.finished_at = utcnow()
    if retry:
        raise failure
    return Outcome.DONE
