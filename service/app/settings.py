"""Service configuration, read from ``PRECHECK_*`` environment variables.

Every value has a default that works for local development with ``docker compose``.
Secrets (database password, S3 keys, Vault password, model API keys) never have
defaults that would work in a real deployment; they come from the environment,
which in AWS is populated from Secrets Manager.
"""

from __future__ import annotations

from functools import lru_cache
from importlib import metadata
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _package_version() -> str:
    try:
        return metadata.version("opdp-precheck")
    except metadata.PackageNotFoundError:
        return "0+local"


class Settings(BaseSettings):
    """All runtime configuration for the API, the workers and beat."""

    model_config = SettingsConfigDict(env_prefix="PRECHECK_", extra="ignore", frozen=True)

    environment: Literal["local", "test", "production"] = "local"
    service_version: str = Field(default_factory=_package_version)
    log_level: str = "INFO"
    log_format: Literal["json", "text"] = "json"

    # Postgres (SQLite works for unit tests).
    database_url: str = "postgresql+psycopg://precheck:precheck@localhost:5432/precheck"
    database_pool_size: int = Field(default=5, ge=1)
    database_max_overflow: int = Field(default=5, ge=0)

    # Redis: cache, locks, rate limits and event pub/sub. Also the Celery broker unless broker_url is set.
    redis_url: str = "redis://localhost:6379/0"
    broker_url: str | None = None

    # S3 compatible object storage. Leave the endpoint unset to use AWS S3 with the default credential chain.
    s3_endpoint_url: str | None = None
    s3_public_endpoint_url: str | None = Field(
        default=None,
        description="Endpoint used to sign GET URLs handed to clients, when it differs from s3_endpoint_url.",
    )
    s3_region: str = "us-east-1"
    s3_bucket: str = "opdp-precheck"
    s3_access_key_id: SecretStr | None = None
    s3_secret_access_key: SecretStr | None = None
    s3_create_bucket: bool = Field(
        default=False, description="Create the bucket at bootstrap if it is missing (local MinIO only)."
    )
    presigned_url_ttl_seconds: int = Field(default=900, ge=60, le=7 * 24 * 3600)

    # Uploads.
    max_upload_bytes: int = Field(default=50 * 1024 * 1024, ge=1024)

    # Checks and model calls.
    max_llm_calls: int = Field(default=12, ge=0, le=100)
    llm_provider: Literal["anthropic", "claude_cli", "replay"] = Field(
        default="anthropic",
        description="anthropic needs ANTHROPIC_API_KEY. replay answers only from the recorded cache, never live.",
    )
    llm_model: str | None = None
    llm_cache_dir: str | None = Field(
        default=None,
        description="Replay cache directory. When set, live calls are answered from it first and recorded into it.",
    )
    llm_replay_strict: bool = False
    llm_calls_per_minute: float = Field(default=30.0, gt=0, description="Shared by every worker.")
    llm_burst: int = Field(default=5, ge=1)
    llm_rate_limit_max_wait_seconds: float = Field(
        default=60.0, gt=0, description="Longest a task waits for a model call token before it retries later."
    )

    # Per client rate limit on write endpoints.
    api_writes_per_minute: float = Field(default=120.0, gt=0)
    api_write_burst: int = Field(default=30, ge=1)

    # DailyMed, and the label resolution cache (brand or setid plus date to the pinned version).
    dailymed_timeout_seconds: float = Field(default=20.0, gt=0)
    dailymed_attempts: int = Field(default=3, ge=1, description="Attempts per DailyMed request, with backoff.")
    label_pin_cache_ttl_seconds: int = Field(default=24 * 3600, ge=0)

    # Background jobs.
    task_soft_time_limit_seconds: int = Field(default=540, ge=10)
    task_time_limit_seconds: int = Field(default=600, ge=15)
    task_max_retries: int = Field(default=5, ge=0)
    retry_backoff_seconds: int = Field(default=2, ge=1, description="Base of the exponential backoff.")
    retry_backoff_max_seconds: int = Field(default=300, ge=1)
    dependency_wait_seconds: int = Field(
        default=5, ge=1, description="Delay before a check looks again for a piece or label still being prepared."
    )
    dependency_max_waits: int = Field(default=60, ge=1)
    broker_visibility_timeout_seconds: int = Field(default=3600, ge=60)
    stalled_after_seconds: int = Field(
        default=900, ge=60, description="Queued work older than this is enqueued again by the sweeper."
    )
    label_drift_hour_utc: int = Field(default=7, ge=0, le=23)
    label_drift_minute: int = Field(default=0, ge=0, le=59)

    # Server-Sent Events.
    sse_poll_seconds: float = Field(default=2.0, gt=0)
    sse_ping_seconds: int = Field(default=15, ge=1)

    # Veeva Vault. The default targets the mock router mounted in this app.
    vault_base_url: str = "http://localhost:8000/mock-vault"
    vault_api_version: str = "v26.3"
    vault_username: str = Field(default="demo", description="The bundled mock Vault accepts demo / demo.")
    vault_password: SecretStr | None = None
    vault_timeout_seconds: float = Field(default=30.0, gt=0)
    vault_batch_size: int = Field(default=500, ge=1, le=500)
    vault_max_attempts: int = Field(default=5, ge=1)
    vault_max_backoff_seconds: float = Field(default=30.0, gt=0, description="Longest wait between Vault retries.")
    vault_piece_fields: dict[str, str] = Field(
        default_factory=lambda: {"type__v": "Promotional Piece", "lifecycle__v": "Promotional Piece"},
        description="Document fields for the piece; they must match the target vault's document types (JSON).",
    )
    vault_label_fields: dict[str, str] = Field(
        default_factory=lambda: {
            "type__v": "Reference",
            "subtype__v": "Prescribing Information",
            "lifecycle__v": "Reference Document",
        },
        description="Document fields for the label (JSON).",
    )
    mount_mock_vault: bool = True

    @property
    def celery_broker_url(self) -> str:
        return self.broker_url or self.redis_url

    @property
    def lock_ttl_seconds(self) -> int:
        """Idempotency locks outlive the hard time limit, so a lock never expires under a running task."""
        return self.task_time_limit_seconds + 60

    @model_validator(mode="after")
    def _check_limits(self) -> Settings:
        if self.task_soft_time_limit_seconds >= self.task_time_limit_seconds:
            raise ValueError("task_soft_time_limit_seconds must be lower than task_time_limit_seconds")
        if self.broker_visibility_timeout_seconds <= self.retry_backoff_max_seconds + self.task_time_limit_seconds:
            raise ValueError(
                "broker_visibility_timeout_seconds must exceed the longest retry delay plus the task time limit, "
                "or Redis redelivers tasks that are still waiting or running"
            )
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Process wide settings, read once from the environment."""
    return Settings()
