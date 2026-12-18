"""Server-Sent Events: replay from Postgres, live delivery through pub/sub, resume, and polling when Redis is down."""

from __future__ import annotations

import json
import threading
import time
import uuid
from collections.abc import Iterator
from typing import Any, Protocol

import fakeredis
from fastapi.testclient import TestClient

from service.app import jobs
from service.app.models import Check, RunStatus, utcnow
from service.app.runtime import Services
from service.tests.conftest import check_body, fake_pdf, upload
from service.tests.fakes import NODES, RecordingDispatcher

Event = tuple[str, str, dict[str, Any]]


class Lines(Protocol):
    def iter_lines(self) -> Iterator[str]: ...


def read_events(response: Lines) -> list[Event]:
    """Parse an SSE body into (id, event, data) triples, skipping keep alive comments."""
    events: list[Event] = []
    fields: dict[str, str] = {}
    for line in response.iter_lines():
        if not line:
            if "data" in fields:
                events.append((fields["id"], fields["event"], json.loads(fields["data"])))
            fields = {}
        elif not line.startswith(":"):
            name, _, value = line.partition(": ")
            fields[name] = value
    return events


def _finished_check(client: TestClient) -> str:
    piece_id = upload(client, fake_pdf("sse")).json()["piece_id"]
    return str(client.post("/v1/checks", json=check_body(piece_id)).json()["check_id"])


def _queued_check(client: TestClient, services: Services) -> uuid.UUID:
    piece_id = upload(client, fake_pdf("live")).json()["piece_id"]
    services.dispatcher = RecordingDispatcher()
    return uuid.UUID(client.post("/v1/checks", json=check_body(piece_id)).json()["check_id"])


def test_a_finished_check_replays_every_event_and_closes(client: TestClient) -> None:
    check_id = _finished_check(client)

    with client.stream("GET", f"/v1/checks/{check_id}/events") as response:
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")
        assert response.headers["cache-control"] == "no-store"
        events = read_events(response)

    stored = client.get(f"/v1/checks/{check_id}").json()["progress"]
    assert [int(event_id) for event_id, _, _ in events] == [e["seq"] for e in stored]
    assert [kind for _, kind, _ in events] == [e["type"] for e in stored]
    assert events[-1][2]["status"] == "succeeded"


def test_last_event_id_resumes_after_that_event(client: TestClient) -> None:
    check_id = _finished_check(client)

    with client.stream("GET", f"/v1/checks/{check_id}/events", headers={"Last-Event-ID": "3"}) as response:
        events = read_events(response)

    assert int(events[0][0]) == 4
    assert events[-1][2]["status"] == "succeeded"


def test_a_client_that_has_seen_everything_is_told_to_stop(client: TestClient) -> None:
    check_id = _finished_check(client)
    last = client.get(f"/v1/checks/{check_id}").json()["progress"][-1]["seq"]

    response = client.get(f"/v1/checks/{check_id}/events", headers={"Last-Event-ID": str(last)})

    assert response.status_code == 204


def test_events_arrive_live_while_a_worker_runs_the_check(client: TestClient, services: Services) -> None:
    check_id = _queued_check(client, services)
    finished = threading.Event()

    def worker() -> None:
        time.sleep(0.3)
        jobs.run_check(services, check_id, jobs.Attempt(number=1, maximum=6))
        finished.set()

    thread = threading.Thread(target=worker)
    with client.stream("GET", f"/v1/checks/{check_id}/events") as response:
        thread.start()
        events = read_events(response)
    thread.join()

    assert finished.is_set()
    statuses = [data["status"] for _, kind, data in events if kind == "status"]
    assert statuses == ["queued", "running", "succeeded"]
    assert [data["node"] for _, kind, data in events if kind == "step" and data["status"] == "done"][
        -len(NODES) :
    ] == list(NODES)


def test_events_still_arrive_by_polling_when_pub_sub_is_down(
    client: TestClient, services: Services, redis_server: fakeredis.FakeServer
) -> None:
    check_id = _queued_check(client, services)

    def worker() -> None:
        time.sleep(0.3)
        redis_server.connected = False  # publishing fails from here on; Postgres still has every event
        services.events.record(check_id, type="step", node="extract", status="start")
        with services.session_factory.begin() as session:
            check = session.get(Check, check_id)
            if check is not None:
                check.status = RunStatus.FAILED
                check.finished_at = utcnow()
            services.events.add(session, check_id, type="status", status="failed", detail="stopped")

    thread = threading.Thread(target=worker)
    with client.stream("GET", f"/v1/checks/{check_id}/events") as response:
        thread.start()
        events = read_events(response)
    thread.join()

    assert [(kind, data["status"]) for _, kind, data in events] == [
        ("status", "queued"),
        ("step", "start"),
        ("status", "failed"),
    ]


def test_streaming_an_unknown_check_is_not_found(client: TestClient) -> None:
    response = client.get(f"/v1/checks/{uuid.uuid4()}/events")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "check_not_found"
