"""Check lifecycle, Idempotency-Key semantics, events, the report and what is stored."""

from __future__ import annotations

import uuid
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from service.app import checks as checks_module
from service.app import jobs
from service.app.checks import create_check
from service.app.errors import PermanentError
from service.app.locks import lock_key
from service.app.models import Check, Claim, Finding, LabelPassage, RunStatus
from service.app.runtime import Services
from service.app.schemas import CheckCreate
from service.tests.conftest import check_body, fake_pdf, upload
from service.tests.fakes import FAKE_SETID, NODES, FakePipeline, RecordingDispatcher


def _piece(client: TestClient, seed: str = "piece") -> str:
    return str(upload(client, fake_pdf(seed)).json()["piece_id"])


def _start(client: TestClient, body: dict[str, Any], key: str | None = None) -> Any:
    headers = {"Idempotency-Key": key} if key is not None else {}
    return client.post("/v1/checks", json=body, headers=headers)


def test_check_runs_to_success_with_ordered_events(client: TestClient, pipeline: FakePipeline) -> None:
    piece_id = _piece(client)
    response = _start(client, check_body(piece_id, label={"setid": FAKE_SETID, "version": 5}))

    assert response.status_code == 202
    accepted = response.json()
    assert accepted["status"] == "queued"
    assert response.headers["location"] == f"/v1/checks/{accepted['check_id']}"

    check = client.get(f"/v1/checks/{accepted['check_id']}").json()
    assert check["status"] == "succeeded"
    assert check["label"] == {"setid": FAKE_SETID, "version": 5, "status": "ready"}
    assert check["attempts"] == 1
    assert check["summary"] == {"must_fix": 2, "review": 0, "pass": 1, "by_category": {"EFF": 1, "RISK": 1}}
    assert check["timings"]["queued_ms"] is not None and check["timings"]["pipeline_ms"] == 12
    assert check["error"] is None

    events = check["progress"]
    assert [e["seq"] for e in events] == list(range(1, len(events) + 1))
    assert (events[0]["type"], events[0]["status"]) == ("status", "queued")
    assert [(e["node"], e["status"]) for e in events[1:3]] == [("fetch_label", "start"), ("fetch_label", "done")]
    assert (events[3]["type"], events[3]["status"]) == ("status", "running")
    steps = [(e["node"], e["status"]) for e in events if e["type"] == "step" and e["node"] in NODES]
    assert steps == [(node, status) for node in NODES for status in ("start", "done")]
    assert (events[-1]["type"], events[-1]["status"]) == ("status", "succeeded")
    assert events[-1]["detail"] == "2 claims: 2 must fix, 0 to review, 1 pass."
    assert pipeline.calls["run_check"] == 1


def test_report_and_rows_are_stored(client: TestClient, services: Services) -> None:
    piece_id = _piece(client)
    check_id = _start(client, check_body(piece_id)).json()["check_id"]

    report = client.get(f"/v1/checks/{check_id}/report")
    assert report.status_code == 200
    body = report.json()
    assert body["piece_id"] == piece_id
    assert [c["id"] for c in body["claims"]] == ["c1", "c2"]
    assert body["summary"]["pass"] == 1
    assert body["findings"][0]["evidence"][0]["anchor"] == f"{FAKE_SETID}:v5:s14#p0"

    with services.session_factory() as session:
        claims = session.scalars(select(Claim).order_by(Claim.claim_key)).all()
        findings = session.scalars(select(Finding).order_by(Finding.finding_key)).all()
        passages = session.scalar(select(func.count()).select_from(LabelPassage))
    assert [(c.claim_key, c.start_offset, c.page) for c in claims] == [("c1", 0, 0), ("c2", 47, 1)]
    assert [(f.finding_key, f.verdict, f.severity) for f in findings] == [
        ("f1", "overstated", "must_fix"),
        ("f2", "supported", "pass"),
        ("f3", "risk_omitted", "must_fix"),
    ]
    assert findings[2].claim_key is None and findings[2].omitted == ["5.1 Infusion-Related Reactions"]
    assert passages == 2


