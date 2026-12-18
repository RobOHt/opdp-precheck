"""S3 compatible object storage: MinIO in compose, S3 in AWS.

Keys are content addressed. An uploaded piece lives at ``pieces/<sha256 of the file>``
(so the same bytes are stored once) and each rendered page image at
``page-images/<sha256 of the JPEG>.jpg``. Writes send a SHA-256 checksum, so the
server rejects a corrupted upload instead of storing it.
"""

from __future__ import annotations

import base64
import hashlib
from collections.abc import Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

import boto3
from botocore.config import Config
from botocore.exceptions import (
    ClientError,
    ConnectionClosedError,
    ConnectTimeoutError,
    EndpointConnectionError,
    ReadTimeoutError,
)

from service.app.errors import TransientError

if TYPE_CHECKING:
    from service.app.settings import Settings

_TRANSIENT_CODES = frozenset(
    {"SlowDown", "RequestTimeout", "ServiceUnavailable", "InternalError", "Throttling", "RequestTimeTooSkewed"}
)
_MISSING_CODES = frozenset({"404", "NoSuchKey", "NotFound"})


class ObjectNotFound(LookupError):
    """The key does not exist in the bucket."""


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def piece_key(sha256: str) -> str:
    return f"pieces/{sha256}"


def page_image_key(image: bytes) -> str:
    return f"page-images/{sha256_hex(image)}.jpg"


@contextmanager
def _s3_errors(operation: str) -> Iterator[None]:
    """Turn connection failures, throttling and 5xx answers into TransientError, so jobs retry them."""
    try:
        yield
    except (EndpointConnectionError, ConnectTimeoutError, ReadTimeoutError, ConnectionClosedError) as exc:
        raise TransientError(f"S3 {operation} failed: {exc}") from exc
    except ClientError as exc:
        status = int(exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode", 0))
        code = str(exc.response.get("Error", {}).get("Code", ""))
        if status >= 500 or code in _TRANSIENT_CODES:
            raise TransientError(f"S3 {operation} failed: {code or status}") from exc
        raise


def _s3_client(settings: Settings, endpoint_url: str | None) -> Any:
    config = Config(
        region_name=settings.s3_region,
        signature_version="s3v4",
        retries={"mode": "standard", "max_attempts": 4},
        connect_timeout=5,
        read_timeout=60,
        # Path style addressing for MinIO; virtual hosted style on AWS.
        s3={"addressing_style": "path" if endpoint_url else "auto"},
        # Checksums are sent explicitly (SHA-256) where they matter.
        request_checksum_calculation="when_required",
        response_checksum_validation="when_required",
    )
    access_key = settings.s3_access_key_id.get_secret_value() if settings.s3_access_key_id else None
    secret_key = settings.s3_secret_access_key.get_secret_value() if settings.s3_secret_access_key else None
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        config=config,
    )


class ObjectStore:
    """A bucket of immutable, content addressed objects."""

    def __init__(self, client: Any, bucket: str, *, signing_client: Any | None = None) -> None:
        self._client = client
        self._signing_client = signing_client or client
        self.bucket = bucket

    @classmethod
    def from_settings(cls, settings: Settings) -> ObjectStore:
        client = _s3_client(settings, settings.s3_endpoint_url)
        signing_client = (
            _s3_client(settings, settings.s3_public_endpoint_url) if settings.s3_public_endpoint_url else None
        )
        return cls(client, settings.s3_bucket, signing_client=signing_client)

    def ensure_bucket(self) -> bool:
        """Create the bucket if it does not exist. Returns True when it was created."""
        with _s3_errors("head_bucket"):
            try:
                self._client.head_bucket(Bucket=self.bucket)
                return False
            except ClientError as exc:
                if str(exc.response.get("Error", {}).get("Code")) not in _MISSING_CODES:
                    raise
        with _s3_errors("create_bucket"):
            try:
                self._client.create_bucket(Bucket=self.bucket)
            except ClientError as exc:
                if exc.response.get("Error", {}).get("Code") in ("BucketAlreadyOwnedByYou", "BucketAlreadyExists"):
                    return False
                raise
        return True

    def ping(self) -> None:
        with _s3_errors("head_bucket"):
            self._client.head_bucket(Bucket=self.bucket)

    def exists(self, key: str) -> bool:
        with _s3_errors("head_object"):
            try:
                self._client.head_object(Bucket=self.bucket, Key=key)
                return True
            except ClientError as exc:
                if str(exc.response.get("Error", {}).get("Code")) in _MISSING_CODES:
                    return False
                raise

    def put(self, key: str, data: bytes, *, content_type: str) -> bool:
        """Store ``data`` at ``key`` unless it is already there. Returns True when it uploaded.

        Keys are content addressed, so an existing object already holds these bytes.
        """
        if self.exists(key):
            return False
        checksum = base64.b64encode(hashlib.sha256(data).digest()).decode("ascii")
        with _s3_errors("put_object"):
            self._client.put_object(
                Bucket=self.bucket,
                Key=key,
                Body=data,
                ContentType=content_type,
                ChecksumAlgorithm="SHA256",
                ChecksumSHA256=checksum,
            )
        return True

    def get(self, key: str) -> bytes:
        with _s3_errors("get_object"):
            try:
                response = self._client.get_object(Bucket=self.bucket, Key=key)
            except ClientError as exc:
                if str(exc.response.get("Error", {}).get("Code")) in _MISSING_CODES:
                    raise ObjectNotFound(key) from exc
                raise
            body: bytes = response["Body"].read()
            return body

    def presigned_get_url(self, key: str, *, expires_in: int) -> str:
        """A time limited GET URL, signed for the endpoint clients can reach."""
        url: str = self._signing_client.generate_presigned_url(
            "get_object", Params={"Bucket": self.bucket, "Key": key}, ExpiresIn=expires_in
        )
        return url
