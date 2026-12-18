"""Vault REST client against recorded API shapes (respx): auth, documents, renditions, annotations, retries."""

from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Any

import httpx
import pytest
import respx

from service.app.vault import MAX_BATCH, VaultClient, VaultDocument, VaultError, VaultUnavailable

BASE = "https://vault.test"
API = f"{BASE}/api/v26.3"


@pytest.fixture
def vault() -> Iterator[respx.MockRouter]:
    with respx.mock(base_url=API, assert_all_called=False) as router:
        router.post("/auth").mock(
            return_value=httpx.Response(200, json={"responseStatus": "SUCCESS", "sessionId": "session-1"})
        )
        yield router


@pytest.fixture
def sleeps() -> list[float]:
    return []


@pytest.fixture
def client(sleeps: list[float]) -> Iterator[VaultClient]:
    with VaultClient(BASE, username="svc@example.com", password="pw", max_attempts=3, sleep=sleeps.append) as c:
        yield c


def _ok(**body: Any) -> httpx.Response:
    return httpx.Response(200, json={"responseStatus": "SUCCESS", **body})


def _failure(error_type: str, message: str = "refused") -> httpx.Response:
    return httpx.Response(200, json={"responseStatus": "FAILURE", "errors": [{"type": error_type, "message": message}]})


def test_authenticates_once_and_sends_the_session_id(vault: respx.MockRouter, client: VaultClient) -> None:
    create = vault.post("/objects/documents").mock(return_value=_ok(id=101))

    first = client.create_document(
        file=b"%PDF-1.7",
        filename="a.pdf",
        media_type="application/pdf",
        fields={"name__v": "Piece", "type__v": "Promotional Piece"},
    )
    client.create_document(file=b"%PDF-1.7", filename="b.pdf", media_type="application/pdf", fields={"name__v": "B"})

    assert first == VaultDocument(id="101", major_version=0, minor_version=1)
    assert first.version_id == "101_0_1"
    assert vault.routes[0].call_count == 1
    auth_form = vault.routes[0].calls[0].request.content.decode()
    assert "username=svc%40example.com" in auth_form and "password=pw" in auth_form
    sent = create.calls[0].request
    assert sent.headers["Authorization"] == "session-1"
    assert b'name="name__v"' in sent.content and b"Promotional Piece" in sent.content
    assert b'filename="a.pdf"' in sent.content


def test_rendition_is_added_to_the_document(vault: respx.MockRouter, client: VaultClient) -> None:
    route = vault.post("/objects/documents/101/renditions/viewable_rendition__v").mock(return_value=_ok())

    client.add_rendition(VaultDocument("101"), file=b"%PDF-1.7", filename="a.pdf", media_type="application/pdf")

    assert route.called


def test_annotations_are_sent_in_batches_of_500(vault: respx.MockRouter, client: VaultClient) -> None:
    sizes: list[int] = []

    def create(request: httpx.Request) -> httpx.Response:
        batch = json.loads(request.content)
        sizes.append(len(batch))
        return _ok(
            data=[
                {"responseStatus": "SUCCESS", "id__sys": f"a-{a['n']}", "document_version_id__sys": "7_0_1"}
                for a in batch
            ]
        )

    vault.post("/objects/documents/annotations/batch").mock(side_effect=create)
    annotations = [{"type__sys": "note__sys", "n": n} for n in range(1201)]

    results = client.create_annotations(annotations)

    assert sizes == [MAX_BATCH, MAX_BATCH, 201]
    assert [r.id for r in results] == [f"a-{n}" for n in range(1201)]
    assert all(r.ok for r in results)


def test_a_single_batch_over_the_limit_is_refused(client: VaultClient) -> None:
    with pytest.raises(ValueError):
        client.create_annotation_batch([{"n": n} for n in range(MAX_BATCH + 1)])


def test_each_annotation_in_a_batch_succeeds_or_fails_on_its_own(vault: respx.MockRouter, client: VaultClient) -> None:
    vault.post("/objects/documents/annotations/batch").mock(
        return_value=_ok(
            data=[
                {"responseStatus": "SUCCESS", "id__sys": "1", "document_version_id__sys": "7_0_1"},
                {"responseStatus": "FAILURE", "errors": [{"type": "INVALID_DATA", "message": "placemark missing"}]},
            ]
        )
    )

    first, second = client.create_annotation_batch([{"n": 1}, {"n": 2}])

    assert first.ok and first.id == "1"
    assert not second.ok and second.errors == [{"type": "INVALID_DATA", "message": "placemark missing"}]


def test_a_result_count_that_does_not_match_is_an_error(vault: respx.MockRouter, client: VaultClient) -> None:
    vault.post("/objects/documents/annotations/batch").mock(return_value=_ok(data=[]))
    with pytest.raises(VaultError) as raised:
        client.create_annotation_batch([{"n": 1}])
    assert raised.value.error_type == "BATCH_SIZE_MISMATCH"


