"""Celery: configuration, tasks, the dispatcher the API uses, and the beat schedule.

Delivery is at least once: tasks are acknowledged after they finish (``acks_late``) and
requeued if the worker process dies (``reject_on_worker_lost``). Each worker holds one
unacknowledged message at a time (prefetch 1), so a slow OCR job never holds back
others. Jobs are idempotent (see :mod:`service.app.jobs`), which is what makes this safe.

Only :class:`~service.app.errors.TransientError` is retried, with exponential backoff
and full jitter (``retry_backoff``, ``retry_jitter``). Results are written to Postgres
by the jobs themselves; the Celery result backend is disabled.

Run a worker with ``celery -A service.app.worker worker`` and beat with
``celery -A service.app.worker beat``.
"""

from __future__ import annotations

import logging
import threading
import uuid
from contextvars import Token
from datetime import UTC, date, datetime
from typing import Any

from celery import Celery, Task
from celery.schedules import crontab
from celery.signals import (
    before_task_publish,
    setup_logging,
    task_postrun,
    task_prerun,
    task_retry,
    worker_process_init,
)
from kombu.exceptions import OperationalError as KombuOperationalError
from redis.exceptions import RedisError

from service.app import exports, jobs
from service.app.errors import TransientError
from service.app.observability import configure_logging, request_id_var, task_id_var
from service.app.runtime import Services, build_services
from service.app.settings import Settings, get_settings

logger = logging.getLogger(__name__)


celery_app = Celery("opdp_precheck")


def configure_celery(app: Celery, settings: Settings) -> None:
    app.conf.update(
        broker_url=settings.celery_broker_url,
        broker_connection_retry_on_startup=True,
        # Redis redelivers an unacknowledged message after this long; it must exceed any retry delay
        # plus the hard time limit, or a task waiting or running would be delivered twice.
        broker_transport_options={"visibility_timeout": settings.broker_visibility_timeout_seconds},
        result_backend=None,
        task_ignore_result=True,
        task_serializer="json",
        accept_content=["json"],
        task_acks_late=True,
        task_reject_on_worker_lost=True,
        worker_prefetch_multiplier=1,
        task_soft_time_limit=settings.task_soft_time_limit_seconds,
        task_time_limit=settings.task_time_limit_seconds,
        worker_max_tasks_per_child=200,
        worker_hijack_root_logger=False,
        task_default_queue="checks",
        task_routes={
            "precheck.ingest_piece": {"queue": "ingest"},
            "precheck.resolve_label": {"queue": "labels"},
            "precheck.run_check": {"queue": "checks"},
            "precheck.push_vault": {"queue": "vault"},
            "precheck.check_label_drift": {"queue": "maintenance"},
            "precheck.requeue_stalled": {"queue": "maintenance"},
        },
        timezone="UTC",
        enable_utc=True,
        beat_schedule={
            "label-drift-nightly": {
                "task": "precheck.check_label_drift",
                "schedule": crontab(hour=settings.label_drift_hour_utc, minute=settings.label_drift_minute),
            },
            "requeue-stalled": {"task": "precheck.requeue_stalled", "schedule": 300.0},
        },
    )


_settings = get_settings()
configure_celery(celery_app, _settings)


# The clients jobs use, built lazily once per worker process (after the fork).

_services: Services | None = None
_services_lock = threading.Lock()


def services() -> Services:
    global _services
    if _services is None:
        with _services_lock:
            if _services is None:
                _services = build_services(get_settings(), dispatcher=CeleryDispatcher())
    return _services


def use_services(value: Services | None) -> None:
    """Install the clients jobs use. Tests call it so that tasks running inline share the test's clients."""
    global _services
    _services = value


class JobTask(Task):  # type: ignore[misc]  # Celery's Task is untyped
    """Base for every task: retry transient errors only, with exponential backoff and full jitter."""

    autoretry_for = (TransientError,)
    retry_backoff = _settings.retry_backoff_seconds
    retry_backoff_max = _settings.retry_backoff_max_seconds
    retry_jitter = True
    max_retries = _settings.task_max_retries
    acks_late = True
    reject_on_worker_lost = True
    ignore_result = True

    def attempt(self) -> jobs.Attempt:
        return jobs.Attempt(number=self.request.retries + 1, maximum=self.max_retries + 1)


