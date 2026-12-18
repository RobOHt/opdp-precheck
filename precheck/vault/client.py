"""Push a payload to a Vault (the bundled mock or a real one) with retries on transient failures."""
from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_random_exponential

from .payload import API_VERSION, BATCH_ENDPOINT, resolve_references

_TRANSIENT = frozenset({429, 500, 502, 503, 504})


class VaultError(RuntimeError):
    """Vault refused the request (bad session, invalid annotation, failed batch)."""


def _transient(exc: BaseException) -> bool:
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code in _TRANSIENT
    return isinstance(exc, httpx.TransportError)


class VaultClient:
    """Minimal Vault API client for the annotation flow. `http` carries the base URL (a FastAPI
    TestClient works too)."""

    def __init__(self, http: httpx.Client, *, prefix: str = "", attempts: int = 4) -> None:
        self.http = http
        self.prefix = prefix.rstrip("/")
        self.session_id: str | None = None
        self._send = retry(retry=retry_if_exception(_transient), wait=wait_random_exponential(multiplier=0.5, max=10),
                           stop=stop_after_attempt(attempts), reraise=True)(self._send_once)

    def _send_once(self, method: str, path: str, **kwargs: Any) -> dict:
        headers = {"Accept": "application/json"}
        if self.session_id:
            headers["Authorization"] = self.session_id
        response = self.http.request(method, f"{self.prefix}{path}", headers=headers, **kwargs)
        if response.status_code in _TRANSIENT:
            response.raise_for_status()
        body = response.json()
        if response.status_code >= 400 or body.get("responseStatus") != "SUCCESS":
            errors = body.get("errors") or [{"message": response.text[:200]}]
            raise VaultError(f"{method} {path}: {errors[0].get('message')}")
        return body

    def authenticate(self, username: str, password: str) -> str:
        body = self._send("POST", f"/api/{API_VERSION}/auth", data={"username": username, "password": password})
        self.session_id = body["sessionId"]
        return self.session_id

    def create_document(self, name: str, doc_type: str) -> str:
        """Create a document and return its version id ("<id>_0_1")."""
        body = self._send("POST", f"/api/{API_VERSION}/objects/documents",
                          data={"name__v": name, "type__v": doc_type, "lifecycle__v": "Promotional Piece"})
        return f"{body['id']}_0_1"

    def add_rendition(self, doc_version_id: str, filename: str, content: bytes, media_type: str) -> None:
        doc_id = doc_version_id.split("_")[0]
        self._send("POST", f"/api/{API_VERSION}/objects/documents/{doc_id}/renditions/viewable_rendition__v",
                   files={"file": (filename, content, media_type)})

    def create_annotations(self, annotations: list[dict]) -> list[str]:
        body = self._send("POST", BATCH_ENDPOINT, json=annotations)
        rows = body.get("data") or []
        failed = [r for r in rows if r.get("responseStatus") != "SUCCESS"]
        if failed or len(rows) != len(annotations):
            message = failed[0].get("errors", [{}])[0].get("message") if failed else "row count mismatch"
            raise VaultError(f"annotation batch rejected: {message}")
        return [r["id__sys"] for r in rows]

    def push_payload(self, payload: dict) -> dict:
        """Create the label anchors, then the piece links and notes that reference them."""
        anchor_ids: dict[str, str] = {}
        created: list[str] = []
        for batch in payload["batches"]:
            if "anchor_keys" in batch:
                ids = self.create_annotations(batch["annotations"])
                anchor_ids.update(zip(batch["anchor_keys"], ids, strict=True))
                created += ids
        for batch in payload["batches"]:
            if "anchor_keys" not in batch:
                created += self.create_annotations(resolve_references(batch["annotations"], anchor_ids))
        return {"anchors": anchor_ids, "annotation_ids": created}
