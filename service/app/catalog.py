"""Pieces and labels: storing them, finding them, and rebuilding precheck documents from rows."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from datetime import date
from pathlib import PurePosixPath
from typing import Any, cast

from redis.exceptions import RedisError
from sqlalchemy import CursorResult, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from service.app.errors import Conflict
from service.app.models import IngestStatus, Label, LabelPassage, Piece
from service.app.pipeline import LabelPin
from service.app.runtime import Services
from service.app.storage import piece_key, sha256_hex

logger = logging.getLogger(__name__)


_MAGIC_NUMBERS = ((b"%PDF", "application/pdf"), (b"\x89PNG", "image/png"), (b"\xff\xd8\xff", "image/jpeg"))
SUPPORTED_MEDIA_TYPES = frozenset(media_type for _, media_type in _MAGIC_NUMBERS)


def sniff_media_type(data: bytes) -> str | None:
    """The media type from the file's own leading bytes (the client's Content-Type is not trusted).

    The same rule as precheck's loader, so the API rejects at upload what ingestion would reject later.
    """
    for magic, media_type in _MAGIC_NUMBERS:
        if data.startswith(magic):
            return media_type
    return None


def clean_filename(filename: str | None) -> str:
    name = PurePosixPath((filename or "").replace("\\", "/")).name.strip()
    return (name or "upload")[:255]


@dataclass(frozen=True)
class StoredPiece:
    piece: Piece
    created: bool


def store_piece(services: Services, data: bytes, *, filename: str, media_type: str) -> StoredPiece:
    """Save an upload once per content hash and queue its ingestion.

    The bytes go to object storage before the row is written, so a row never points at a
    missing object. Uploading bytes whose ingestion failed queues them again.
    """
    if media_type not in SUPPORTED_MEDIA_TYPES:
        raise ValueError(f"unsupported media type {media_type}")
    digest = sha256_hex(data)

    existing = _piece_by_hash(services, digest)
    if existing is not None:
        if existing.status is IngestStatus.FAILED and _requeue_failed(services, Piece, existing.id):
            existing.status = IngestStatus.QUEUED
            services.dispatcher.ingest_piece(existing.id)
        return StoredPiece(existing, created=False)

    key = piece_key(digest)
    services.store.put(key, data, content_type=media_type)
    piece = Piece(
        id=digest[:16],
        sha256=digest,
        filename=filename,
        media_type=media_type,
        size_bytes=len(data),
        storage_key=key,
        status=IngestStatus.QUEUED,
    )
    try:
        with services.session_factory.begin() as session:
            session.add(piece)
    except IntegrityError:
        # A concurrent upload of the same bytes won the race; return its row.
        winner = _piece_by_hash(services, digest)
        if winner is None:
            raise Conflict(
                "Another file already uses this piece id (the first 16 hex characters of its SHA-256).",
                code="piece_id_collision",
            ) from None
        return StoredPiece(winner, created=False)
    services.dispatcher.ingest_piece(piece.id)
    return StoredPiece(piece, created=True)


def _piece_by_hash(services: Services, digest: str) -> Piece | None:
    with services.session_factory() as session:
        return session.scalar(select(Piece).where(Piece.sha256 == digest))


def _requeue_failed(services: Services, model: type[Piece] | type[Label], row_id: object) -> bool:
    """Move a failed row back to queued. True only for the caller that made the change."""
    with services.session_factory.begin() as session:
        result = session.execute(
            update(model)
            .where(model.id == row_id, model.status == IngestStatus.FAILED)
            .values(status=IngestStatus.QUEUED)
            .execution_options(synchronize_session=False)
        )
        # An UPDATE returns a CursorResult, which carries the row count.
        return bool(cast(CursorResult[Any], result).rowcount)


def ensure_label(services: Services, setid: str, version: int) -> tuple[Label, bool]:
    """The label row for one version, created (queued for fetching) if it is new. Returns (label, created)."""
    with services.session_factory() as session:
        label = _label_by_version(session, setid, version)
    if label is not None:
        return label, False
    try:
        with services.session_factory.begin() as session:
            label = Label(setid=setid, version=version, status=IngestStatus.QUEUED)
            session.add(label)
        return label, True
    except IntegrityError:
        with services.session_factory() as session:
            winner = _label_by_version(session, setid, version)
        if winner is None:
            raise
        return winner, False


def _label_by_version(session: Session, setid: str, version: int) -> Label | None:
    return session.scalar(select(Label).where(Label.setid == setid, Label.version == version))


def request_label_fetch(services: Services, setid: str, version: int) -> Label:
    """Make sure a fetch is queued unless the label is ready or being fetched."""
    label, created = ensure_label(services, setid, version)
    if created:
        services.dispatcher.resolve_label(label.id)
    elif label.status is IngestStatus.FAILED and _requeue_failed(services, Label, label.id):
        label.status = IngestStatus.QUEUED
        services.dispatcher.resolve_label(label.id)
    return label


def _pin_cache_key(brand_or_setid: str, as_of: date) -> str:
    return f"precheck:label-pin:{brand_or_setid.strip().lower()}:{as_of.isoformat()}"


def resolve_pin(services: Services, brand_or_setid: str, as_of: date) -> LabelPin:
    """The label version in force on ``as_of``, cached in Redis (a pin for a date rarely changes)."""
    key = _pin_cache_key(brand_or_setid, as_of)
    ttl = services.settings.label_pin_cache_ttl_seconds
    if ttl:
        try:
            cached = services.redis.get(key)
        except RedisError:
            logger.warning("label pin cache unavailable", exc_info=True)
            cached = None
        if cached:
            value = json.loads(cached)
            return LabelPin(setid=value["setid"], version=int(value["version"]))
    pin = services.pipeline.resolve_label(brand_or_setid, as_of)
    if ttl:
        try:
            services.redis.set(key, json.dumps({"setid": pin.setid, "version": pin.version}), ex=ttl)
        except RedisError:
            logger.warning("could not cache label pin", exc_info=True)
    return pin


def piece_document(session: Session, piece_id: str) -> dict[str, Any]:
    """precheck ``Piece`` JSON for an ingested piece. Page images are object store keys."""
    piece = session.scalar(select(Piece).where(Piece.id == piece_id).options(selectinload(Piece.pages)))
    if piece is None:
        raise LookupError(piece_id)
    return {
        "id": piece.id,
        "filename": piece.filename,
        "media_type": piece.media_type,
        "pages": [
            {"index": p.index, "width": p.width, "height": p.height, "source": p.source, "image": p.image_key}
            for p in piece.pages
        ],
        "blocks": piece.blocks or [],
        "text": piece.text or "",
        "block_spans": piece.block_spans or [],
    }


def label_document(session: Session, label_id: int) -> dict[str, Any]:
    """precheck ``Label`` JSON for a fetched label, passages in document order."""
    label = session.get(Label, label_id)
    if label is None:
        raise LookupError(label_id)
    passages = session.scalars(
        select(LabelPassage).where(LabelPassage.label_id == label_id).order_by(LabelPassage.position)
    ).all()
    return {
        "setid": label.setid,
        "version": label.version,
        "effective_date": label.effective_date,
        "published_date": label.published_date,
        "title": label.title,
        "brand": label.brand,
        "generic": label.generic,
        "source_url": label.source_url,
        "sections": label.sections or [],
        "passages": [
            {"id": p.passage_id, "section_id": p.section_id, "kind": p.kind, "text": p.text, "ordinal": p.ordinal}
            for p in passages
        ],
    }
