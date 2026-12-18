"""Piece upload: idempotent by content hash, validated by content, stored in S3, ingested in the background."""

from __future__ import annotations

import hashlib

from fastapi.testclient import TestClient

from service.app.errors import PermanentError
from service.app.runtime import Services
from service.tests.conftest import fake_pdf, piece_id_of, upload
from service.tests.fakes import FakePipeline, RecordingDispatcher


def test_upload_creates_piece_and_ingests_it(client: TestClient, pipeline: FakePipeline) -> None:
    data = fake_pdf("one")
    response = upload(client, data, filename="promo.pdf")

    assert response.status_code == 201
    body = response.json()
    assert body["piece_id"] == piece_id_of(data)
    assert body["sha256"] == hashlib.sha256(data).hexdigest()
    assert body["filename"] == "promo.pdf"
    assert response.headers["location"] == f"/v1/pieces/{body['piece_id']}"

    piece = client.get(f"/v1/pieces/{body['piece_id']}").json()
    assert piece["status"] == "ready"
    assert piece["pages"] == 2
    assert piece["ingested_at"] is not None
    assert pipeline.calls["ingest_piece"] == 1


def test_same_bytes_return_the_existing_piece(client: TestClient, pipeline: FakePipeline) -> None:
    data = fake_pdf("same")
    first = upload(client, data, filename="a.pdf")
    second = upload(client, data, filename="renamed.pdf")

    assert (first.status_code, second.status_code) == (201, 200)
    assert second.json()["piece_id"] == first.json()["piece_id"]
    assert second.json()["filename"] == "a.pdf"
    assert second.json()["status"] == "ready"
    assert pipeline.calls["ingest_piece"] == 1


def test_different_bytes_make_different_pieces(client: TestClient) -> None:
    first = upload(client, fake_pdf("a")).json()["piece_id"]
    second = upload(client, fake_pdf("b")).json()["piece_id"]
    assert first != second


def test_bytes_are_stored_under_their_hash(client: TestClient, services: Services) -> None:
    data = fake_pdf("stored")
    upload(client, data)
    assert services.store.get(f"pieces/{hashlib.sha256(data).hexdigest()}") == data


def test_page_images_get_presigned_urls(client: TestClient, services: Services) -> None:
    piece_id = upload(client, fake_pdf("pages")).json()["piece_id"]

    response = client.get(f"/v1/pieces/{piece_id}/pages")

    assert response.status_code == 200
    body = response.json()
    assert body["expires_in_seconds"] == services.settings.presigned_url_ttl_seconds
    assert [page["index"] for page in body["pages"]] == [0, 1]
    url = body["pages"][0]["image_url"]
    assert url.startswith(f"http://localhost:19000/{services.settings.s3_bucket}/page-images/")
    assert "X-Amz-Signature=" in url and "X-Amz-Expires=900" in url


def test_pages_of_a_piece_still_ingesting_are_a_conflict(client: TestClient, services: Services) -> None:
    services.dispatcher = RecordingDispatcher()
    piece_id = upload(client, fake_pdf("pending")).json()["piece_id"]

    response = client.get(f"/v1/pieces/{piece_id}/pages")

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "piece_not_ready"


def test_unsupported_content_is_rejected_whatever_the_declared_type(client: TestClient) -> None:
    response = client.post("/v1/pieces", files={"file": ("notes.pdf", b"just some text", "application/pdf")})

    assert response.status_code == 415
    error = response.json()["error"]
    assert error["code"] == "unsupported_media_type"
    assert error["request_id"] == response.headers["x-request-id"]


def test_png_and_jpeg_are_accepted(client: TestClient) -> None:
    png = b"\x89PNG\r\n\x1a\n" + b"fake png body"
    jpeg = b"\xff\xd8\xff\xe0" + b"fake jpeg body"
    assert client.post("/v1/pieces", files={"file": ("a.png", png, "image/png")}).json()["media_type"] == "image/png"
    assert client.post("/v1/pieces", files={"file": ("a.jpg", jpeg, "image/jpeg")}).json()["media_type"] == "image/jpeg"


def test_empty_file_is_rejected(client: TestClient) -> None:
    response = upload(client, b"")
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "empty_file"


def test_oversized_file_is_rejected(client: TestClient, services: Services) -> None:
    data = b"%PDF-1.7\n" + b"0" * services.settings.max_upload_bytes
    response = upload(client, data)
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "payload_too_large"


def test_body_over_the_app_limit_is_rejected_before_parsing(client: TestClient, services: Services) -> None:
    oversized = b"%PDF" + b"0" * (services.settings.max_upload_bytes + 2 * 1024 * 1024)
    response = upload(client, oversized)
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "payload_too_large"


def test_filename_paths_are_stripped(client: TestClient) -> None:
    response = upload(client, fake_pdf("path"), filename="..\\..\\secret\\promo.pdf")
    assert response.json()["filename"] == "promo.pdf"


def test_failed_ingestion_is_recorded_and_a_reupload_retries(client: TestClient, pipeline: FakePipeline) -> None:
    pipeline.fail_next("ingest_piece", PermanentError("piece_unreadable", "cannot open piece.pdf"))
    data = fake_pdf("broken")
    piece_id = upload(client, data).json()["piece_id"]

    failed = client.get(f"/v1/pieces/{piece_id}").json()
    assert failed["status"] == "failed"
    assert failed["error"] == {"code": "piece_unreadable", "message": "cannot open piece.pdf", "details": None}

    again = upload(client, data)
    assert again.status_code == 200
    assert client.get(f"/v1/pieces/{piece_id}").json()["status"] == "ready"
    assert pipeline.calls["ingest_piece"] == 2


def test_unknown_piece_is_not_found(client: TestClient) -> None:
    response = client.get("/v1/pieces/0123456789abcdef")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "piece_not_found"


def test_malformed_piece_id_is_a_validation_error(client: TestClient) -> None:
    response = client.get("/v1/pieces/not-a-piece")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
