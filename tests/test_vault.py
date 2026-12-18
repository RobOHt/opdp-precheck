import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from precheck.agent import run_check
from precheck.models import Claim, Finding, Link, Report, RunInfo, anchor_id
from precheck.pieces import load_piece
from precheck.vault import VaultClient, VaultError, build_payload, label_text, resolve_references
from precheck.vault.mock import MockVaultStore, create_mock_vault_router
from precheck.vault.payload import MAX_BATCH, placeholder


def _report(piece, label) -> Report:
    claim_text = "75% of people (59 out of 79) experienced a response"
    start = piece.text.index(claim_text)
    claim = Claim(id="c1", text=claim_text, start=start, end=start + len(claim_text), page=0,
                  bbox=(72.0, 130.0, 330.0, 142.0), kind="efficacy")
    table = next(p for p in label.passages if p.kind == "table_row" and "Complete response" in p.text)
    quoted = Link(anchor=anchor_id(label.setid, label.version, table.id), passage_id=table.id,
                  section_id=table.section_id, section_title="14 CLINICAL STUDIES", rank=1, score=9.0,
                  quote="Complete response, n (%)")
    retrieval_only = quoted.model_copy(update={"rank": 2, "quote": None})
    findings = [
        Finding(id="f1", claim_id="c1", verdict="overstated", categories=["EFF"], severity="must_fix",
                message="No complete responses were observed.", measurements=[], evidence=[quoted, retrieval_only]),
        Finding(id="f2", claim_id=None, verdict="indication_incomplete", categories=["IND"], severity="review",
                message="The indication leaves out the weight limit.", measurements=[], evidence=[]),
    ]
    run = RunInfo(run_id="r", pipeline_version="t", mode="rules", provider=None, model=None,
                  started_at="2026-01-01T00:00:00+00:00", duration_ms=1, llm_calls=0, cost_usd=None, steps=[])
    return Report(run=run, piece_id=piece.id, label={"setid": label.setid, "version": label.version}, claims=[claim],
                  findings=findings, summary={})


@pytest.fixture()
def piece(piece_pdf):
    return load_piece(piece_pdf, ocr="never")


def test_payload_shape_and_coordinates(piece, label):
    payload = build_payload(_report(piece, label), piece, label, piece_doc_version_id="2_0_1",
                            label_doc_version_id="1_0_1")
    anchors, annotations = payload["batches"][0], payload["batches"][1]
    assert anchors["name"] == "label_anchors" and len(anchors["annotations"]) == 1  # retrieval links make no anchor
    anchor = anchors["annotations"][0]
    text, _ = label_text(label)
    mark = anchor["placemark"]
    assert text[mark["text_start_index__sys"]:mark["text_end_index__sys"]] == "Complete response, n (%)"
    assert anchor["anchor_name__sys"].startswith("14 Complete response")
    link, claim_note, piece_note = annotations["annotations"]
    assert link["type__sys"] == "document_link__sys" and link["placemark"]["page_number__sys"] == 1
    coords = link["placemark"]["coordinates__sys"]
    block = next(b for b in piece.blocks if "75% of people" in b.text)
    assert len(coords) == 8 and coords[1] == pytest.approx(792 - block.bbox[1], abs=0.01)  # origin bottom left
    assert link["references"][0]["annotation__sys"] == placeholder(anchors["anchor_keys"][0])
    assert claim_note["type__sys"] == "note__sys" and "overstated" in claim_note["comment__sys"]
    assert piece_note["placemark"]["type__sys"] == "sticky__sys"


def test_resolve_references_requires_created_anchors(piece, label):
    payload = build_payload(_report(piece, label), piece, label, piece_doc_version_id="2_0_1",
                            label_doc_version_id="1_0_1")
    annotations = payload["batches"][1]["annotations"]
    key = payload["batches"][0]["anchor_keys"][0]
    resolved = resolve_references(annotations, {key: "555"})
    assert resolved[0]["references"][0]["annotation__sys"] == "555"
    assert annotations[0]["references"][0]["annotation__sys"].startswith("{{anchor:")  # input untouched
    with pytest.raises(KeyError):
        resolve_references(annotations, {})


@pytest.fixture()
def vault():
    store = MockVaultStore()
    app = FastAPI()
    app.include_router(create_mock_vault_router(store), prefix="/mock-vault")
    return VaultClient(TestClient(app), prefix="/mock-vault"), store


def test_round_trip_through_the_mock_vault(vault, piece, label, piece_pdf):
    client, store = vault
    with pytest.raises(VaultError):
        client.authenticate("demo", "wrong")
    client.authenticate("demo", "demo")
    label_doc = client.create_document("NIKTIMVO PI v5", "Reference Document")
    piece_doc = client.create_document("Promotional piece", "Promotional Piece")
    client.add_rendition(piece_doc, "piece.pdf", piece_pdf.read_bytes(), "application/pdf")
    report = run_check(piece, label, mode="rules")
    payload = build_payload(report, piece, label, piece_doc_version_id=piece_doc, label_doc_version_id=label_doc)
    result = client.push_payload(payload)
    total = sum(len(b["annotations"]) for b in payload["batches"])
    assert len(result["annotation_ids"]) == total == len(store.annotations)
    links = [a for a in store.annotations.values() if a["type__sys"] == "document_link__sys"]
    assert links and all(store.annotations[r["annotation__sys"]]["type__sys"] == "anchor__sys"
                         for link in links for r in link["references"])
    listed = client._send("GET", f"/api/v26.3/objects/documents/{piece_doc.split('_')[0]}/versions/0/1/annotations")
    assert len(listed["data"]) == sum(a["document_version_id__sys"] == piece_doc for a in store.annotations.values())


def test_mock_vault_rejects_invalid_annotations(vault):
    client, _ = vault
    client.authenticate("demo", "demo")
    doc = client.create_document("Piece", "Promotional Piece")
    bad_link = {"type__sys": "document_link__sys", "document_version_id__sys": doc,
                "placemark": {"type__sys": "text__sys", "page_number__sys": 1, "coordinates__sys": [1, 2, 3]},
                "references": [{"type__sys": "anchor__sys", "document_version_id__sys": doc, "annotation__sys": "999"}]}
    with pytest.raises(VaultError, match="annotation batch rejected"):
        client.create_annotations([bad_link])
    response = client.http.post("/mock-vault/api/v26.3/objects/documents/annotations/batch",
                                json=[bad_link] * (MAX_BATCH + 1), headers={"Authorization": client.session_id})
    assert response.status_code == 400 and response.json()["errors"][0]["type"] == "EXCEEDS_BATCH_LIMIT"
    response = client.http.post("/mock-vault/api/v26.3/objects/documents/annotations/batch", json=[bad_link])
    assert response.status_code == 401