@celery_app.task(bind=True, base=JobTask, name="precheck.ingest_piece")
def ingest_piece_task(self: JobTask, piece_id: str) -> str:
    return jobs.ingest_piece(services(), piece_id, self.attempt()).value


@celery_app.task(bind=True, base=JobTask, name="precheck.resolve_label")
def resolve_label_task(self: JobTask, label_id: int) -> str:
    return jobs.fetch_label(services(), label_id, self.attempt()).value


@celery_app.task(bind=True, base=JobTask, name="precheck.run_check")
def run_check_task(self: JobTask, check_id: str) -> str:
    deps = services()
    outcome = jobs.run_check(deps, uuid.UUID(check_id), self.attempt())
    if outcome is jobs.Outcome.WAITING:
        # A fresh message, not a retry: waiting for an input does not use up the error retry budget.
        deps.dispatcher.run_check(uuid.UUID(check_id), countdown=deps.settings.dependency_wait_seconds)
    return outcome.value


@celery_app.task(bind=True, base=JobTask, name="precheck.push_vault")
def push_vault_task(self: JobTask, push_id: str) -> str:
    return exports.push_vault(services(), uuid.UUID(push_id), self.attempt()).value


@celery_app.task(bind=True, base=JobTask, name="precheck.check_label_drift")
def check_label_drift_task(self: JobTask) -> int:
    return len(jobs.check_label_drift(services(), date.today()))


@celery_app.task(bind=True, base=JobTask, name="precheck.requeue_stalled")
def requeue_stalled_task(self: JobTask) -> dict[str, int]:
    return jobs.requeue_stalled(services(), datetime.now(UTC))


class CeleryDispatcher:
    """Enqueues jobs. The row is saved first, so a failed enqueue is logged, not raised:
    the API still answers, and the stalled work sweeper enqueues the job again later."""

    def ingest_piece(self, piece_id: str) -> None:
        self._send(ingest_piece_task, piece_id)

    def resolve_label(self, label_id: int) -> None:
        self._send(resolve_label_task, label_id)

    def run_check(self, check_id: uuid.UUID, *, countdown: float | None = None) -> None:
        self._send(run_check_task, str(check_id), countdown=countdown)

    def push_vault(self, push_id: uuid.UUID) -> None:
        self._send(push_vault_task, str(push_id))

    @staticmethod
    def _send(task: Task, *args: Any, countdown: float | None = None) -> None:
        try:
            task.apply_async(args=args, countdown=countdown)
        except (KombuOperationalError, RedisError, OSError):
            logger.error("could not enqueue %s; the sweeper will retry it", task.name, exc_info=True)


# Logging and request ids across the API and the workers.


@setup_logging.connect
def _configure_worker_logging(**_: Any) -> None:
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_format)


@worker_process_init.connect
def _reset_after_fork(**_: Any) -> None:
    # Connections must not be shared with the parent process.
    use_services(None)


@task_retry.connect
def _log_retry(sender: Task | None = None, request: Any = None, reason: Any = None, **_: Any) -> None:
    # reason is the celery.exceptions.Retry; .when is the countdown the backoff chose, .exc the cause.
    logger.warning(
        "%s will retry: %s",
        getattr(sender, "name", "task"),
        getattr(reason, "exc", reason),
        extra={"retries": getattr(request, "retries", None), "countdown_s": getattr(reason, "when", None)},
    )


@before_task_publish.connect
def _attach_request_id(headers: dict[str, Any] | None = None, **_: Any) -> None:
    request_id = request_id_var.get()
    if headers is not None and request_id:
        headers.setdefault("request_id", request_id)


_context_tokens: dict[str, tuple[Token[str | None], Token[str | None]]] = {}


@task_prerun.connect
def _bind_task_context(task_id: str | None = None, task: Task | None = None, **_: Any) -> None:
    if task_id is None or task is None:
        return
    request_id = getattr(task.request, "request_id", None) or request_id_var.get()
    _context_tokens[task_id] = (request_id_var.set(request_id), task_id_var.set(task_id))


@task_postrun.connect
def _unbind_task_context(task_id: str | None = None, **_: Any) -> None:
    tokens = _context_tokens.pop(task_id or "", None)
    if tokens is not None:
        request_token, task_token = tokens
        task_id_var.reset(task_token)
        request_id_var.reset(request_token)