def test_label_given_as_brand_and_date_is_resolved_once_and_cached(client: TestClient, pipeline: FakePipeline) -> None:
    first = _start(client, check_body(_piece(client, "a"))).json()["check_id"]
    second = _start(client, check_body(_piece(client, "b"))).json()["check_id"]

    for check_id in (first, second):
        check = client.get(f"/v1/checks/{check_id}").json()
        assert check["status"] == "succeeded"
        assert check["label"]["setid"] == FAKE_SETID
        resolved = [e for e in check["progress"] if e["node"] == "resolve_label"]
        assert resolved[0]["detail"] == f"NIKTIMVO as of 2026-04-22: {FAKE_SETID} v5"
    assert pipeline.calls["resolve_label"] == 1
    assert pipeline.calls["load_label"] == 1


def test_same_key_and_body_returns_the_same_check(client: TestClient, pipeline: FakePipeline) -> None:
    body = check_body(_piece(client))
    first = _start(client, body, key="order-42")
    again = _start(client, body, key="order-42")

    assert (first.status_code, again.status_code) == (202, 200)
    assert again.json() == {"check_id": first.json()["check_id"], "status": "succeeded"}
    assert pipeline.calls["run_check"] == 1


def test_same_key_with_another_body_is_a_conflict(client: TestClient) -> None:
    piece_id = _piece(client)
    _start(client, check_body(piece_id), key="order-43")

    response = _start(client, check_body(piece_id, mode="llm"), key="order-43")

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "idempotency_key_reused"


def test_body_comparison_ignores_formatting_and_defaults(client: TestClient) -> None:
    piece_id = _piece(client)
    first = _start(client, check_body(piece_id), key="order-44").json()
    reordered = {"mode": "rules", "label": {"as_of": "2026-04-22", "brand": "NIKTIMVO"}, "piece_id": piece_id}
    again = _start(client, reordered, key="order-44")

    assert again.status_code == 200
    assert again.json()["check_id"] == first["check_id"]


def test_without_a_key_every_request_is_a_new_check(client: TestClient) -> None:
    body = check_body(_piece(client))
    assert _start(client, body).json()["check_id"] != _start(client, body).json()["check_id"]


def test_a_malformed_key_is_rejected(client: TestClient) -> None:
    response = _start(client, check_body(_piece(client)), key="has spaces")
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_idempotency_key"


