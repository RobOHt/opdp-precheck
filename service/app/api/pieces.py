"""Uploading promotional pieces and reading them back."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, File, Path, Response, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from service.app.api.deps import ServicesDep, SessionDep, WriteRateLimit, error_responses
from service.app.catalog import clean_filename, sniff_media_type, store_piece
from service.app.checks import error_info
from service.app.errors import BadRequest, Conflict, NotFound, PayloadTooLarge, UnsupportedMediaType
from service.app.models import IngestStatus, Piece
from service.app.schemas import PageOut, PagesOut, PieceOut

router = APIRouter(prefix="/v1/pieces", tags=["pieces"])

PieceIdPath = Annotated[str, Path(pattern=r"^[0-9a-f]{16}$", description="The piece id returned by the upload.")]


def piece_view(piece: Piece) -> PieceOut:
    return PieceOut(
        piece_id=piece.id,
        status=piece.status,
        pages=piece.page_count,
        filename=piece.filename,
        media_type=piece.media_type,
        size_bytes=piece.size_bytes,
        sha256=piece.sha256,
        created_at=piece.created_at,
        ingested_at=piece.ingested_at,
        error=error_info(piece.error),
    )


@router.post(
    "",
    status_code=201,
    summary="Upload a promotional piece",
    response_description="A new piece (201). Ingestion runs in the background.",
    responses={
        200: {"model": PieceOut, "description": "These exact bytes were uploaded before; the existing piece."},
        **error_responses(400, 413, 415, 422, 429, 503),
    },
    dependencies=[WriteRateLimit],
)
def upload_piece(
    response: Response,
    services: ServicesDep,
    file: Annotated[UploadFile, File(description="The piece as a PDF, PNG or JPEG file.")],
) -> PieceOut:
    """Store the file under its content hash and queue ingestion (text layer, OCR fallback, page images).

    Idempotent by content: uploading the same bytes again returns the existing piece with 200.
    Uploading bytes whose ingestion failed queues them again.
    """
    limit = services.settings.max_upload_bytes
    data = file.file.read(limit + 1)
    if len(data) > limit:
        raise PayloadTooLarge(f"The file is larger than {limit} bytes.")
    if not data:
        raise BadRequest("The file is empty.", code="empty_file")
    media_type = sniff_media_type(data)
    if media_type is None:
        raise UnsupportedMediaType("Upload a PDF, PNG or JPEG file.")
    stored = store_piece(services, data, filename=clean_filename(file.filename), media_type=media_type)
    response.status_code = 201 if stored.created else 200
    response.headers["Location"] = f"/v1/pieces/{stored.piece.id}"
    return piece_view(stored.piece)


@router.get("/{piece_id}", summary="Get a piece", responses=error_responses(404, 422))
def get_piece(piece_id: PieceIdPath, session: SessionDep) -> PieceOut:
    piece = session.get(Piece, piece_id)
    if piece is None:
        raise NotFound(f"Piece {piece_id} was not found.", code="piece_not_found")
    return piece_view(piece)


@router.get(
    "/{piece_id}/pages",
    summary="List a piece's pages with image URLs",
    responses=error_responses(404, 409, 422),
)
def get_pages(piece_id: PieceIdPath, services: ServicesDep, session: SessionDep) -> PagesOut:
    """Page sizes, text source and a presigned GET URL for each rendered page image."""
    piece = session.scalar(select(Piece).where(Piece.id == piece_id).options(selectinload(Piece.pages)))
    if piece is None:
        raise NotFound(f"Piece {piece_id} was not found.", code="piece_not_found")
    if piece.status is not IngestStatus.READY:
        raise Conflict(f"Piece {piece_id} is {piece.status.value}, not ready.", code="piece_not_ready")
    ttl = services.settings.presigned_url_ttl_seconds
    return PagesOut(
        piece_id=piece.id,
        expires_in_seconds=ttl,
        pages=[
            PageOut(
                index=page.index,
                width=page.width,
                height=page.height,
                source=page.source,
                image_url=services.store.presigned_get_url(page.image_key, expires_in=ttl) if page.image_key else None,
            )
            for page in piece.pages
        ],
    )
