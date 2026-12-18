"""Running checks, following their progress, and exporting them to Vault."""

from __future__ import annotations

import uuid
from typing import Annotated

import anyio
from fastapi import APIRouter, Header, Query, Response
from sse_starlette import EventSourceResponse

from service.app.api.deps import AsyncRedisDep, ServicesDep, SessionDep, WriteRateLimit, error_responses
from service.app.checks import check_view, create_check, get_check, validate_idempotency_key
from service.app.errors import Conflict, NotFound
from service.app.events import load_events, stream_check_events
from service.app.exports import latest_push, preview_payload, push_view, request_push
from service.app.models import RunStatus
from service.app.schemas import CheckAccepted, CheckCreate, CheckOut, ReportOut, VaultPayloadOut, VaultPushOut

router = APIRouter(prefix="/v1/checks", tags=["checks"])

IdempotencyKey = Annotated[
    str | None,
    Header(
        alias="Idempotency-Key",
        description=(
            "Optional, 1 to 255 visible ASCII characters. Repeating a request with the same key and body "
            "returns the original check (200); the same key with a different body is rejected (409)."
        ),
    ),
]


@router.post(
    "",
    status_code=202,
    summary="Start a check",
    response_description="The check is queued (202).",
    responses={
        200: {"model": CheckAccepted, "description": "Replay: this Idempotency-Key and body were seen before."},
        **error_responses(400, 404, 409, 422, 429, 503),
    },
    dependencies=[WriteRateLimit],
)
def start_check(
    body: CheckCreate, response: Response, services: ServicesDep, idempotency_key: IdempotencyKey = None
) -> CheckAccepted:
    """Queue a check of a piece against a pinned label.

    Give the label as ``{"setid", "version"}``, or as ``{"brand" or "setid", "as_of"}`` to use the
    version in force on that date. Follow progress with ``GET /v1/checks/{id}/events``.
    """
    created = create_check(services, body, idempotency_key=validate_idempotency_key(idempotency_key))
    response.status_code = 202 if created.created else 200
    response.headers["Location"] = f"/v1/checks/{created.check.id}"
    return CheckAccepted(check_id=created.check.id, status=created.check.status)


@router.get("/{check_id}", summary="Get a check's status and progress", responses=error_responses(404, 422))
def read_check(check_id: uuid.UUID, session: SessionDep) -> CheckOut:
    """Status, every progress event so far, timings, the summary once done, and the error if it failed."""
    return check_view(session, check_id)


@router.get(
    "/{check_id}/events",
    summary="Stream a check's progress (Server-Sent Events)",
    response_class=EventSourceResponse,
    responses={
        200: {
            "content": {"text/event-stream": {}},
            "description": (
                "One event per progress step (`event:` is status, step or retry; `id:` is the sequence number; "
                "`data:` is the event as JSON). The stream ends after the check succeeds or fails."
            ),
        },
        204: {"description": "The check has finished and the client has seen every event; stop reconnecting."},
        **error_responses(404, 422),
    },
)
async def stream_events(
    check_id: uuid.UUID,
    services: ServicesDep,
    redis: AsyncRedisDep,
    last_event_id: Annotated[int | None, Header(alias="Last-Event-ID", ge=0)] = None,
    after: Annotated[int, Query(ge=0, description="Resume after this sequence number.")] = 0,
) -> Response:
    """Replays stored events after ``Last-Event-ID`` (or ``after``), then follows new ones live."""
    after_seq = last_event_id if last_event_id is not None else after
    status, pending = await anyio.to_thread.run_sync(load_events, services.session_factory, check_id, after_seq)
    if status is None:
        raise NotFound(f"Check {check_id} was not found.", code="check_not_found")
    if status.terminal and not pending:
        # 204 tells an EventSource not to reconnect: there is nothing more to send.
        return Response(status_code=204)
    return EventSourceResponse(
        stream_check_events(
            check_id,
            after_seq=after_seq,
            session_factory=services.session_factory,
            redis=redis,
            poll_seconds=services.settings.sse_poll_seconds,
        ),
        ping=services.settings.sse_ping_seconds,
    )


@router.get(
    "/{check_id}/report",
    summary="Get a check's report",
    response_model_by_alias=True,
    responses=error_responses(404, 409, 422),
)
def read_report(check_id: uuid.UUID, session: SessionDep) -> ReportOut:
    """Every claim located on the page, linked to label evidence, with verdicts and piece level findings."""
    check = get_check(session, check_id)
    if check.status is RunStatus.FAILED:
        raise Conflict(f"Check {check_id} failed, so it has no report.", code="check_failed")
    if check.status is not RunStatus.SUCCEEDED or check.report is None:
        raise Conflict(f"Check {check_id} is {check.status.value}; the report is not ready.", code="report_not_ready")
    return ReportOut.model_validate(check.report)


@router.get(
    "/{check_id}/vault-payload",
    summary="Preview the Vault annotation batches",
    responses=error_responses(404, 409, 422),
)
def read_vault_payload(
    check_id: uuid.UUID,
    services: ServicesDep,
    piece_doc_version_id: Annotated[
        str | None, Query(max_length=64, description="Vault document version id of the piece, e.g. 101_0_1.")
    ] = None,
    label_doc_version_id: Annotated[
        str | None, Query(max_length=64, description="Vault document version id of the label.")
    ] = None,
) -> VaultPayloadOut:
    """The ``anchor__sys``, ``document_link__sys`` and ``note__sys`` annotations a push would create.

    Without version ids, uses those of the last successful push, or placeholders if there was none.
    """
    return preview_payload(
        services, check_id, piece_doc_version_id=piece_doc_version_id, label_doc_version_id=label_doc_version_id
    )


@router.post(
    "/{check_id}/vault-push",
    status_code=202,
    summary="Push a check to Vault",
    responses={
        200: {"model": VaultPushOut, "description": "A push of this check to this Vault already exists."},
        **error_responses(404, 409, 422, 429),
    },
    dependencies=[WriteRateLimit],
)
def start_vault_push(check_id: uuid.UUID, response: Response, services: ServicesDep) -> VaultPushOut:
    """Queue a push of the piece, the label and the annotations to the configured Vault.

    One push per check and Vault: while one is queued or running, or after it succeeded, this returns it (200).
    After a failed push, this starts a new one.
    """
    push, created = request_push(services, check_id)
    response.status_code = 202 if created else 200
    return push_view(push)


@router.get(
    "/{check_id}/vault-push",
    summary="Get the latest Vault push of a check",
    responses=error_responses(404, 422),
)
def read_vault_push(check_id: uuid.UUID, session: SessionDep) -> VaultPushOut:
    """Status, created Vault document versions and annotation ids of the most recent push."""
    get_check(session, check_id)
    push = latest_push(session, check_id)
    if push is None:
        raise NotFound(f"Check {check_id} has not been pushed to Vault.", code="push_not_found")
    return push_view(push)
