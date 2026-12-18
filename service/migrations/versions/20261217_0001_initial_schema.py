"""Initial schema: labels, passages (pgvector), pieces, pages, checks, events, claims, findings, Vault pushes.

Revision ID: 0001
Revises:
Create Date: 2026-12-17
"""

from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

EMBEDDING_DIMENSIONS = 384
INGEST_STATUSES = "('queued', 'processing', 'ready', 'failed')"
RUN_STATUSES = "('queued', 'running', 'succeeded', 'failed')"


def _timestamps() -> list[sa.Column[Any]]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    ]


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "labels",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("setid", sa.String(64), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("title", sa.Text()),
        sa.Column("brand", sa.String(255)),
        sa.Column("generic", sa.String(255)),
        sa.Column("effective_date", sa.String(8)),
        sa.Column("published_date", sa.String(10)),
        sa.Column("source_url", sa.Text()),
        sa.Column("sections", postgresql.JSONB()),
        sa.Column("passage_count", sa.Integer(), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("error", postgresql.JSONB()),
        sa.Column("fetched_at", sa.DateTime(timezone=True)),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_labels"),
        sa.UniqueConstraint("setid", "version", name="uq_labels_setid_version"),
        sa.CheckConstraint(f"status IN {INGEST_STATUSES}", name="ck_labels_label_status"),
    )

    op.create_table(
        "label_passages",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("label_id", sa.BigInteger(), nullable=False),
        sa.Column("passage_id", sa.String(255), nullable=False),
        sa.Column("section_id", sa.String(255), nullable=False),
        sa.Column("kind", sa.String(16), nullable=False),
        sa.Column("ordinal", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("embedding", Vector(EMBEDDING_DIMENSIONS)),
        sa.PrimaryKeyConstraint("id", name="pk_label_passages"),
        sa.ForeignKeyConstraint(
            ["label_id"], ["labels.id"], name="fk_label_passages_label_id_labels", ondelete="CASCADE"
        ),
        sa.UniqueConstraint("label_id", "passage_id", name="uq_label_passages_label_id_passage_id"),
    )
    op.create_index("ix_label_passages_label_id", "label_passages", ["label_id"])
    op.create_index(
        "ix_label_passages_embedding_hnsw",
        "label_passages",
        ["embedding"],
        postgresql_using="hnsw",
        postgresql_with={"m": 16, "ef_construction": 64},
        postgresql_ops={"embedding": "vector_cosine_ops"},
    )

    op.create_table(
        "pieces",
        sa.Column("id", sa.String(16), nullable=False),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("filename", sa.String(255), nullable=False),
        sa.Column("media_type", sa.String(127), nullable=False),
        sa.Column("size_bytes", sa.BigInteger(), nullable=False),
        sa.Column("storage_key", sa.String(255), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("page_count", sa.Integer()),
        sa.Column("text", sa.Text()),
        sa.Column("blocks", postgresql.JSONB()),
        sa.Column("block_spans", postgresql.JSONB()),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("error", postgresql.JSONB()),
        sa.Column("ingested_at", sa.DateTime(timezone=True)),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_pieces"),
        sa.UniqueConstraint("sha256", name="uq_pieces_sha256"),
        sa.CheckConstraint(f"status IN {INGEST_STATUSES}", name="ck_pieces_piece_status"),
    )

    op.create_table(
        "pages",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("piece_id", sa.String(16), nullable=False),
        sa.Column("page_index", sa.Integer(), nullable=False),
        sa.Column("width", sa.Float(), nullable=False),
        sa.Column("height", sa.Float(), nullable=False),
        sa.Column("source", sa.String(16), nullable=False),
        sa.Column("image_key", sa.String(255)),
        sa.PrimaryKeyConstraint("id", name="pk_pages"),
        sa.ForeignKeyConstraint(["piece_id"], ["pieces.id"], name="fk_pages_piece_id_pieces", ondelete="CASCADE"),
        sa.UniqueConstraint("piece_id", "page_index", name="uq_pages_piece_id_page_index"),
    )
    op.create_index("ix_pages_piece_id", "pages", ["piece_id"])

    op.create_table(
        "checks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("idempotency_key", sa.String(255)),
        sa.Column("request_hash", sa.String(64), nullable=False),
        sa.Column("piece_id", sa.String(16), nullable=False),
        sa.Column("label_id", sa.BigInteger()),
        sa.Column("label_request", postgresql.JSONB(), nullable=False),
        sa.Column("mode", sa.String(16), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("dependency_waits", sa.Integer(), nullable=False),
        sa.Column("event_seq", sa.Integer(), nullable=False),
        sa.Column("error", postgresql.JSONB()),
        sa.Column("report", postgresql.JSONB()),
        sa.Column("summary", postgresql.JSONB()),
        sa.Column("pipeline_version", sa.String(64)),
        sa.Column("provider", sa.String(64)),
        sa.Column("model", sa.String(128)),
        sa.Column("llm_calls", sa.Integer()),
        sa.Column("cost_usd", sa.Float()),
        sa.Column("pipeline_ms", sa.Integer()),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_checks"),
        sa.ForeignKeyConstraint(["piece_id"], ["pieces.id"], name="fk_checks_piece_id_pieces"),
        sa.ForeignKeyConstraint(["label_id"], ["labels.id"], name="fk_checks_label_id_labels"),
        sa.UniqueConstraint("idempotency_key", name="uq_checks_idempotency_key"),
        sa.CheckConstraint("mode IN ('rules', 'llm')", name="ck_checks_check_mode"),
        sa.CheckConstraint(f"status IN {RUN_STATUSES}", name="ck_checks_check_status"),
    )
    op.create_index("ix_checks_piece_id", "checks", ["piece_id"])
    op.create_index("ix_checks_label_id", "checks", ["label_id"])
    op.create_index("ix_checks_status_updated_at", "checks", ["status", "updated_at"])

    op.create_table(
        "check_events",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("check_id", sa.Uuid(), nullable=False),
        sa.Column("seq", sa.Integer(), nullable=False),
        sa.Column("type", sa.String(16), nullable=False),
        sa.Column("node", sa.String(64)),
        sa.Column("status", sa.String(16)),
        sa.Column("detail", sa.Text()),
        sa.Column("attempt", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_check_events"),
        sa.ForeignKeyConstraint(
            ["check_id"], ["checks.id"], name="fk_check_events_check_id_checks", ondelete="CASCADE"
        ),
        sa.UniqueConstraint("check_id", "seq", name="uq_check_events_check_id_seq"),
    )

    op.create_table(
        "claims",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("check_id", sa.Uuid(), nullable=False),
        sa.Column("claim_key", sa.String(16), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("start_offset", sa.Integer(), nullable=False),
        sa.Column("end_offset", sa.Integer(), nullable=False),
        sa.Column("page", sa.Integer()),
        sa.Column("bbox", postgresql.JSONB()),
        sa.Column("kind", sa.String(32), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_claims"),
        sa.ForeignKeyConstraint(["check_id"], ["checks.id"], name="fk_claims_check_id_checks", ondelete="CASCADE"),
        sa.UniqueConstraint("check_id", "claim_key", name="uq_claims_check_id_claim_key"),
    )

    op.create_table(
        "findings",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("check_id", sa.Uuid(), nullable=False),
        sa.Column("finding_key", sa.String(16), nullable=False),
        sa.Column("claim_key", sa.String(16)),
        sa.Column("verdict", sa.String(32), nullable=False),
        sa.Column("severity", sa.String(16), nullable=False),
        sa.Column("categories", postgresql.JSONB(), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("measurements", postgresql.JSONB(), nullable=False),
        sa.Column("evidence", postgresql.JSONB(), nullable=False),
        sa.Column("omitted", postgresql.JSONB(), nullable=False),
        sa.Column("suggestion", sa.Text()),
        sa.PrimaryKeyConstraint("id", name="pk_findings"),
        sa.ForeignKeyConstraint(["check_id"], ["checks.id"], name="fk_findings_check_id_checks", ondelete="CASCADE"),
        sa.UniqueConstraint("check_id", "finding_key", name="uq_findings_check_id_finding_key"),
    )
    op.create_index("ix_findings_check_id_severity", "findings", ["check_id", "severity"])

    op.create_table(
        "vault_pushes",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("check_id", sa.Uuid(), nullable=False),
        sa.Column("target", sa.String(512), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("piece_document_id", sa.String(64)),
        sa.Column("piece_document_version_id", sa.String(64)),
        sa.Column("label_document_id", sa.String(64)),
        sa.Column("label_document_version_id", sa.String(64)),
        sa.Column("renditions_uploaded", sa.Boolean(), nullable=False),
        sa.Column("anchor_ids", postgresql.JSONB()),
        sa.Column("annotation_ids", postgresql.JSONB()),
        sa.Column("error", postgresql.JSONB()),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id", name="pk_vault_pushes"),
        sa.ForeignKeyConstraint(
            ["check_id"], ["checks.id"], name="fk_vault_pushes_check_id_checks", ondelete="CASCADE"
        ),
        sa.CheckConstraint(f"status IN {RUN_STATUSES}", name="ck_vault_pushes_push_status"),
    )
    op.create_index("ix_vault_pushes_check_id", "vault_pushes", ["check_id"])
    op.create_index(
        "uq_vault_pushes_active",
        "vault_pushes",
        ["check_id", "target"],
        unique=True,
        postgresql_where=sa.text("status <> 'failed'"),
    )

    op.create_table(
        "label_drift",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("setid", sa.String(64), nullable=False),
        sa.Column("in_use_version", sa.Integer(), nullable=False),
        sa.Column("latest_version", sa.Integer(), nullable=False),
        sa.Column("detected_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_label_drift"),
        sa.UniqueConstraint("setid", "latest_version", name="uq_label_drift_setid_latest_version"),
    )


def downgrade() -> None:
    for table in (
        "label_drift",
        "vault_pushes",
        "findings",
        "claims",
        "check_events",
        "checks",
        "pages",
        "pieces",
        "label_passages",
        "labels",
    ):
        op.drop_table(table)
