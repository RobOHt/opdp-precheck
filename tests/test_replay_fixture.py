"""A real model run on the fixture piece, recorded once with the Claude CLI and replayed strictly.

The responses live in tests/fixtures/llm_cache. Any change to a prompt, the fixture piece or the fixture
label changes the request keys and makes this test fail with ReplayMiss; re-record with
`PRECHECK_RECORD=1 python -m pytest tests/test_replay_fixture.py` (uses the claude CLI, about one cent).
"""
import os

import pytest
from conftest import FIXTURES

from precheck.agent import run_check
from precheck.llm import ClaudeCLIProvider, ReplayProvider
from precheck.pieces import load_piece
from precheck.text import contains_verbatim

CACHE = FIXTURES / "llm_cache"
MODEL = "claude-haiku-5-5"


def provider() -> ReplayProvider:
    if os.environ.get("PRECHECK_RECORD") == "1":
        return ReplayProvider(ClaudeCLIProvider(MODEL), CACHE)
    return ReplayProvider(None, CACHE, strict=True, model=MODEL)


@pytest.fixture()
def report(piece_pdf, label):
    return run_check(load_piece(piece_pdf, ocr="never"), label, mode="llm", provider=provider())


def test_recorded_run_replays_without_a_model(report):
    if os.environ.get("PRECHECK_RECORD") != "1":
        assert report.run.provider == "replay" and report.run.llm_calls >= 3


def test_recorded_judgments_cite_verbatim_label_text(report, label):
    passages = {p.id: p.text for p in label.passages}
    quoted = [link for f in report.findings for link in f.evidence if link.quote]
    assert quoted and all(contains_verbatim(passages[link.passage_id], link.quote) for link in quoted)


def test_recorded_run_flags_the_speed_and_durability_claim(report):
    claims = {c.id: c.text for c in report.claims}
    fast = next(f for f in report.findings if f.claim_id and "fast and lasting" in claims[f.claim_id])
    assert fast.verdict in ("overstated", "unsupported") and "EFF" in fast.categories
    assert any(link.section_id == "LINK_cs" and link.quote for link in fast.evidence)
