"""Object storage against moto's S3: bucket bootstrap, content addressed writes, checksums, presigned URLs."""

from __future__ import annotations

import base64
import hashlib
from typing import Any

import pytest
from botocore.exceptions import ClientError

from service.app.errors import TransientError
from service.app.settings import Settings
from service.app.storage import ObjectNotFound, ObjectStore, _s3_errors, page_image_key, piece_key, sha256_hex


def _client_error(code: str, status: int) -> ClientError:
    response: Any = {"Error": {"Code": code, "Message": code}, "ResponseMetadata": {"HTTPStatusCode": status}}
    return ClientError(response, "Op")


def test_bucket_bootstrap_is_idempotent(settings: Settings, aws: None) -> None:
    store = ObjectStore.from_settings(settings.model_copy(update={"s3_bucket": "bootstrap-bucket"}))
    assert store.ensure_bucket() is True
    assert store.ensure_bucket() is False
    store.ping()


def test_writes_are_content_addressed_and_skipped_when_present(store: ObjectStore) -> None:
    data = b"%PDF-1.7 content"
    key = piece_key(sha256_hex(data))

    assert store.put(key, data, content_type="application/pdf") is True
    assert store.put(key, data, content_type="application/pdf") is False
    assert store.exists(key)
    assert store.get(key) == data


def test_writes_carry_a_sha256_checksum(store: ObjectStore) -> None:
    image = b"\xff\xd8\xff jpeg bytes"
    key = page_image_key(image)
    store.put(key, image, content_type="image/jpeg")

    head = store._client.head_object(Bucket=store.bucket, Key=key, ChecksumMode="ENABLED")

    assert head["ContentType"] == "image/jpeg"
    assert head["ChecksumSHA256"] == base64.b64encode(hashlib.sha256(image).digest()).decode()


def test_keys_are_derived_from_content() -> None:
    assert piece_key("ab" * 32) == f"pieces/{'ab' * 32}"
    assert page_image_key(b"jpeg") == f"page-images/{hashlib.sha256(b'jpeg').hexdigest()}.jpg"


def test_missing_objects_raise_object_not_found(store: ObjectStore) -> None:
    with pytest.raises(ObjectNotFound):
        store.get("pieces/missing")
    assert not store.exists("pieces/missing")


def test_presigned_urls_are_signed_for_the_public_endpoint(store: ObjectStore) -> None:
    url = store.presigned_get_url("page-images/abc.jpg", expires_in=300)
    assert url.startswith(f"http://localhost:19000/{store.bucket}/page-images/abc.jpg?")
    assert "X-Amz-Expires=300" in url and "X-Amz-Signature=" in url


@pytest.mark.parametrize(("code", "status"), [("SlowDown", 503), ("InternalError", 500), ("RequestTimeout", 400)])
def test_throttling_and_server_errors_are_transient(code: str, status: int) -> None:
    with pytest.raises(TransientError), _s3_errors("put_object"):
        raise _client_error(code, status)


def test_client_errors_are_not_transient() -> None:
    with pytest.raises(ClientError), _s3_errors("put_object"):
        raise _client_error("AccessDenied", 403)