def test_a_race_on_the_same_key_creates_one_check(
    services: Services, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    services.dispatcher = RecordingDispatcher()
    body = CheckCreate.model_validate(check_body(_piece(client)))
    first = create_check(services, body, idempotency_key="race")

    # The second request looks for the key before the first one's insert is visible, so it
    # misses it; the unique constraint then stops its insert and it answers as a replay.
    original = checks_module._replay
    lookups: list[str] = []

    def replay_missing_the_first_lookup(services: Services, key: str, fingerprint: str) -> Check | None:
        lookups.append(key)
        return None if len(lookups) == 1 else original(services, key, fingerprint)

    monkeypatch.setattr(checks_module, "_replay", replay_missing_the_first_lookup)
    second = create_check(services, body, idempotency_key="race")

    assert (first.created, second.created) == (True, False)
    assert second.check.id == first.check.id
    assert lookups == ["race", "race"]
    with services.session_factory() as session:
        assert session.scalar(select(func.count()).select_from(Check)) == 1


def test_unknown_piece_is_not_found(client: TestClient) -> None:
    response = _start(client, check_body("0123456789abcdef"))
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "piece_not_found"


def test_invalid_bodies_are_validation_errors(client: TestClient) -> None:
    piece_id = _piece(client)
    both = check_body(piece_id, label={"brand": "X", "setid": "Y", "as_of": "2026-01-01"})
    missing_mode = {"piece_id": piece_id, "label": {"setid": FAKE_SETID, "version": 5}}
    for body in (both, missing_mode, check_body(piece_id, extra=True)):
        response = _start(client, body)
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "validation_error"
        assert response.json()["error"]["details"]


def test_report_of_a_queued_check_is_not_ready(client: TestClient, services: Services) -> None:
    piece_id = _piece(client)
    services.dispatcher = RecordingDispatcher()
    check_id = _start(client, check_body(piece_id)).json()["check_id"]

    response = client.get(f"/v1/checks/{check_id}/report")

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "report_not_ready"
    assert services.dispatcher.names() == ["run_check"]


def test_permanent_failure_fails_the_check_without_retrying(client: TestClient, pipeline: FakePipeline) -> None:
    pipeline.fail_next("run_check", ValueError("graph exploded"))
    check_id = _start(client, check_body(_piece(client))).json()["check_id"]

    check = client.get(f"/v1/checks/{check_id}").json()
    assert check["status"] == "failed"
    assert check["error"]["code"] == "internal_error"
    assert "graph exploded" in check["error"]["message"]
    assert check["progress"][-1]["status"] == "failed"
    assert pipeline.calls["run_check"] == 1
    report = client.get(f"/v1/checks/{check_id}/report")
    assert report.status_code == 409 and report.json()["error"]["code"] == "check_failed"


def test_unknown_brand_fails_with_label_not_found(client: TestClient) -> None:
    body = check_body(_piece(client), label={"brand": "NOSUCHDRUG", "as_of": "2026-04-22"})
    check_id = _start(client, body).json()["check_id"]

    check = client.get(f"/v1/checks/{check_id}").json()
    assert check["status"] == "failed"
    assert check["error"]["code"] == "label_not_found"


def test_a_failed_piece_cannot_be_checked(client: TestClient, pipeline: FakePipeline) -> None:
    pipeline.fail_next("ingest_piece", PermanentError("piece_unreadable", "not a PDF"))
    piece_id = _piece(client)

    response = _start(client, check_body(piece_id))

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "piece_failed"


def test_a_report_that_breaks_the_contract_fails_the_check(client: TestClient, pipeline: FakePipeline) -> None:
    def drop_summary(report: dict[str, Any]) -> dict[str, Any]:
        report = dict(report)
        report.pop("summary")
        return report

    pipeline.report_override = drop_summary
    check_id = _start(client, check_body(_piece(client))).json()["check_id"]

    check = client.get(f"/v1/checks/{check_id}").json()
    assert check["status"] == "failed"
    assert check["error"]["code"] == "report_contract_mismatch"


def test_the_check_waits_for_a_piece_another_worker_is_ingesting(
    client: TestClient, services: Services, pipeline: FakePipeline
) -> None:
    celery_dispatcher = services.dispatcher
    services.dispatcher = RecordingDispatcher()
    piece_id = _piece(client, "slow")
    services.redis.set(lock_key("piece", piece_id), "another-worker", ex=60)
    services.dispatcher = celery_dispatcher

    check_id = _start(client, check_body(piece_id)).json()["check_id"]

    check = client.get(f"/v1/checks/{check_id}").json()
    assert len([e for e in check["progress"] if e["status"] == "waiting"]) == 1
    assert check["status"] == "failed"
    assert check["error"]["code"] == "inputs_timeout"
    assert pipeline.calls["ingest_piece"] == 0
    assert pipeline.calls["run_check"] == 0


def test_a_second_delivery_while_running_is_skipped(services: Services, client: TestClient) -> None:
    services.dispatcher = RecordingDispatcher()
    check_id = uuid.UUID(_start(client, check_body(_piece(client))).json()["check_id"])
    services.redis.set(lock_key("check", str(check_id)), "first-delivery", ex=60)

    outcome = jobs.run_check(services, check_id, jobs.Attempt(number=1, maximum=3))

    assert outcome is jobs.Outcome.SKIPPED
    with services.session_factory() as session:
        check = session.get(Check, check_id)
    assert check is not None and check.status is RunStatus.QUEUED


def test_a_finished_check_is_not_run_again(services: Services, client: TestClient, pipeline: FakePipeline) -> None:
    check_id = uuid.UUID(_start(client, check_body(_piece(client))).json()["check_id"])

    outcome = jobs.run_check(services, check_id, jobs.Attempt(number=1, maximum=3))

    assert outcome is jobs.Outcome.SKIPPED
    assert pipeline.calls["run_check"] == 1


def test_unknown_check_is_not_found(client: TestClient) -> None:
    response = client.get(f"/v1/checks/{uuid.uuid4()}")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "check_not_found"
