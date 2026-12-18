"""Vault push: documents, renditions, anchors then links, checkpoints that make retries resume."""

from __future__ import annotations

import itertools
import json
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

import httpx
import pytest
import respx
from fastapi.testclient import TestClient

from service.app.runtime import Services
from service.tests.conftest import check_body, fake_pdf, upload
from service.tests.fakes import FAKE_SETID, RecordingDispatcher

API = "https://vault.test/api/v26.3"


@dataclass
class FakeVault:
    """Just enough of Vault to follow a push: ids, renditions and annotations, with injectable failures."""

    documents: dict[str, dict[str, Any]] = field(default_factory=dict)
    annotations: list[dict[str, Any]] = field(default_factory=list)
    batches: list[int] = field(default_factory=list)
    """Sizes of the batches Vault accepted."""
    batch_calls: int = 0
    failing_batch_calls: set[int] = field(default_factory=set)
    """Batch calls (1 based) answered with 503."""
    reject_annotation_types: set[str] = field(default_factory=set)
    _ids: Iterator[int] = field(default_factory=lambda: itertools.count(101))

    def install(self, router: respx.MockRouter) -> None:
        router.post("/auth").mock(
            return_value=httpx.Response(200, json={"responseStatus": "SUCCESS", "sessionId": "s"})
        )
        router.post("/objects/documents").mock(side_effect=self.create_document)
        router.post(path__regex=r"/objects/documents/(?P<doc>\d+)/renditions/viewable_rendition__v$").mock(
            side_effect=self.add_rendition
        )
        router.post("/objects/documents/annotations/batch").mock(side_effect=self.create_annotations)

    def create_document(self, request: httpx.Request) -> httpx.Response:
        doc_id = str(next(self._ids))
        self.documents[doc_id] = {"form": request.content, "renditions": 0}
        return httpx.Response(200, json={"responseStatus": "SUCCESS", "id": int(doc_id)})

    def add_rendition(self, request: httpx.Request, doc: str) -> httpx.Response:
        self.documents[doc]["renditions"] += 1
        return httpx.Response(200, json={"responseStatus": "SUCCESS"})

    def create_annotations(self, request: httpx.Request) -> httpx.Response:
        self.batch_calls += 1
        if self.batch_calls in self.failing_batch_calls:
            return httpx.Response(503)
        batch = json.loads(request.content)
        self.batches.append(len(batch))
        results = []
        for annotation in batch:
            if annotation["type__sys"] in self.reject_annotation_types:
                results.append({"responseStatus": "FAILURE", "errors": [{"type": "INVALID_DATA", "message": "no"}]})
                continue
            annotation_id = f"ann-{len(self.annotations) + 1}"
            self.annotations.append({**annotation, "id__sys": annotation_id})
            results.append(
                {
                    "responseStatus": "SUCCESS",
                    "id__sys": annotation_id,
                    "document_version_id__sys": annotation["document_version_id__sys"],
                }
            )
        return httpx.Response(200, json={"responseStatus": "SUCCESS", "data": results})


@pytest.fixture
def vault(services: Services) -> Iterator[FakeVault]:
    services.settings = services.settings.model_copy(
        update={"vault_max_attempts": 2, "vault_max_backoff_seconds": 0.01}
    )
    fake = FakeVault()
    with respx.mock(base_url=API, assert_all_called=False) as router:
        fake.install(router)
        yield fake


def _succeeded_check(client: TestClient) -> str:
    piece_id = upload(client, fake_pdf("push")).json()["piece_id"]
    check_id = str(client.post("/v1/checks", json=check_body(piece_id)).json()["check_id"])
    assert client.get(f"/v1/checks/{check_id}").json()["status"] == "succeeded"
    return check_id


def test_push_creates_documents_anchors_then_links(client: TestClient, vault: FakeVault) -> None:
    check_id = _succeeded_check(client)

    response = client.post(f"/v1/checks/{check_id}/vault-push")

    assert response.status_code == 202
    push = client.get(f"/v1/checks/{check_id}/vault-push").json()
    assert push["status"] == "succeeded"
    assert push["piece_document_version_id"] == "101_0_1"
    assert push["label_document_version_id"] == "102_0_1"
    assert (push["anchors_created"], push["annotations_created"]) == (1, 4)
    assert push["annotation_ids"] == ["ann-2", "ann-3", "ann-4", "ann-5"]
    assert [doc["renditions"] for doc in vault.documents.values()] == [1, 1]
    assert vault.batches == [1, 4]

    anchor, *piece_annotations = vault.annotations
    assert anchor["type__sys"] == "anchor__sys"
    assert anchor["document_version_id__sys"] == "102_0_1"
    links = [a for a in piece_annotations if a["type__sys"] == "document_link__sys"]
    assert len(links) == 2
    for link in links:
        assert link["document_version_id__sys"] == "101_0_1"
        assert link["references"] == [
            {"type__sys": "anchor__sys", "document_version_id__sys": "102_0_1", "annotation__sys": "ann-1"}
        ]
    notes = [a for a in piece_annotations if a["type__sys"] == "note__sys"]
    assert len(notes) == 2


