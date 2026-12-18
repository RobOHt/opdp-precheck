"""Retries: only transient errors, exponential backoff with full jitter, and at least once delivery settings."""

from __future__ import annotations

import logging
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient
from redis.exceptions import ConnectionError as RedisConnectionError
from sqlalchemy.exc import OperationalError

from service.app.errors import PermanentError, TransientError
from service.app.jobs import as_failure
from service.app.pipeline import transient_in_chain
from service.app.settings import Settings
from service.app.storage import ObjectNotFound
from service.app.vault import VaultError, VaultUnavailable
from service.app.worker import (
    celery_app,
    ingest_piece_task,
    push_vault_task,
    resolve_label_task,
    run_check_task,
)
from service.tests.conftest import check_body, fake_pdf, upload
from service.tests.fakes import FakePipeline

JOB_TASKS = (ingest_piece_task, resolve_label_task, run_check_task, push_vault_task)


def _check(client: TestClient) -> dict[str, Any]:
    piece_id = upload(client, fake_pdf("retry")).json()["piece_id"]
    check_id = client.post("/v1/checks", json=check_body(piece_id)).json()["check_id"]
    return dict(client.get(f"/v1/checks/{check_id}").json())


def test_transient_errors_are_retried_until_the_check_succeeds(client: TestClient, pipeline: FakePipeline) -> None:
    pipeline.fail_next("run_check", TransientError("model overloaded"), httpx.ConnectError("connection refused"))

    check = _check(client)

    assert check["status"] == "succeeded"
    assert check["attempts"] == 3
    assert pipeline.calls["run_check"] == 3
    retries = [e for e in check["progress"] if e["type"] == "retry"]
    assert [e["attempt"] for e in retries] == [1, 2]
    assert retries[0]["detail"] == "model overloaded Retrying (attempt 2 of 6)."
    assert retries[1]["detail"].startswith("ConnectError: connection refused")
    running = [e for e in check["progress"] if e["status"] == "running"]
    assert [e["attempt"] for e in running] == [1, 2, 3]


def test_retries_stop_after_the_last_attempt(
    client: TestClient, pipeline: FakePipeline, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(run_check_task, "max_retries", 2)
    pipeline.fail_next("run_check", *(TransientError(f"timeout {n}") for n in range(3)))

    check = _check(client)

    assert check["status"] == "failed"
    assert check["error"]["code"] == "retries_exhausted"
    assert check["error"]["message"] == "Gave up after 3 attempts. Last error: timeout 2"
    assert pipeline.calls["run_check"] == 3


def test_a_transient_failure_while_preparing_inputs_is_retried(client: TestClient, pipeline: FakePipeline) -> None:
    pipeline.fail_next("load_label", httpx.ConnectTimeout("DailyMed timed out"))

    check = _check(client)

    assert check["status"] == "succeeded"
    assert pipeline.calls["load_label"] == 2
    assert [e["type"] for e in check["progress"]].count("retry") == 1


@pytest.mark.parametrize(
    ("pick", "expected"),
    [
        (lambda n: n - 1, [2, 4, 8]),  # the top of each jitter range: base 2 doubling each retry
        (lambda n: 0, [0, 0, 0]),  # full jitter reaches down to no delay
    ],
)
def test_backoff_is_exponential_with_full_jitter(
    client: TestClient,
    pipeline: FakePipeline,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    pick: Any,
    expected: list[int],
) -> None:
    monkeypatch.setattr("celery.utils.time.random.randrange", pick)
    pipeline.fail_next("run_check", *(TransientError("busy") for _ in range(3)))

    with caplog.at_level(logging.WARNING, logger="service.app.worker"):
        assert _check(client)["status"] == "succeeded"

    countdowns = [r.__dict__["countdown_s"] for r in caplog.records if r.name == "service.app.worker"]
    assert countdowns == expected


def test_tasks_retry_only_transient_errors_with_jittered_backoff() -> None:
    settings = Settings()
    for task in JOB_TASKS:
        assert task.autoretry_for == (TransientError,)
        assert task.retry_backoff == settings.retry_backoff_seconds
        assert task.retry_backoff_max == settings.retry_backoff_max_seconds
        assert task.retry_jitter is True
        assert task.acks_late is True
        assert task.reject_on_worker_lost is True


def test_celery_is_configured_for_at_least_once_delivery() -> None:
    conf = celery_app.conf
    assert conf.task_acks_late is True
    assert conf.task_reject_on_worker_lost is True
    assert conf.worker_prefetch_multiplier == 1
    assert conf.task_soft_time_limit < conf.task_time_limit
    visibility = conf.broker_transport_options["visibility_timeout"]
    assert visibility > conf.task_time_limit + Settings().retry_backoff_max_seconds
    assert conf.task_ignore_result is True
    assert conf.result_backend is None
    assert conf.task_routes["precheck.ingest_piece"] == {"queue": "ingest"}
    nightly = conf.beat_schedule["label-drift-nightly"]
    assert nightly["task"] == "precheck.check_label_drift"
    assert nightly["schedule"].hour == {Settings().label_drift_hour_utc}


def test_settings_refuse_a_visibility_timeout_that_would_redeliver_running_tasks() -> None:
    with pytest.raises(ValueError, match="broker_visibility_timeout_seconds"):
        Settings(broker_visibility_timeout_seconds=600)


def _status_error(status: int) -> httpx.HTTPStatusError:
    request = httpx.Request("GET", "https://dailymed.example")
    return httpx.HTTPStatusError("failed", request=request, response=httpx.Response(status, request=request))


@pytest.mark.parametrize(
    ("error", "kind", "code"),
    [
        (httpx.ConnectError("refused"), TransientError, None),
        (_status_error(503), TransientError, None),
        (_status_error(429), TransientError, None),
        (_status_error(404), PermanentError, "internal_error"),
        (RedisConnectionError("down"), TransientError, None),
        (OperationalError("SELECT 1", {}, Exception("server closed the connection")), TransientError, None),
        (VaultUnavailable("throttled", status_code=429), TransientError, None),
        (VaultError("bad annotation", error_type="INVALID_DATA"), PermanentError, "vault_rejected"),
        (ObjectNotFound("pieces/abc"), PermanentError, "object_missing"),
        (KeyError("report"), PermanentError, "internal_error"),
    ],
)
def test_failures_are_sorted_into_transient_and_permanent(
    error: Exception, kind: type[Exception], code: str | None
) -> None:
    failure = as_failure(error)
    assert isinstance(failure, kind)
    if code is not None:
        assert isinstance(failure, PermanentError) and failure.code == code


def test_a_wrapped_network_error_counts_as_transient() -> None:
    try:
        try:
            raise httpx.ConnectError("DailyMed unreachable")
        except httpx.ConnectError as exc:
            raise RuntimeError("DailyMed request failed") from exc
    except RuntimeError as wrapped:
        assert transient_in_chain(wrapped)
    assert not transient_in_chain(RuntimeError("no label version was published before 2020-01-01"))
