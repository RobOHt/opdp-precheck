"""Veeva Vault REST client (API v26.3): session auth, documents, renditions, annotations.

Vault reports most errors as HTTP 200 with ``"responseStatus": "FAILURE"`` and typed
errors, so every response body is checked, not just the status code. Throttling (429,
or ``API_LIMIT_EXCEEDED``), 5xx answers and connection failures are retried with
exponential backoff and full jitter, honouring ``Retry-After``. An expired session
(``INVALID_SESSION_ID``) is renewed once, transparently.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from types import TracebackType
from typing import Any

import httpx
from tenacity import RetryCallState, Retrying, retry_if_exception_type, stop_after_attempt, wait_random_exponential

from service.app.errors import TransientError

logger = logging.getLogger(__name__)

#: Vault accepts at most this many annotations per batch request.
MAX_BATCH = 500
_SESSION_ERRORS = frozenset({"INVALID_SESSION_ID"})
_THROTTLE_ERRORS = frozenset({"API_LIMIT_EXCEEDED"})


class VaultError(Exception):
    """Vault refused the request. ``error_type`` is Vault's error type, when it gave one."""

    def __init__(self, message: str, *, error_type: str | None = None, status_code: int | None = None) -> None:
        super().__init__(message)
        self.error_type = error_type
        self.status_code = status_code


class VaultUnavailable(VaultError, TransientError):
    """Throttled, failing or unreachable. Retried here, and by the job if retries here run out."""

    def __init__(self, message: str, *, status_code: int | None = None, retry_after: float | None = None) -> None:
        super().__init__(message, status_code=status_code)
        self.retry_after = retry_after


@dataclass(frozen=True)
class VaultDocument:
    id: str
    major_version: int = 0
    minor_version: int = 1

    @property
    def version_id(self) -> str:
        """``document_version_id__sys`` as Vault writes it: ``<id>_<major>_<minor>``."""
        return f"{self.id}_{self.major_version}_{self.minor_version}"

    @property
    def version_path(self) -> str:
        return f"objects/documents/{self.id}/versions/{self.major_version}/{self.minor_version}"

    @classmethod
    def from_version_id(cls, version_id: str) -> VaultDocument:
        document_id, major, minor = version_id.rsplit("_", 2)
        return cls(id=document_id, major_version=int(major), minor_version=int(minor))


@dataclass(frozen=True)
class AnnotationResult:
    ok: bool
    id: str | None
    document_version_id: str | None
    errors: list[dict[str, Any]] = field(default_factory=list)


def _retry_after_seconds(response: httpx.Response) -> float | None:
    value = response.headers.get("Retry-After")
    if value is None:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        return None


def _errors_of(body: Mapping[str, Any]) -> list[dict[str, Any]]:
    errors = body.get("errors")
    return [e for e in errors if isinstance(e, dict)] if isinstance(errors, list) else []


def chunked(items: Sequence[Any], size: int) -> Iterator[Sequence[Any]]:
    for start in range(0, len(items), size):
        yield items[start : start + size]


