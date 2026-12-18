"""Postgres schema (SQLAlchemy 2.0 ORM).

JSON columns are JSONB on Postgres and JSON on SQLite; the passage embedding is a
pgvector ``vector`` on Postgres and JSON on SQLite, so the same models serve the
migration and the SQLite unit tests.

The finished ``Report`` is kept whole on the check (``checks.report``) because it
is the artifact the API serves. Its claims and findings are also written as rows
so they can be queried across checks (for example, every ``must_fix`` finding in
the last week by category).
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    DateTime,
    Dialect,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.types import TypeDecorator

#: Dimension of label passage embeddings. Changing it needs a migration.
EMBEDDING_DIMENSIONS = 384

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


def utcnow() -> datetime:
    return datetime.now(UTC)


class UTCDateTime(TypeDecorator[datetime]):
    """Timezone aware UTC timestamps on every backend (SQLite returns them naive)."""

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("timestamps must be timezone aware")
        return value.astimezone(UTC)

    def process_result_value(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


JSONDocument = JSON().with_variant(JSONB(), "postgresql")
Embedding = Vector(EMBEDDING_DIMENSIONS).with_variant(JSON(), "sqlite")
BigId = BigInteger().with_variant(Integer(), "sqlite")


class IngestStatus(StrEnum):
    """Lifecycle of inputs prepared in the background (pieces and labels)."""

    QUEUED = "queued"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class RunStatus(StrEnum):
    """Lifecycle of work a client asked for (checks and Vault pushes)."""

    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"

    @property
    def terminal(self) -> bool:
        return self in (RunStatus.SUCCEEDED, RunStatus.FAILED)


class CheckMode(StrEnum):
    RULES = "rules"
    LLM = "llm"


def _enum(enum_cls: type[StrEnum], name: str) -> Enum:
    return Enum(
        enum_cls,
        name=name,
        native_enum=False,
        create_constraint=True,
        length=16,
        values_callable=lambda members: [member.value for member in members],
        validate_strings=True,
    )


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utcnow, onupdate=utcnow)


class Label(TimestampMixin, Base):
    """A DailyMed SPL label pinned to one version."""

    __tablename__ = "labels"
    __table_args__ = (UniqueConstraint("setid", "version"),)

    id: Mapped[int] = mapped_column(BigId, primary_key=True)
    setid: Mapped[str] = mapped_column(String(64))
    version: Mapped[int] = mapped_column(Integer)
    status: Mapped[IngestStatus] = mapped_column(_enum(IngestStatus, "label_status"), default=IngestStatus.QUEUED)
    title: Mapped[str | None] = mapped_column(Text)
    brand: Mapped[str | None] = mapped_column(String(255))
    generic: Mapped[str | None] = mapped_column(String(255))
    effective_date: Mapped[str | None] = mapped_column(String(8))
    published_date: Mapped[str | None] = mapped_column(String(10))
    source_url: Mapped[str | None] = mapped_column(Text)
    sections: Mapped[list[dict[str, Any]] | None] = mapped_column(JSONDocument)
    passage_count: Mapped[int] = mapped_column(Integer, default=0)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    error: Mapped[dict[str, Any] | None] = mapped_column(JSONDocument)
    fetched_at: Mapped[datetime | None] = mapped_column(UTCDateTime())

    passages: Mapped[list[LabelPassage]] = relationship(
        back_populates="label", order_by="LabelPassage.position", cascade="all, delete-orphan"
    )

    @property
    def ref(self) -> str:
        return f"{self.setid}:v{self.version}"


class LabelPassage(Base):
    """One passage of a label, in document order, with an optional embedding for vector search."""

    __tablename__ = "label_passages"
    __table_args__ = (
        UniqueConstraint("label_id", "passage_id"),
        Index(
            "ix_label_passages_embedding_hnsw",
            "embedding",
            postgresql_using="hnsw",
            postgresql_with={"m": 16, "ef_construction": 64},
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )

    id: Mapped[int] = mapped_column(BigId, primary_key=True)
    label_id: Mapped[int] = mapped_column(ForeignKey("labels.id", ondelete="CASCADE"), index=True)
    passage_id: Mapped[str] = mapped_column(String(255))
    section_id: Mapped[str] = mapped_column(String(255))
    kind: Mapped[str] = mapped_column(String(16))
    ordinal: Mapped[int] = mapped_column(Integer)
    position: Mapped[int] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)
    embedding: Mapped[list[float] | None] = mapped_column(Embedding)

    label: Mapped[Label] = relationship(back_populates="passages")


class Piece(TimestampMixin, Base):
    """An uploaded promotional piece. Identified by its content hash, so uploads are idempotent."""

    __tablename__ = "pieces"

    #: precheck's Piece.id: the first 16 hex characters of the sha256 of the file.
    id: Mapped[str] = mapped_column(String(16), primary_key=True)
    sha256: Mapped[str] = mapped_column(String(64), unique=True)
    filename: Mapped[str] = mapped_column(String(255))
    media_type: Mapped[str] = mapped_column(String(127))
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    storage_key: Mapped[str] = mapped_column(String(255))
    status: Mapped[IngestStatus] = mapped_column(_enum(IngestStatus, "piece_status"), default=IngestStatus.QUEUED)
    page_count: Mapped[int | None] = mapped_column(Integer)
    text: Mapped[str | None] = mapped_column(Text)
    blocks: Mapped[list[dict[str, Any]] | None] = mapped_column(JSONDocument)
    block_spans: Mapped[list[list[Any]] | None] = mapped_column(JSONDocument)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    error: Mapped[dict[str, Any] | None] = mapped_column(JSONDocument)
    ingested_at: Mapped[datetime | None] = mapped_column(UTCDateTime())

    pages: Mapped[list[Page]] = relationship(
        back_populates="piece", order_by="Page.index", cascade="all, delete-orphan"
    )


class Page(Base):
    __tablename__ = "pages"
    __table_args__ = (UniqueConstraint("piece_id", "page_index"),)

    id: Mapped[int] = mapped_column(BigId, primary_key=True)
    piece_id: Mapped[str] = mapped_column(ForeignKey("pieces.id", ondelete="CASCADE"), index=True)
    index: Mapped[int] = mapped_column("page_index", Integer)
    width: Mapped[float] = mapped_column(Float)
    height: Mapped[float] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(16))
    image_key: Mapped[str | None] = mapped_column(String(255))

    piece: Mapped[Piece] = relationship(back_populates="pages")


class Check(TimestampMixin, Base):
    """One run of the pipeline over a piece and a pinned label."""

    __tablename__ = "checks"
    __table_args__ = (Index("ix_checks_status_updated_at", "status", "updated_at"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid(), primary_key=True, default=uuid.uuid4)
    idempotency_key: Mapped[str | None] = mapped_column(String(255), unique=True)
    request_hash: Mapped[str] = mapped_column(String(64))
    piece_id: Mapped[str] = mapped_column(ForeignKey("pieces.id"), index=True)
    label_id: Mapped[int | None] = mapped_column(ForeignKey("labels.id"), index=True)
    label_request: Mapped[dict[str, Any]] = mapped_column(JSONDocument)
    mode: Mapped[CheckMode] = mapped_column(_enum(CheckMode, "check_mode"))
    status: Mapped[RunStatus] = mapped_column(_enum(RunStatus, "check_status"), default=RunStatus.QUEUED)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    dependency_waits: Mapped[int] = mapped_column(Integer, default=0)
    event_seq: Mapped[int] = mapped_column(Integer, default=0)
    error: Mapped[dict[str, Any] | None] = mapped_column(JSONDocument)
    report: Mapped[dict[str, Any] | None] = mapped_column(JSONDocument)
    summary: Mapped[dict[str, Any] | None] = mapped_column(JSONDocument)
    pipeline_version: Mapped[str | None] = mapped_column(String(64))
    provider: Mapped[str | None] = mapped_column(String(64))
    model: Mapped[str | None] = mapped_column(String(128))
    llm_calls: Mapped[int | None] = mapped_column(Integer)
    cost_usd: Mapped[float | None] = mapped_column(Float)
    pipeline_ms: Mapped[int | None] = mapped_column(Integer)
    started_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    finished_at: Mapped[datetime | None] = mapped_column(UTCDateTime())

    piece: Mapped[Piece] = relationship()
    label: Mapped[Label | None] = relationship()


class CheckEvent(Base):
    """Progress of a check, in order. The SSE stream replays these, so a reconnecting client misses nothing."""

    __tablename__ = "check_events"
    __table_args__ = (UniqueConstraint("check_id", "seq"),)

    id: Mapped[int] = mapped_column(BigId, primary_key=True)
    check_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("checks.id", ondelete="CASCADE"))
    seq: Mapped[int] = mapped_column(Integer)
    type: Mapped[str] = mapped_column(String(16))
    node: Mapped[str | None] = mapped_column(String(64))
    status: Mapped[str | None] = mapped_column(String(16))
    detail: Mapped[str | None] = mapped_column(Text)
    attempt: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utcnow)


class Claim(Base):
    __tablename__ = "claims"
    __table_args__ = (UniqueConstraint("check_id", "claim_key"),)

    id: Mapped[int] = mapped_column(BigId, primary_key=True)
    check_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("checks.id", ondelete="CASCADE"))
    claim_key: Mapped[str] = mapped_column(String(16))
    text: Mapped[str] = mapped_column(Text)
    start_offset: Mapped[int] = mapped_column(Integer)
    end_offset: Mapped[int] = mapped_column(Integer)
    page: Mapped[int | None] = mapped_column(Integer)
    bbox: Mapped[list[float] | None] = mapped_column(JSONDocument)
    kind: Mapped[str] = mapped_column(String(32))


class Finding(Base):
    __tablename__ = "findings"
    __table_args__ = (
        UniqueConstraint("check_id", "finding_key"),
        Index("ix_findings_check_id_severity", "check_id", "severity"),
    )

    id: Mapped[int] = mapped_column(BigId, primary_key=True)
    check_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("checks.id", ondelete="CASCADE"))
    finding_key: Mapped[str] = mapped_column(String(16))
    claim_key: Mapped[str | None] = mapped_column(String(16))
    verdict: Mapped[str] = mapped_column(String(32))
    severity: Mapped[str] = mapped_column(String(16))
    categories: Mapped[list[str]] = mapped_column(JSONDocument)
    message: Mapped[str] = mapped_column(Text)
    measurements: Mapped[list[dict[str, Any]]] = mapped_column(JSONDocument)
    evidence: Mapped[list[dict[str, Any]]] = mapped_column(JSONDocument)
    omitted: Mapped[list[str]] = mapped_column(JSONDocument)
    suggestion: Mapped[str | None] = mapped_column(Text)


class VaultPush(TimestampMixin, Base):
    """Export of a check to a Vault. Each step is saved as it completes, so a retry resumes instead of repeating."""

    __tablename__ = "vault_pushes"
    __table_args__ = (
        # At most one push per check and Vault that is queued, running or done; failed pushes may be retried.
        Index(
            "uq_vault_pushes_active",
            "check_id",
            "target",
            unique=True,
            postgresql_where=text("status <> 'failed'"),
            sqlite_where=text("status <> 'failed'"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(), primary_key=True, default=uuid.uuid4)
    check_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("checks.id", ondelete="CASCADE"), index=True)
    target: Mapped[str] = mapped_column(String(512))
    status: Mapped[RunStatus] = mapped_column(_enum(RunStatus, "push_status"), default=RunStatus.QUEUED)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    piece_document_id: Mapped[str | None] = mapped_column(String(64))
    piece_document_version_id: Mapped[str | None] = mapped_column(String(64))
    label_document_id: Mapped[str | None] = mapped_column(String(64))
    label_document_version_id: Mapped[str | None] = mapped_column(String(64))
    renditions_uploaded: Mapped[bool] = mapped_column(Boolean, default=False)
    anchor_ids: Mapped[dict[str, str] | None] = mapped_column(JSONDocument)
    annotation_ids: Mapped[list[str] | None] = mapped_column(JSONDocument)
    error: Mapped[dict[str, Any] | None] = mapped_column(JSONDocument)
    started_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    finished_at: Mapped[datetime | None] = mapped_column(UTCDateTime())


class LabelDrift(Base):
    """A newer DailyMed version of a label that checks are using, found by the nightly drift job."""

    __tablename__ = "label_drift"
    __table_args__ = (UniqueConstraint("setid", "latest_version"),)

    id: Mapped[int] = mapped_column(BigId, primary_key=True)
    setid: Mapped[str] = mapped_column(String(64))
    in_use_version: Mapped[int] = mapped_column(Integer)
    latest_version: Mapped[int] = mapped_column(Integer)
    detected_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utcnow)
