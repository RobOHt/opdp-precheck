"""Label pinning, passage storage, the nightly label drift job and the stalled work sweeper."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update

from service.app import jobs
from service.app.errors import PermanentError, TransientError
from service.app.models import LabelPassage, Piece
from service.app.runtime import Services
from service.app.worker import check_label_drift_task
from service.tests.conftest import check_body, fake_pdf, upload
from service.tests.fakes import FAKE_SETID, FakePipeline, RecordingDispatcher

RESOLVE = {"brand": "NIKTIMVO", "as_of": "2026-04-22"}


def test_resolving_pins_the_version_and_fetches_the_label(client: TestClient, pipeline: FakePipeline) -> None:
    response = client.post("/v1/labels/resolve", json=RESOLVE)

    assert response.status_code == 202
    assert (response.json()["setid"], response.json()["version"]) == (FAKE_SETID, 5)
    label = client.get(f"/v1/labels/{FAKE_SETID}/versions/5").json()
    assert label["status"] == "ready"
    assert label["passages"] == 2
    assert label["brand"] == "NIKTIMVO" and label["effective_date"] == "20250115"

    again = client.post("/v1/labels/resolve", json=RESOLVE)
    assert again.status_code == 200
    assert again.json()["status"] == "ready"
    assert pipeline.calls["resolve_label"] == 1
    assert pipeline.calls["load_label"] == 1


def test_resolving_by_setid_works_too(client: TestClient) -> None:
    response = client.post("/v1/labels/resolve", json={"setid": FAKE_SETID, "as_of": "2026-04-22"})
    assert response.json()["version"] == 5


def test_an_unknown_brand_is_not_found(client: TestClient) -> None:
    response = client.post("/v1/labels/resolve", json={"brand": "NOSUCHDRUG", "as_of": "2026-04-22"})
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "label_not_found"


def test_dailymed_outages_are_a_503_with_retry_after(client: TestClient, pipeline: FakePipeline) -> None:
    pipeline.fail_next("resolve_label", TransientError("DailyMed timed out"))

    response = client.post("/v1/labels/resolve", json=RESOLVE)

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "upstream_unavailable"
    assert response.headers["retry-after"] == "30"


def test_brand_and_setid_together_are_rejected(client: TestClient) -> None:
    response = client.post("/v1/labels/resolve", json={**RESOLVE, "setid": FAKE_SETID})
    assert response.status_code == 422


def test_a_failed_fetch_is_recorded_and_resolving_again_retries(client: TestClient, pipeline: FakePipeline) -> None:
    pipeline.fail_next("load_label", PermanentError("label_unparseable", "bad XML"))
    client.post("/v1/labels/resolve", json=RESOLVE)
    failed = client.get(f"/v1/labels/{FAKE_SETID}/versions/5").json()
    assert failed["status"] == "failed"
    assert failed["error"]["code"] == "label_unparseable"

    client.post("/v1/labels/resolve", json=RESOLVE)
    assert client.get(f"/v1/labels/{FAKE_SETID}/versions/5").json()["status"] == "ready"


def test_passage_embeddings_are_stored_when_the_pipeline_provides_them(
    client: TestClient, services: Services, pipeline: FakePipeline
) -> None:
    pipeline.vectors = True
    client.post("/v1/labels/resolve", json=RESOLVE)

    with services.session_factory() as session:
        passages = session.scalars(select(LabelPassage).order_by(LabelPassage.position)).all()
    assert [p.passage_id for p in passages] == ["s1#p0", "s14#p0"]
    assert all(p.embedding is not None and len(p.embedding) == 3 for p in passages)


def test_passages_have_no_embedding_when_embeddings_are_off(client: TestClient, services: Services) -> None:
    client.post("/v1/labels/resolve", json=RESOLVE)
    with services.session_factory() as session:
        assert all(p.embedding is None for p in session.scalars(select(LabelPassage)))


def test_an_unknown_label_version_is_not_found(client: TestClient) -> None:
    response = client.get(f"/v1/labels/{FAKE_SETID}/versions/99")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "label_not_found"


def test_drift_is_recorded_once_for_labels_in_use(
    client: TestClient, services: Services, pipeline: FakePipeline
) -> None:
    piece_id = upload(client, fake_pdf("drift")).json()["piece_id"]
    client.post("/v1/checks", json=check_body(piece_id))
    pipeline.latest_version = 6

    found = jobs.check_label_drift(services, date(2026, 12, 17))

    assert found == [jobs.Drift(setid=FAKE_SETID, in_use_version=5, latest_version=6)]
    assert jobs.check_label_drift(services, date(2026, 12, 18)) == []
    listed = client.get("/v1/labels/drift").json()
    assert [(d["setid"], d["in_use_version"], d["latest_version"]) for d in listed] == [(FAKE_SETID, 5, 6)]


def test_no_drift_when_the_label_is_current(client: TestClient, services: Services) -> None:
    piece_id = upload(client, fake_pdf("current")).json()["piece_id"]
    client.post("/v1/checks", json=check_body(piece_id))
    assert check_label_drift_task.apply().get() == 0


def test_drift_job_asks_for_a_retry_when_dailymed_is_unreachable(
    client: TestClient, services: Services, pipeline: FakePipeline
) -> None:
    piece_id = upload(client, fake_pdf("unreachable")).json()["piece_id"]
    client.post("/v1/checks", json=check_body(piece_id))
    pipeline.fail_next("resolve_label", TransientError("DailyMed is down"))

    with pytest.raises(TransientError):
        jobs.check_label_drift(services, date(2026, 12, 17))
    assert client.get("/v1/labels/drift").json() == []


def test_the_sweeper_enqueues_work_that_sat_queued_too_long(client: TestClient, services: Services) -> None:
    recorder = RecordingDispatcher()
    services.dispatcher = recorder
    piece_id = upload(client, fake_pdf("stalled")).json()["piece_id"]
    recorder.sent.clear()
    now = datetime.now(UTC)
    with services.session_factory.begin() as session:
        session.execute(update(Piece).values(updated_at=now - timedelta(hours=1)))

    first = jobs.requeue_stalled(services, now)
    second = jobs.requeue_stalled(services, now + timedelta(seconds=1))

    assert first == {"pieces": 1, "labels": 0, "checks": 0, "vault_pushes": 0}
    assert recorder.sent == [("ingest_piece", piece_id, None)]
    assert second["pieces"] == 0


def test_recent_queued_work_is_left_alone(client: TestClient, services: Services) -> None:
    services.dispatcher = RecordingDispatcher()
    upload(client, fake_pdf("fresh"))
    assert jobs.requeue_stalled(services, datetime.now(UTC))["pieces"] == 0