def test_pushing_again_returns_the_existing_push(client: TestClient, vault: FakeVault) -> None:
    check_id = _succeeded_check(client)
    first = client.post(f"/v1/checks/{check_id}/vault-push").json()

    again = client.post(f"/v1/checks/{check_id}/vault-push")

    assert again.status_code == 200
    assert again.json()["push_id"] == first["push_id"]
    assert again.json()["status"] == "succeeded"
    assert len(vault.documents) == 2


def test_a_retry_resumes_without_creating_documents_or_anchors_again(client: TestClient, vault: FakeVault) -> None:
    check_id = _succeeded_check(client)
    # The anchors batch (call 1) succeeds; the piece batch fails on both client attempts (calls 2 and 3),
    # so the job gives up this attempt and Celery retries it.
    vault.failing_batch_calls = {2, 3}

    client.post(f"/v1/checks/{check_id}/vault-push")

    push = client.get(f"/v1/checks/{check_id}/vault-push").json()
    assert push["status"] == "succeeded"
    assert push["attempts"] == 2
    assert len(vault.documents) == 2
    assert vault.batches == [1, 4]
    assert push["annotations_created"] == 4


def test_a_rejected_annotation_fails_the_push_and_a_new_push_can_follow(client: TestClient, vault: FakeVault) -> None:
    check_id = _succeeded_check(client)
    vault.reject_annotation_types = {"note__sys"}

    client.post(f"/v1/checks/{check_id}/vault-push")
    failed = client.get(f"/v1/checks/{check_id}/vault-push").json()

    assert failed["status"] == "failed"
    assert failed["error"]["code"] == "vault_annotation_rejected"
    assert failed["attempts"] == 1
    assert failed["annotations_created"] == 2

    vault.reject_annotation_types = set()
    retried = client.post(f"/v1/checks/{check_id}/vault-push")
    assert retried.status_code == 202
    assert retried.json()["push_id"] != failed["push_id"]
    assert client.get(f"/v1/checks/{check_id}/vault-push").json()["status"] == "succeeded"


def test_only_a_succeeded_check_can_be_pushed(client: TestClient, services: Services) -> None:
    piece_id = upload(client, fake_pdf("early")).json()["piece_id"]
    services.dispatcher = RecordingDispatcher()
    check_id = client.post("/v1/checks", json=check_body(piece_id)).json()["check_id"]

    response = client.post(f"/v1/checks/{check_id}/vault-push")

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "check_not_finished"
    assert client.get(f"/v1/checks/{check_id}/vault-push").status_code == 404


def test_payload_preview_uses_placeholders_until_a_push_exists(client: TestClient, vault: FakeVault) -> None:
    check_id = _succeeded_check(client)

    before = client.get(f"/v1/checks/{check_id}/vault-payload").json()
    assert before["placeholders"] is True
    anchors, links = before["payload"]["batches"]
    assert anchors["anchor_keys"] == [f"{FAKE_SETID}:v5:s14#p0"]
    assert anchors["annotations"][0]["document_version_id__sys"] == "LABEL_DOCUMENT_VERSION_ID"
    assert links["annotations"][0]["references"][0]["annotation__sys"] == f"{{{{anchor:{FAKE_SETID}:v5:s14#p0}}}}"

    client.post(f"/v1/checks/{check_id}/vault-push")
    after = client.get(f"/v1/checks/{check_id}/vault-payload").json()
    assert (after["placeholders"], after["piece_doc_version_id"], after["label_doc_version_id"]) == (
        False,
        "101_0_1",
        "102_0_1",
    )

    explicit = client.get(
        f"/v1/checks/{check_id}/vault-payload",
        params={"piece_doc_version_id": "9_1_0", "label_doc_version_id": "8_1_0"},
    ).json()
    assert explicit["payload"]["batches"][1]["annotations"][0]["document_version_id__sys"] == "9_1_0"
