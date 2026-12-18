"""Fixtures: SQLite, fakeredis, moto S3, Celery in eager mode and the fake pipeline.

Every test gets a fresh database file, Redis server and bucket. Celery runs tasks inline
(``task_always_eager``), so a request that enqueues work returns after the work is done.
"""

from __future__ import annotations

import hashlib
import uuid
from collections.abc import Iterator
from typing import Any

import fakeredis
import pytest
from celery import Celery
from celery.signals import task_failure
from fastapi import FastAPI
from fastapi.testclient import TestClient
from moto import mock_aws
from sqlalchemy import Engine

from service.app.db import create_db_engine, create_session_factory
from service.app.main import create_app
from service.app.models import Base
from service.app.runtime import Services
from service.app.settings import Settings
from service.app.storage import ObjectStore
from service.app.worker import CeleryDispatcher, celery_app, use_services
from service.tests.fakes import FAKE_BRAND, FakePipeline


@pytest.fixture(scope="session")
def aws() -> Iterator[None]:
    """One moto S3 for the whole run (starting it costs seconds); each test gets its own bucket."""
    with mock_aws():
        yield


@pytest.fixture
def settings(tmp_path: Any) -> Settings:
    return Settings(
        environment="test",
        database_url=f"sqlite:///{(tmp_path / 'service.db').as_posix()}",
        redis_url="redis://fake:6379/0",
        s3_bucket=f"precheck-test-{uuid.uuid4().hex[:12]}",
        s3_region="us-east-1",
        s3_access_key_id="testing",
        s3_secret_access_key="testing",
        s3_public_endpoint_url="http://localhost:19000",
        vault_base_url="https://vault.test",
        vault_password="mock-password",
        mount_mock_vault=False,
        log_format="text",
        max_upload_bytes=64 * 1024,
        sse_poll_seconds=0.2,
        sse_ping_seconds=1,
        dependency_wait_seconds=1,
        dependency_max_waits=3,
    )


@pytest.fixture
def engine(settings: Settings) -> Iterator[Engine]:
    engine = create_db_engine(settings.database_url)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def redis_server() -> fakeredis.FakeServer:
    return fakeredis.FakeServer()


@pytest.fixture
def redis(redis_server: fakeredis.FakeServer) -> fakeredis.FakeRedis:
    return fakeredis.FakeRedis(server=redis_server)


@pytest.fixture
def async_redis(redis_server: fakeredis.FakeServer) -> fakeredis.FakeAsyncRedis:
    return fakeredis.FakeAsyncRedis(server=redis_server)


@pytest.fixture
def store(settings: Settings, aws: None) -> ObjectStore:
    store = ObjectStore.from_settings(settings)
    store.ensure_bucket()
    return store


@pytest.fixture
def eager_celery() -> Iterator[Celery]:
    """Run tasks inline. Retries run inline too, which needs ``task_eager_propagates`` off;
    a task that fails unexpectedly still fails the test through the ``task_failure`` signal."""
    conf = celery_app.conf
    previous = (conf.task_always_eager, conf.task_eager_propagates)
    conf.task_always_eager = True
    conf.task_eager_propagates = False
    failures: list[tuple[str, BaseException]] = []

    def record_failure(sender: Any = None, exception: BaseException | None = None, **_: Any) -> None:
        failures.append((getattr(sender, "name", "?"), exception or RuntimeError("unknown")))

    task_failure.connect(record_failure, weak=False)
    try:
        yield celery_app
    finally:
        task_failure.disconnect(record_failure)
        conf.task_always_eager, conf.task_eager_propagates = previous
    assert not failures, f"tasks failed unexpectedly: {failures}"


@pytest.fixture
def pipeline() -> FakePipeline:
    return FakePipeline()


@pytest.fixture
def services(
    settings: Settings,
    engine: Engine,
    redis: fakeredis.FakeRedis,
    store: ObjectStore,
    pipeline: FakePipeline,
    eager_celery: Celery,
) -> Iterator[Services]:
    services = Services(
        settings=settings,
        session_factory=create_session_factory(engine),
        redis=redis,
        store=store,
        pipeline=pipeline,
        dispatcher=CeleryDispatcher(),
    )
    use_services(services)
    yield services
    use_services(None)


@pytest.fixture
def app(services: Services, async_redis: fakeredis.FakeAsyncRedis) -> FastAPI:
    return create_app(services, async_redis=async_redis)


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as client:
        yield client


def fake_pdf(seed: str = "piece") -> bytes:
    """Bytes that pass the PDF sniff; the fake pipeline never parses them."""
    return b"%PDF-1.7\n% " + seed.encode() + b"\n%%EOF\n"


def piece_id_of(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def upload(client: TestClient, data: bytes, filename: str = "piece.pdf") -> Any:
    return client.post("/v1/pieces", files={"file": (filename, data, "application/pdf")})


def check_body(piece_id: str, **overrides: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "piece_id": piece_id,
        "label": {"brand": FAKE_BRAND, "as_of": "2026-04-22"},
        "mode": "rules",
    }
    body.update(overrides)
    return body
