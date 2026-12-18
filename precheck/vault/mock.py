"""An in-memory mock of the Vault API surface the export uses, as a FastAPI APIRouter.

Endpoints (under `/api/v26.3`): session auth, create document, add a rendition, create annotations in a
batch, and list a document version's annotations. Responses use Vault's envelope (`responseStatus`,
`data`, `errors`). The batch endpoint validates each annotation the way the export relies on: known type,
an existing document version, the fields each type needs, rectangles of 8 coordinates, and references to
anchors that exist on the referenced document version.

Mount it in any FastAPI app: `app.include_router(create_mock_vault_router(), prefix="/mock-vault")`.
"""
from __future__ import annotations

import itertools
import secrets
import threading
from dataclasses import dataclass, field
from typing import Annotated, Any

from fastapi import APIRouter, File, Form, Header, Request, UploadFile
from fastapi.responses import JSONResponse

from .payload import API_VERSION, MAX_BATCH

ANNOTATION_TYPES = frozenset({"anchor__sys", "document_link__sys", "note__sys"})
Session = Annotated[str | None, Header(alias="Authorization")]


@dataclass
class MockVaultStore:
    username: str = "demo"
    password: str = "demo"
    sessions: set[str] = field(default_factory=set)
    documents: dict[str, dict] = field(default_factory=dict)        # doc id -> fields
    renditions: dict[str, dict[str, bytes]] = field(default_factory=dict)
    annotations: dict[str, dict] = field(default_factory=dict)      # annotation id -> annotation
    _ids: itertools.count = field(default_factory=lambda: itertools.count(101))
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def next_id(self) -> int:
        with self._lock:
            return next(self._ids)

    def version_exists(self, version_id: str) -> bool:
        doc = self.documents.get(version_id.split("_")[0])
        return doc is not None and version_id == (
            f"{version_id.split('_')[0]}_{doc['major_version_number__v']}_{doc['minor_version_number__v']}")


def _fail(status: int, kind: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status,
                        content={"responseStatus": "FAILURE", "errors": [{"type": kind, "message": message}]})


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _annotation_errors(item: Any, store: MockVaultStore) -> list[str]:
    if not isinstance(item, dict):
        return ["annotation must be an object"]
    errors: list[str] = []
    kind = item.get("type__sys")
    version = item.get("document_version_id__sys")
    if kind not in ANNOTATION_TYPES:
        errors.append(f"type__sys must be one of {sorted(ANNOTATION_TYPES)}")
    if not isinstance(version, str) or not store.version_exists(version):
        errors.append("document_version_id__sys does not name an existing document version")
    placemark = item.get("placemark")
    if not isinstance(placemark, dict) or "type__sys" not in placemark:
        return [*errors, "placemark with type__sys is required"]
    coords = placemark.get("coordinates__sys")
    if coords is not None and not (isinstance(coords, list) and all(_is_number(v) for v in coords)):
        errors.append("coordinates__sys must be a list of numbers")
    if kind == "anchor__sys":
        if not item.get("anchor_name__sys") or len(item["anchor_name__sys"]) > 140:
            errors.append("anchor_name__sys is required (at most 140 characters)")
        has_text = (_is_number(placemark.get("text_start_index__sys"))
                    and _is_number(placemark.get("text_end_index__sys")))
        if not has_text and coords is None:
            errors.append("anchor placemark needs text indices or coordinates")
    elif kind == "document_link__sys":
        if not item.get("title__sys"):
            errors.append("title__sys is required")
        if not _is_number(placemark.get("page_number__sys")):
            errors.append("placemark.page_number__sys is required")
        if not coords or len(coords) % 8:
            errors.append("coordinates__sys needs 8 numbers per rectangle")
        refs = item.get("references")
        if not isinstance(refs, list) or not refs:
            errors.append("references must list at least one anchor")
        else:
            for ref in refs:
                target = store.annotations.get(str(ref.get("annotation__sys")))
                if (ref.get("type__sys") != "anchor__sys" or target is None or target["type__sys"] != "anchor__sys"
                        or target["document_version_id__sys"] != ref.get("document_version_id__sys")):
                    errors.append(f"reference {ref.get('annotation__sys')!r} is not an anchor on that document version")
    elif kind == "note__sys" and not item.get("comment__sys"):
        errors.append("comment__sys is required")
    return errors