class VaultClient:
    def __init__(
        self,
        base_url: str,
        *,
        username: str,
        password: str,
        api_version: str = "v26.3",
        http: httpx.Client | None = None,
        timeout: float = 30.0,
        batch_size: int = MAX_BATCH,
        max_attempts: int = 5,
        max_backoff: float = 30.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        if not 1 <= batch_size <= MAX_BATCH:
            raise ValueError(f"batch_size must be between 1 and {MAX_BATCH}")
        self._api_root = f"{base_url.rstrip('/')}/api/{api_version}"
        self._username = username
        self._password = password
        self._owns_http = http is None
        self._http = http or httpx.Client(timeout=timeout)
        self._batch_size = batch_size
        self._max_attempts = max_attempts
        self._max_backoff = max_backoff
        self._sleep = sleep
        self._session_id: str | None = None

    def __enter__(self) -> VaultClient:
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        self.close()

    def close(self) -> None:
        if self._owns_http:
            self._http.close()

    # Endpoints

    def authenticate(self) -> str:
        """``POST /auth`` with username and password. Returns the session id and keeps it."""
        body = self._call(
            "POST", "auth", authenticated=False, data={"username": self._username, "password": self._password}
        )
        session_id = body.get("sessionId")
        if not isinstance(session_id, str) or not session_id:
            raise VaultError("Vault authentication returned no session id", error_type="NO_SESSION")
        self._session_id = session_id
        return session_id

    def create_document(
        self, *, file: bytes, filename: str, media_type: str, fields: Mapping[str, str]
    ) -> VaultDocument:
        """``POST /objects/documents`` (multipart): one document with its source file."""
        body = self._call("POST", "objects/documents", data=dict(fields), files={"file": (filename, file, media_type)})
        document_id = body.get("id")
        if document_id is None:
            raise VaultError("Vault created a document but returned no id", error_type="NO_ID")
        major = body.get("major_version_number__v", 0)
        minor = body.get("minor_version_number__v", 1)
        return VaultDocument(id=str(document_id), major_version=int(major), minor_version=int(minor))

    def add_rendition(
        self,
        document: VaultDocument,
        *,
        file: bytes,
        filename: str,
        media_type: str,
        rendition_type: str = "viewable_rendition__v",
    ) -> None:
        """``POST /objects/documents/{id}/renditions/{type}`` (multipart): adds the rendition to the
        document's latest version, which for a document this client just created is ``document``."""
        self._call(
            "POST",
            f"objects/documents/{document.id}/renditions/{rendition_type}",
            files={"file": (filename, file, media_type)},
        )

    def create_annotation_batch(self, annotations: Sequence[Mapping[str, Any]]) -> list[AnnotationResult]:
        """``POST /objects/documents/annotations/batch`` with at most 500 annotations.

        Results come back in request order; each one succeeds or fails on its own.
        """
        if not annotations:
            return []
        if len(annotations) > self._batch_size:
            raise ValueError(f"a batch holds at most {self._batch_size} annotations")
        body = self._call("POST", "objects/documents/annotations/batch", json=list(annotations))
        data = body.get("data")
        if not isinstance(data, list) or len(data) != len(annotations):
            raise VaultError(
                f"Vault answered {len(data) if isinstance(data, list) else 'no'} results "
                f"for {len(annotations)} annotations",
                error_type="BATCH_SIZE_MISMATCH",
            )
        return [
            AnnotationResult(
                ok=item.get("responseStatus") == "SUCCESS",
                id=None if item.get("id__sys") is None else str(item["id__sys"]),
                document_version_id=item.get("document_version_id__sys"),
                errors=_errors_of(item),
            )
            for item in data
        ]

    def create_annotations(self, annotations: Sequence[Mapping[str, Any]]) -> list[AnnotationResult]:
        """Create any number of annotations, in batches of ``batch_size``."""
        results: list[AnnotationResult] = []
        for batch in chunked(annotations, self._batch_size):
            results.extend(self.create_annotation_batch(batch))
        return results

    def list_annotations(
        self, document: VaultDocument, *, annotation_types: Sequence[str] = (), page_size: int = 500
    ) -> list[dict[str, Any]]:
        """``GET /objects/documents/{id}/versions/{major}/{minor}/annotations``, every page."""
        params: dict[str, Any] = {"limit": page_size, "offset": 0}
        if annotation_types:
            params["annotation_types"] = ",".join(annotation_types)
        found: list[dict[str, Any]] = []
        while True:
            body = self._call("GET", f"{document.version_path}/annotations", params=params)
            page = body.get("data") or []
            found.extend(item for item in page if isinstance(item, dict))
            details = body.get("responseDetails") or {}
            total = details.get("total")
            has_more = bool(details.get("next_page")) or (total is not None and len(found) < int(total))
            if not page or not has_more:
                return found
            params["offset"] = int(params["offset"]) + len(page)

    # Transport

    def _wait(self, state: RetryCallState) -> float:
        error = state.outcome.exception() if state.outcome else None
        if isinstance(error, VaultUnavailable) and error.retry_after is not None:
            return min(error.retry_after, self._max_backoff)
        return float(wait_random_exponential(multiplier=0.5, max=self._max_backoff)(state))

    @staticmethod
    def _log_retry(state: RetryCallState) -> None:
        error = state.outcome.exception() if state.outcome else None
        logger.warning(
            "vault request failed; retrying",
            extra={"attempt": state.attempt_number, "error": str(error), "next_wait_s": state.upcoming_sleep},
        )

    def _call(self, method: str, path: str, *, authenticated: bool = True, **kwargs: Any) -> dict[str, Any]:
        retrying = Retrying(
            retry=retry_if_exception_type(VaultUnavailable),
            stop=stop_after_attempt(self._max_attempts),
            wait=self._wait,
            sleep=self._sleep,
            before_sleep=self._log_retry,
            reraise=True,
        )
        result: dict[str, Any] = retrying(self._send, method, path, authenticated=authenticated, **kwargs)
        return result

    def _send(self, method: str, path: str, *, authenticated: bool, **kwargs: Any) -> dict[str, Any]:
        renewed = False
        while True:
            headers = {"Accept": "application/json"}
            if authenticated:
                headers["Authorization"] = self._session_id or self.authenticate()
            try:
                response = self._http.request(method, f"{self._api_root}/{path}", headers=headers, **kwargs)
            except httpx.TransportError as exc:
                raise VaultUnavailable(f"Vault {method} {path}: {exc}") from exc

            if response.status_code == 429 or response.status_code >= 500:
                raise VaultUnavailable(
                    f"Vault {method} {path} answered {response.status_code}",
                    status_code=response.status_code,
                    retry_after=_retry_after_seconds(response),
                )
            try:
                body = response.json()
            except ValueError as exc:
                raise VaultError(
                    f"Vault {method} {path} answered {response.status_code} without JSON",
                    status_code=response.status_code,
                ) from exc
            if not isinstance(body, dict):
                raise VaultError(f"Vault {method} {path} answered an unexpected body", status_code=response.status_code)

            errors = _errors_of(body)
            error_types = {str(e.get("type")) for e in errors}
            if response.status_code >= 400 or body.get("responseStatus") == "FAILURE":
                if authenticated and not renewed and error_types & _SESSION_ERRORS:
                    self._session_id = None
                    renewed = True
                    continue
                if error_types & _THROTTLE_ERRORS:
                    raise VaultUnavailable(
                        f"Vault {method} {path} is throttled", retry_after=_retry_after_seconds(response)
                    )
                first = errors[0] if errors else {}
                raise VaultError(
                    f"Vault {method} {path} failed: {first.get('message') or response.status_code}",
                    error_type=str(first.get("type")) if first else None,
                    status_code=response.status_code,
                )
            return body
