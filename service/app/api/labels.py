"""Pinning FDA labels (DailyMed SPL) to the version in force on a date."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Path, Response
from sqlalchemy import select

from service.app.api.deps import ServicesDep, SessionDep, WriteRateLimit, error_responses
from service.app.catalog import request_label_fetch, resolve_pin
from service.app.checks import error_info
from service.app.errors import NotFound, TransientError, UpstreamUnavailable
from service.app.models import IngestStatus, Label, LabelDrift
from service.app.pipeline import LabelNotFound
from service.app.schemas import LabelDriftOut, LabelOut, LabelResolveIn

router = APIRouter(prefix="/v1/labels", tags=["labels"])


def label_view(label: Label) -> LabelOut:
    return LabelOut(
        setid=label.setid,
        version=label.version,
        status=label.status,
        title=label.title,
        brand=label.brand,
        effective_date=label.effective_date,
        published_date=label.published_date,
        passages=label.passage_count,
        error=error_info(label.error),
    )


@router.post(
    "/resolve",
    summary="Pin a label version",
    response_description="The pinned version, ready (200) or being fetched (202).",
    responses={
        202: {"model": LabelOut, "description": "Pinned; the fetch is queued."},
        **error_responses(404, 422, 429, 503),
    },
    dependencies=[WriteRateLimit],
)
def resolve_label(body: LabelResolveIn, response: Response, services: ServicesDep) -> LabelOut:
    """Find the DailyMed version in force on ``as_of`` for a brand or setid, and queue its fetch if it is new.

    Resolutions are cached in Redis, so repeating a request does not call DailyMed again.
    """
    try:
        pin = resolve_pin(services, body.brand_or_setid, body.as_of)
    except LabelNotFound as exc:
        raise NotFound(exc.message, code="label_not_found") from exc
    except TransientError as exc:
        raise UpstreamUnavailable("DailyMed is not answering. Retry shortly.", headers={"Retry-After": "30"}) from exc
    label = request_label_fetch(services, pin.setid, pin.version)
    response.status_code = 200 if label.status is IngestStatus.READY else 202
    return label_view(label)


@router.get("/drift", summary="Labels in use that DailyMed has replaced")
def list_drift(session: SessionDep) -> list[LabelDriftOut]:
    """Newer DailyMed versions of labels that checks use, as found by the nightly drift job."""
    rows = session.scalars(select(LabelDrift).order_by(LabelDrift.detected_at.desc()).limit(500)).all()
    return [
        LabelDriftOut(
            setid=row.setid,
            in_use_version=row.in_use_version,
            latest_version=row.latest_version,
            detected_at=row.detected_at,
        )
        for row in rows
    ]


@router.get("/{setid}/versions/{version}", summary="Get a pinned label version", responses=error_responses(404, 422))
def get_label(
    setid: Annotated[str, Path(max_length=64)],
    version: Annotated[int, Path(ge=1)],
    session: SessionDep,
) -> LabelOut:
    label = session.scalar(select(Label).where(Label.setid == setid, Label.version == version))
    if label is None:
        raise NotFound(f"Label {setid} v{version} has not been resolved.", code="label_not_found")
    return label_view(label)