def test_throttling_is_retried_after_the_retry_after_delay(
    vault: respx.MockRouter, client: VaultClient, sleeps: list[float]
) -> None:
    route = vault.post("/objects/documents").mock(
        side_effect=[
            httpx.Response(429, headers={"Retry-After": "2"}, json={"responseStatus": "FAILURE"}),
            _ok(id=5),
        ]
    )

    document = client.create_document(file=b"x", filename="x.pdf", media_type="application/pdf", fields={})

    assert document.id == "5"
    assert route.call_count == 2
    assert sleeps == [2.0]


def test_server_errors_are_retried_with_jittered_backoff_then_raised(
    vault: respx.MockRouter, client: VaultClient, sleeps: list[float]
) -> None:
    route = vault.post("/objects/documents/annotations/batch").mock(return_value=httpx.Response(503))

    with pytest.raises(VaultUnavailable) as raised:
        client.create_annotation_batch([{"n": 1}])

    assert raised.value.status_code == 503
    assert route.call_count == 3
    assert len(sleeps) == 2 and all(0 <= s <= 30 for s in sleeps)


def test_connection_failures_are_retried(vault: respx.MockRouter, client: VaultClient) -> None:
    route = vault.post("/objects/documents").mock(side_effect=[httpx.ConnectError("reset"), _ok(id=9)])

    assert client.create_document(file=b"x", filename="x.pdf", media_type="application/pdf", fields={}).id == "9"
    assert route.call_count == 2


def test_vault_throttling_reported_in_the_body_is_retried(vault: respx.MockRouter, client: VaultClient) -> None:
    route = vault.post("/objects/documents").mock(side_effect=[_failure("API_LIMIT_EXCEEDED"), _ok(id=3)])

    assert client.create_document(file=b"x", filename="x.pdf", media_type="application/pdf", fields={}).id == "3"
    assert route.call_count == 2


def test_an_expired_session_is_renewed_once(vault: respx.MockRouter, client: VaultClient) -> None:
    vault.routes[0].mock(
        side_effect=[
            _ok(sessionId="session-1"),
            _ok(sessionId="session-2"),
        ]
    )
    route = vault.post("/objects/documents").mock(side_effect=[_failure("INVALID_SESSION_ID"), _ok(id=4)])

    client.create_document(file=b"x", filename="x.pdf", media_type="application/pdf", fields={})

    assert [call.request.headers["Authorization"] for call in route.calls] == ["session-1", "session-2"]


def test_other_vault_failures_raise_with_their_type_without_retrying(
    vault: respx.MockRouter, client: VaultClient
) -> None:
    route = vault.post("/objects/documents").mock(return_value=_failure("PARAMETER_REQUIRED", "Missing name__v"))

    with pytest.raises(VaultError) as raised:
        client.create_document(file=b"x", filename="x.pdf", media_type="application/pdf", fields={})

    assert not isinstance(raised.value, VaultUnavailable)
    assert raised.value.error_type == "PARAMETER_REQUIRED"
    assert "Missing name__v" in str(raised.value)
    assert route.call_count == 1


def test_bad_credentials_fail_authentication(vault: respx.MockRouter, client: VaultClient) -> None:
    vault.routes[0].mock(return_value=_failure("USERNAME_OR_PASSWORD_INCORRECT"))
    with pytest.raises(VaultError) as raised:
        client.authenticate()
    assert raised.value.error_type == "USERNAME_OR_PASSWORD_INCORRECT"


def test_listing_annotations_reads_every_page(vault: respx.MockRouter, client: VaultClient) -> None:
    route = vault.get("/objects/documents/7/versions/0/1/annotations").mock(
        side_effect=[
            _ok(
                responseDetails={"offset": 0, "limit": 2, "size": 2, "total": 3, "next_page": "/next"},
                data=[{"id__sys": "1"}, {"id__sys": "2"}],
            ),
            _ok(responseDetails={"offset": 2, "limit": 2, "size": 1, "total": 3}, data=[{"id__sys": "3"}]),
        ]
    )

    found = client.list_annotations(VaultDocument("7"), annotation_types=["anchor__sys"], page_size=2)

    assert [a["id__sys"] for a in found] == ["1", "2", "3"]
    first, second = (call.request.url.params for call in route.calls)
    assert (first["offset"], second["offset"], first["annotation_types"]) == ("0", "2", "anchor__sys")


def test_document_version_ids_round_trip() -> None:
    document = VaultDocument.from_version_id("1234_1_0")
    assert (document.id, document.major_version, document.minor_version) == ("1234", 1, 0)
    assert document.version_id == "1234_1_0"