def create_mock_vault_router(store: MockVaultStore | None = None) -> APIRouter:
    """A fresh router with its own in-memory store (pass one to inspect it from tests)."""
    vault = store or MockVaultStore()
    router = APIRouter(prefix=f"/api/{API_VERSION}", tags=["mock-vault"])
    router.store = vault  # type: ignore[attr-defined]

    def authorized(session: str | None) -> bool:
        return session is not None and session in vault.sessions

    @router.post("/auth")
    def auth(username: Annotated[str, Form()], password: Annotated[str, Form()]) -> Any:
        if username != vault.username or password != vault.password:
            return _fail(401, "USERNAME_OR_PASSWORD_INCORRECT", "Authentication failed for user")
        session = secrets.token_hex(16)
        vault.sessions.add(session)
        return {"responseStatus": "SUCCESS", "sessionId": session}

    @router.post("/objects/documents")
    def create_document(name__v: Annotated[str, Form()], type__v: Annotated[str, Form()],
                        authorization: Session = None, lifecycle__v: Annotated[str, Form()] = "") -> Any:
        if not authorized(authorization):
            return _fail(401, "INVALID_SESSION_ID", "Invalid or expired session ID")
        doc_id = str(vault.next_id())
        vault.documents[doc_id] = {"name__v": name__v, "type__v": type__v, "lifecycle__v": lifecycle__v,
                                   "major_version_number__v": 0, "minor_version_number__v": 1}
        return {"responseStatus": "SUCCESS", "id": int(doc_id)}

    @router.post("/objects/documents/{doc_id}/renditions/{rendition_type}")
    async def add_rendition(doc_id: str, rendition_type: str, file: Annotated[UploadFile, File()],
                            authorization: Session = None) -> Any:
        if not authorized(authorization):
            return _fail(401, "INVALID_SESSION_ID", "Invalid or expired session ID")
        if doc_id not in vault.documents:
            return _fail(404, "INVALID_DATA", f"document {doc_id} not found")
        vault.renditions.setdefault(doc_id, {})[rendition_type] = await file.read()
        return {"responseStatus": "SUCCESS"}

    @router.post("/objects/documents/annotations/batch")
    async def create_annotations(request: Request, authorization: Session = None) -> Any:
        if not authorized(authorization):
            return _fail(401, "INVALID_SESSION_ID", "Invalid or expired session ID")
        try:
            items = await request.json()
        except ValueError:
            return _fail(400, "MALFORMED_URL", "body must be a JSON array of annotations")
        if not isinstance(items, list) or not items:
            return _fail(400, "INVALID_DATA", "body must be a non-empty JSON array of annotations")
        if len(items) > MAX_BATCH:
            return _fail(400, "EXCEEDS_BATCH_LIMIT", f"a batch holds at most {MAX_BATCH} annotations")
        rows = []
        for item in items:
            errors = _annotation_errors(item, vault)
            if errors:
                rows.append({"responseStatus": "FAILURE",
                             "errors": [{"type": "INVALID_DATA", "message": e} for e in errors]})
                continue
            annotation_id = str(vault.next_id())
            vault.annotations[annotation_id] = {**item, "id__sys": annotation_id}
            rows.append({"responseStatus": "SUCCESS", "id__sys": annotation_id,
                         "document_version_id__sys": item["document_version_id__sys"]})
        return {"responseStatus": "SUCCESS", "data": rows}

    @router.get("/objects/documents/{doc_id}/versions/{major}/{minor}/annotations")
    def list_annotations(doc_id: str, major: int, minor: int, authorization: Session = None) -> Any:
        if not authorized(authorization):
            return _fail(401, "INVALID_SESSION_ID", "Invalid or expired session ID")
        version_id = f"{doc_id}_{major}_{minor}"
        data = [a for a in vault.annotations.values() if a["document_version_id__sys"] == version_id]
        return {"responseStatus": "SUCCESS", "data": data}

    return router
