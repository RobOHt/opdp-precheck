import pytest
from pydantic import ValidationError

from precheck.models import Claim, Finding, Measurement, anchor_id
from precheck.text import FoldedText, contains_verbatim, fold, normalize_ws


def test_models_forbid_extra_keys():
    with pytest.raises(ValidationError):
        Measurement(check="numbers_match", status="pass", detail="ok", extra="nope")


def test_finding_defaults_are_independent():
    a = Finding(id="f1", claim_id=None, verdict="risk_omitted", categories=["RISK"], severity="review",
                message="m", measurements=[], evidence=[])
    b = a.model_copy(deep=True)
    a.omitted.append("5.1 Infusion-Related Reactions")
    assert b.omitted == [] and a.suggestion is None


def test_claim_round_trips_through_json():
    claim = Claim(id="c1", text="75% of people", start=3, end=16, page=0, bbox=(1.0, 2.0, 3.0, 4.0), kind="efficacy")
    assert Claim.model_validate_json(claim.model_dump_json()) == claim


def test_anchor_id_format():
    assert anchor_id("abc", 5, "LINK_x#p3") == "abc:v5:LINK_x#p3"


def test_fold_normalizes_quotes_dashes_marks_and_case():
    assert fold("“Niktimvo™” — graft‑versus‑host\n disease") == '"niktimvo" - graft-versus-host disease'
    assert normalize_ws("  a \n\t b ") == "a b"


def test_folded_text_maps_matches_back_to_the_original():
    original = "The median time to first\nresponse was 1.5 months (range, 0.9 to 5.1 months)."
    span = FoldedText(original).find("first response WAS 1.5 months")
    assert span is not None
    start, end = span
    assert original[start:end] == "first\nresponse was 1.5 months"


def test_contains_verbatim_rejects_paraphrase():
    passage = "Complete response, n (%) | NIKTIMVO (N = 79): 0 (0%)"
    assert contains_verbatim(passage, "complete response, n (%)")
    assert not contains_verbatim(passage, "no complete responses")
