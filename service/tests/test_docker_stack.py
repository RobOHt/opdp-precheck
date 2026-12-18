"""Tests against the docker compose stack: the migration on real Postgres, readiness, and MinIO.

They skip unless the stack is up (``docker compose -f service/docker-compose.yml up -d``). Point them
elsewhere with PRECHECK_STACK_URL, PRECHECK_STACK_DATABASE_URL and PRECHECK_STACK_S3_URL.
"""

from __future__ import annotations

import base64
import hashlib
import os
import uuid
from collections.abc import Iterator

import boto3
import httpx
import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from botocore.config import Config as BotoConfig
from botocore.exceptions import ClientError
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import OperationalError

from service.app.bootstrap import ALEMBIC_INI
from service.app.models import Base

pytestmark = pytest.mark.docker

STACK_URL = os.environ.get("PRECHECK_STACK_URL", "http://localhost:28080")
DATABASE_URL = os.environ.get(
    "PRECHECK_STACK_DATABASE_URL", "postgresql+psycopg://precheck:precheck@localhost:25432/precheck"
)
S3_URL = os.environ.get("PRECHECK_STACK_S3_URL", "http://localhost:29000")
S3_KEY = os.environ.get("PRECHECK_STACK_S3_KEY", "precheck")
S3_SECRET = os.environ.get("PRECHECK_STACK_S3_SECRET", "precheck-minio-secret")


@pytest.fixture(scope="module")
def admin_engine() -> Iterator[Engine]:
    engine = create_engine(DATABASE_URL, isolation_level="AUTOCOMMIT")
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except OperationalError:
        pytest.skip(f"Postgres from the compose stack is not reachable at {DATABASE_URL}")
    yield engine
    engine.dispose()


@pytest.fixture
def scratch_database(admin_engine: Engine) -> Iterator[str]:
    """A throwaway database, so the migration runs from nothing without touching the stack's data."""
    name = f"precheck_migration_{uuid.uuid4().hex[:8]}"
    with admin_engine.connect() as connection:
        connection.execute(text(f'CREATE DATABASE "{name}"'))
    url = admin_engine.url.set(database=name).render_as_string(hide_password=False)
    try:
        yield url
    finally:
        with admin_engine.connect() as connection:
            connection.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))


def test_the_migration_builds_exactly_the_models(scratch_database: str) -> None:
    engine = create_engine(scratch_database)
    config = Config(str(ALEMBIC_INI))
    config.attributes["configure_logging"] = False
    try:
        with engine.begin() as connection:
            config.attributes["connection"] = connection
            command.upgrade(config, "head")
        with engine.connect() as connection:
            differences = compare_metadata(
                MigrationContext.configure(connection, opts={"compare_type": True}), Base.metadata
            )
            extension = connection.scalar(text("SELECT extname FROM pg_extension WHERE extname = 'vector'"))
            hnsw = connection.scalar(
                text("SELECT indexdef FROM pg_indexes WHERE indexname = 'ix_label_passages_embedding_hnsw'")
            )
        assert differences == []
        assert extension == "vector"
        assert hnsw is not None and "hnsw" in hnsw and "vector_cosine_ops" in hnsw

        with engine.begin() as connection:
            config.attributes["connection"] = connection
            command.downgrade(config, "base")
        with engine.connect() as connection:
            remaining = connection.scalar(
                text("SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public'")
            )
        assert remaining == 1  # only alembic_version
    finally:
        engine.dispose()


def _is_precheck_api(url: str) -> bool:
    try:
        health = httpx.get(f"{url}/healthz", timeout=10)
    except httpx.TransportError:
        return False
    if health.status_code != 200 or not health.headers.get("content-type", "").startswith("application/json"):
        return False
    return bool(health.json().get("status") == "ok" and "version" in health.json())


def test_the_stack_is_ready() -> None:
    if not _is_precheck_api(STACK_URL):
        pytest.skip(f"the precheck API is not running at {STACK_URL}")
    response = httpx.get(f"{STACK_URL}/readyz", timeout=10)
    assert response.status_code == 200, response.text
    assert all(check["ok"] for check in response.json()["checks"].values())


def test_minio_rejects_an_upload_whose_checksum_does_not_match() -> None:
    client = boto3.client(
        "s3",
        endpoint_url=S3_URL,
        aws_access_key_id=S3_KEY,
        aws_secret_access_key=S3_SECRET,
        region_name="us-east-1",
        config=BotoConfig(
            s3={"addressing_style": "path"}, retries={"max_attempts": 1}, request_checksum_calculation="when_required"
        ),
    )
    try:
        client.list_buckets()
    except Exception:
        pytest.skip(f"MinIO is not reachable at {S3_URL}")
    wrong = base64.b64encode(hashlib.sha256(b"other bytes").digest()).decode()
    with pytest.raises(ClientError) as raised:
        client.put_object(
            Bucket="opdp-precheck",
            Key=f"checksum-probe/{uuid.uuid4().hex}",
            Body=b"these bytes",
            ChecksumAlgorithm="SHA256",
            ChecksumSHA256=wrong,
        )
    assert raised.value.response["Error"]["Code"] in {"BadDigest", "XAmzContentChecksumMismatch", "InvalidDigest"}
