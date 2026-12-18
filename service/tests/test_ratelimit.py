"""Token bucket rate limiting: the Lua bucket, model calls shared by workers, and API write limits."""

from __future__ import annotations

import threading
import time
from typing import Any

import fakeredis
import pytest
from fastapi.testclient import TestClient

from service.app.ratelimit import RateLimitExceeded, TokenBucket
from service.app.runtime import LLM_BUCKET_KEY, Services
from service.app.worker import run_check_task
from service.tests.conftest import check_body, fake_pdf, upload
from service.tests.fakes import FakePipeline, RecordingDispatcher


def test_bucket_allows_a_burst_then_refuses_with_the_wait(redis: fakeredis.FakeRedis) -> None:
    bucket = TokenBucket(redis, "rl:burst", capacity=3, refill_per_second=1.0)

    decisions = [bucket.try_acquire() for _ in range(4)]

    assert [d.allowed for d in decisions] == [True, True, True, False]
    assert 0.9 <= decisions[3].retry_after <= 1.0


def test_bucket_refills_over_time(redis: fakeredis.FakeRedis) -> None:
    bucket = TokenBucket(redis, "rl:refill", capacity=1, refill_per_second=20.0)
    assert bucket.try_acquire().allowed
    assert not bucket.try_acquire().allowed
    time.sleep(0.06)
    assert bucket.try_acquire().allowed


def test_bucket_state_is_shared_by_every_client_of_the_key(redis_server: fakeredis.FakeServer) -> None:
    worker_a = TokenBucket(fakeredis.FakeRedis(server=redis_server), "rl:shared", capacity=2, refill_per_second=0.01)
    worker_b = TokenBucket(fakeredis.FakeRedis(server=redis_server), "rl:shared", capacity=2, refill_per_second=0.01)

    assert worker_a.try_acquire().allowed
    assert worker_b.try_acquire().allowed
    assert not worker_a.try_acquire().allowed
    assert not worker_b.try_acquire().allowed


def test_concurrent_callers_never_spend_more_than_the_capacity(redis_server: fakeredis.FakeServer) -> None:
    allowed: list[bool] = []
    lock = threading.Lock()
    start = threading.Barrier(16)

    def worker() -> None:
        bucket = TokenBucket(fakeredis.FakeRedis(server=redis_server), "rl:race", capacity=5, refill_per_second=0.001)
        start.wait()
        for _ in range(3):
            decision = bucket.try_acquire()
            with lock:
                allowed.append(decision.allowed)

    threads = [threading.Thread(target=worker) for _ in range(16)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(allowed) == 48
    assert sum(allowed) == 5


def test_acquire_waits_for_the_next_token(redis: fakeredis.FakeRedis) -> None:
    bucket = TokenBucket(redis, "rl:wait", capacity=1, refill_per_second=10.0)
    assert bucket.acquire(max_wait=1.0) < 0.05

    waited = bucket.acquire(max_wait=1.0)

    assert 0.05 <= waited < 0.5


def test_acquire_gives_up_at_once_when_the_wait_is_too_long(redis: fakeredis.FakeRedis) -> None:
    bucket = TokenBucket(redis, "rl:give-up", capacity=1, refill_per_second=0.1)
    bucket.acquire(max_wait=1.0)
    sleeps: list[float] = []

    with pytest.raises(RateLimitExceeded) as raised:
        bucket.acquire(max_wait=0.5, sleep=sleeps.append)

    assert sleeps == []
    assert 9.0 <= raised.value.retry_after <= 10.0


def test_bucket_rejects_impossible_configurations(redis: fakeredis.FakeRedis) -> None:
    with pytest.raises(ValueError):
        TokenBucket(redis, "rl:bad", capacity=0, refill_per_second=1.0)
    with pytest.raises(ValueError):
        TokenBucket(redis, "rl:bad", capacity=1, refill_per_second=1.0).try_acquire(tokens=2)


def _llm_check(client: TestClient) -> dict[str, Any]:
    piece_id = upload(client, fake_pdf("llm")).json()["piece_id"]
    check_id = client.post("/v1/checks", json=check_body(piece_id, mode="llm")).json()["check_id"]
    return dict(client.get(f"/v1/checks/{check_id}").json())


def test_model_calls_spend_tokens_from_the_shared_bucket(client: TestClient, services: Services) -> None:
    check = _llm_check(client)

    assert check["status"] == "succeeded"
    assert check["llm_calls"] == 2
    tokens = float(services.redis.hget(LLM_BUCKET_KEY, "tokens") or 0)
    assert services.settings.llm_burst - 2 <= tokens < services.settings.llm_burst - 1.9


def test_an_exhausted_model_budget_retries_the_check_later(
    client: TestClient, services: Services, pipeline: FakePipeline, monkeypatch: pytest.MonkeyPatch
) -> None:
    services.settings = services.settings.model_copy(
        update={"llm_burst": 1, "llm_calls_per_minute": 0.6, "llm_rate_limit_max_wait_seconds": 0.5}
    )
    monkeypatch.setattr(run_check_task, "max_retries", 1)

    check = _llm_check(client)

    assert check["status"] == "failed"
    assert check["error"]["code"] == "retries_exhausted"
    assert "rate limit precheck:ratelimit:llm exhausted" in check["error"]["message"]
    assert pipeline.calls["run_check"] == 2


def test_write_endpoints_are_limited_per_client(client: TestClient, services: Services) -> None:
    services.settings = services.settings.model_copy(update={"api_write_burst": 2, "api_writes_per_minute": 0.06})
    services.dispatcher = RecordingDispatcher()

    statuses = [upload(client, fake_pdf(f"limited-{n}")).status_code for n in range(3)]

    assert statuses == [201, 201, 429]
    limited = upload(client, fake_pdf("limited-again"))
    assert limited.json()["error"]["code"] == "rate_limited"
    assert 900 <= int(limited.headers["retry-after"]) <= 1000
    assert client.get("/healthz").status_code == 200


def test_the_write_limit_fails_open_when_redis_is_down(
    client: TestClient, services: Services, redis_server: fakeredis.FakeServer
) -> None:
    services.dispatcher = RecordingDispatcher()
    piece_id = upload(client, fake_pdf("open")).json()["piece_id"]
    redis_server.connected = False

    response = client.post("/v1/checks", json=check_body(piece_id))

    assert response.status_code == 202
