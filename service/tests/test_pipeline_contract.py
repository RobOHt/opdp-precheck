"""The service against the real precheck library: shapes, the adapter, and a push into precheck's mock Vault.

These tests skip when the library (or the pinned NIKTIMVO label XML) is not available, so the rest of the
suite still runs while precheck is being built.
"""

from __future__ import annotations

import shutil
from collections.abc import Iterator
from pathlib import Path
from typing import Any, cast

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from service.app.pipeline import PrecheckPipeline, VaultPayload
from service.app.runtime import Services
from service.app.schemas import ReportOut
from service.app.settings import Settings
from service.tests.fakes import FAKE_SETID, label_document, piece_document, report_document

pytestmark = pytest.mark.precheck

REPO = Path(__file__).resolve().parents[2]
NIKTIMVO_XML = REPO / "data" / "raw" / "labels" / FAKE_SETID / "v5.xml"
CLAIMS = (
    "NIKTIMVO is the first and only treatment for chronic GVHD that works fast.",
    "75% of patients responded by Cycle 7 Day 1.",
    "NIKTIMVO is safe and well tolerated.",
)


def _pdf(lines: tuple[str, ...]) -> bytes:
    pymupdf = pytest.importorskip("pymupdf")
    document = pymupdf.open()
    page = document.new_page()
    for n, line in enumerate(lines):
        page.insert_text((72, 96 + 24 * n), line, fontsize=11)
    data: bytes = document.tobytes()
    document.close()
    return data


@pytest.fixture
def precheck_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """An isolated data directory holding the pinned label XML; precheck works offline inside it."""
    pytest.importorskip("precheck.labels")
    if not NIKTIMVO_XML.exists():
        pytest.skip("the NIKTIMVO v5 SPL XML is not downloaded (data/raw is not committed)")
    target = tmp_path / "data" / "raw" / "labels" / FAKE_SETID
    target.mkdir(parents=True)
    shutil.copy(NIKTIMVO_XML, target / "v5.xml")
    monkeypatch.setenv("PRECHECK_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("PRECHECK_OFFLINE", "1")
    monkeypatch.delenv("PRECHECK_EMBEDDINGS", raising=False)
    return tmp_path / "data"


def test_the_fake_pipeline_speaks_precheck_shapes() -> None:
    models = pytest.importorskip("precheck.models")
    piece = piece_document(b"%PDF-1.7 fake", "fake.pdf", "application/pdf")
    label = label_document(FAKE_SETID, 5)
    report = report_document(piece, label, "rules", 0)

    models.Piece.model_validate(piece)
    models.Label.model_validate(label)
    models.Report.model_validate(report)
    ReportOut.model_validate(report)


def test_the_adapter_runs_the_real_pipeline(settings: Settings, precheck_data: Path) -> None:
    pytest.importorskip("precheck.agent")
    pipeline = PrecheckPipeline(settings)

    ingested = pipeline.ingest_piece(_pdf(CLAIMS), "claims.pdf", "application/pdf")
    assert len(ingested.page_images) == len(ingested.document["pages"]) == 1
    assert ingested.page_images[0][:3] == b"\xff\xd8\xff"
    assert ingested.document["pages"][0]["image"] is None
    assert "first and only" in ingested.document["text"]

    label = pipeline.load_label(FAKE_SETID, 5)
    assert (label["setid"], label["version"]) == (FAKE_SETID, 5)
    assert pipeline.embed_passages([p["text"] for p in label["passages"][:2]]) is None

    events: list[dict[str, Any]] = []
    report = pipeline.run_check(
        ingested.document, label, mode="rules", max_llm_calls=0, on_event=events.append, before_model_call=lambda: None
    )
    ReportOut.model_validate(report)
    assert report["run"]["mode"] == "rules" and report["run"]["llm_calls"] == 0
    assert {e["node"] for e in events} >= {"extract", "retrieve", "measure", "assemble"}

    payload = pipeline.build_vault_payload(
        report, ingested.document, label, piece_doc_version_id="1_0_1", label_doc_version_id="2_0_1"
    )
    assert len(payload.anchor_keys) == len(payload.label_annotations)
    resolved = pipeline.resolve_anchor_references(
        payload.piece_annotations, {key: f"id-{n}" for n, key in enumerate(payload.anchor_keys)}
    )
    assert "{{anchor:" not in str(resolved)
    rendition = pipeline.label_rendition(label)
    assert rendition.media_type == "text/plain" and rendition.data


def test_vault_payload_splits_precheck_batches() -> None:
    document = {
        "batches": [
            {"name": "label_anchors", "annotations": [{"a": 1}], "anchor_keys": ["k1"]},
            {"name": "label_anchors_2", "annotations": [{"a": 2}], "anchor_keys": ["k2"]},
            {"name": "piece_annotations", "annotations": [{"p": 1}, {"p": 2}]},
        ]
    }
    payload = VaultPayload.from_document(document)
    assert payload.label_annotations == [{"a": 1}, {"a": 2}]
    assert payload.anchor_keys == ["k1", "k2"]
    assert payload.piece_annotations == [{"p": 1}, {"p": 2}]
    assert payload.document is document


@pytest.fixture
def mock_vault() -> Iterator[tuple[TestClient, Any]]:
    mock = pytest.importorskip("precheck.vault.mock")
    store = mock.MockVaultStore()
    app = FastAPI()
    app.include_router(mock.create_mock_vault_router(store), prefix="/mock-vault")
    with TestClient(app) as client:
        yield client, store


def test_a_real_check_pushes_into_precheck_s_mock_vault(
    client: TestClient,
    services: Services,
    precheck_data: Path,
    mock_vault: tuple[TestClient, Any],
) -> None:
    pytest.importorskip("precheck.agent")
    vault_client, store = mock_vault
    services.pipeline = PrecheckPipeline(services.settings)
    services.settings = services.settings.model_copy(
        update={
            "vault_base_url": "http://testserver/mock-vault",
            "vault_username": "demo",
            "vault_password": SecretStr("demo"),
        }
    )
    services.vault_http = cast(httpx.Client, vault_client)  # TestClient speaks the httpx.Client interface

    piece = client.post("/v1/pieces", files={"file": ("claims.pdf", _pdf(CLAIMS), "application/pdf")}).json()
    body = {"piece_id": piece["piece_id"], "label": {"setid": FAKE_SETID, "version": 5}, "mode": "rules"}
    check_id = client.post("/v1/checks", json=body).json()["check_id"]
    check = client.get(f"/v1/checks/{check_id}").json()
    assert check["status"] == "succeeded", check["error"]
    report = client.get(f"/v1/checks/{check_id}/report").json()
    assert report["claims"], "the rules extractor should find the claims"

    client.post(f"/v1/checks/{check_id}/vault-push")
    push = client.get(f"/v1/checks/{check_id}/vault-push").json()

    assert push["status"] == "succeeded", push["error"]
    assert len(store.documents) == 2
    assert set(store.renditions) == {
        push["piece_document_version_id"].split("_")[0],
        push["label_document_version_id"].split("_")[0],
    }
    assert len(store.annotations) == push["anchors_created"] + push["annotations_created"]
    assert push["annotations_created"] >= 1
