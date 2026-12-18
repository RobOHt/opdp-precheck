"""Wiring: the clients that request handlers and jobs share, built once per process."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Protocol

import httpx
from redis import Redis
from sqlalchemy.orm import Session, sessionmaker

from service.app.db import create_db_engine, create_session_factory
from service.app.errors import PermanentError
from service.app.events import EventRecorder
from service.app.pipeline import Pipeline, PrecheckPipeline
from service.app.ratelimit import TokenBucket
from service.app.settings import Settings
from service.app.storage import ObjectStore
from service.app.vault import VaultClient

LLM_BUCKET_KEY = "precheck:ratelimit:llm"


class Dispatcher(Protocol):
    """Puts jobs on the queue. Implemented with Celery in :mod:`service.app.worker`."""

    def ingest_piece(self, piece_id: str) -> None: ...

    def resolve_label(self, label_id: int) -> None: ...

    def run_check(self, check_id: uuid.UUID, *, countdown: float | None = None) -> None: ...

    def push_vault(self, push_id: uuid.UUID) -> None: ...


@dataclass
class Services:
    settings: Settings
    session_factory: sessionmaker[Session]
    redis: Redis
    store: ObjectStore
    pipeline: Pipeline
    dispatcher: Dispatcher
    vault_http: httpx.Client | None = None
    """HTTP client for Vault calls. None means each push opens its own."""
    events: EventRecorder = field(init=False)

    def __post_init__(self) -> None:
        self.events = EventRecorder(self.session_factory, self.redis)

    def llm_bucket(self) -> TokenBucket:
        """The model call budget shared by every worker."""
        return TokenBucket(
            self.redis,
            LLM_BUCKET_KEY,
            capacity=self.settings.llm_burst,
            refill_per_second=self.settings.llm_calls_per_minute / 60.0,
        )

    def acquire_model_call(self) -> None:
        self.llm_bucket().acquire(max_wait=self.settings.llm_rate_limit_max_wait_seconds)

    def vault_client(self) -> VaultClient:
        settings = self.settings
        if settings.vault_password is None:
            raise PermanentError("vault_not_configured", "Set PRECHECK_VAULT_PASSWORD to push to Vault.")
        return VaultClient(
            settings.vault_base_url,
            username=settings.vault_username,
            password=settings.vault_password.get_secret_value(),
            api_version=settings.vault_api_version,
            http=self.vault_http,
            timeout=settings.vault_timeout_seconds,
            batch_size=settings.vault_batch_size,
            max_attempts=settings.vault_max_attempts,
            max_backoff=settings.vault_max_backoff_seconds,
        )


def build_services(settings: Settings, *, dispatcher: Dispatcher) -> Services:
    engine = create_db_engine(
        settings.database_url, pool_size=settings.database_pool_size, max_overflow=settings.database_max_overflow
    )
    return Services(
        settings=settings,
        session_factory=create_session_factory(engine),
        redis=Redis.from_url(settings.redis_url, socket_timeout=5, socket_connect_timeout=5, health_check_interval=30),
        store=ObjectStore.from_settings(settings),
        pipeline=PrecheckPipeline(settings),
        dispatcher=dispatcher,
    )
