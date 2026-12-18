"""Measurement checks on phrasing quoted in OPDP letters."""
import pytest

from precheck.checks import CheckContext, LabelFacts, run_measurements
from precheck.checks.measures import (
    absolute_safety,
    comparative_without_h2h,
    exclusivity_language,
    numbers_match,
    population_scope,
    pro_claim,
    responder_subset,
    superlatives,
    timing_claim,
    weak_evidence_terms,
)
from precheck.checks.numbers import extract
from precheck.retrieve import LabelIndex


@pytest.fixture(scope="module")
def facts(label):
    return LabelFacts.from_label(label)


@pytest.fixture(scope="module")
def index(label):
    return LabelIndex(label)


def ctx_for(claim, index, facts):
    hits = index.search(claim, 5)
    return CheckContext(passages=[h.passage.text for h in hits], passage_ids=[h.passage.id for h in hits], label=facts)


def test_numbers_extract_normalizes_units():
    facts = extract("75% of people (59 out of 79) for at least 1 year; 88.2 pounds")
    kinds = {(f.kind, f.value, f.unit) for f in facts}
    assert {("percent", 75.0, "%"), ("count", 59.0, ""), ("count", 79.0, ""), ("percent", 74.7, "%"),
            ("duration", 365.25, "day"), ("weight", 40.0, "kg")} <= kinds
    assert [f.value for f in extract("range, 0.9 to 5.1 months")] == [27.39, 155.23]
    assert extract("More than half (60%)")[0].value == 60.0  # "more than half" is a hedge, not 50%
    assert extract("Call 1-800-FDA-1088") == []


def test_numbers_match_passes_when_the_label_states_the_figures(index, facts):
    claim = "75% of people (59 out of 79) experienced a response"
    m = numbers_match(claim, ctx_for(claim, index, facts))
    assert m.status == "pass" and '"75%"' in m.detail


def test_numbers_match_flags_figures_the_label_does_not_state(index, facts):
    claim = "Of the people who responded to treatment, half saw their first response in 6 weeks or less"
    m = numbers_match(claim, ctx_for(claim, index, facts))
    assert m.status == "flag" and '"6 weeks"' in m.detail


def test_numbers_match_accepts_equivalent_units(index, facts):
    for claim in ("The time to first response ranged from 4 weeks to 22 weeks.",
                  "More than half (60%) of the people who showed a response continued to respond for at least 1 year"):
        assert numbers_match(claim, ctx_for(claim, index, facts)).status in ("pass", "info")


def test_exclusivity_language(index, facts):
    for claim in ("Niktimvo is the FIRST and ONLY treatment that takes a different approach",
                  "LUCEMYRA IS THE ONLY FDA-APPROVED, NONOPIOID MEDICINE",
                  "FIRST APPROVED CROHN'S DISEASE THERAPY THAT MET ENDOSCOPIC SUPERIORITY ENDPOINTS"):
        assert exclusivity_language(claim, ctx_for(claim, index, facts)).status == "flag"
    claim = "Of the people who responded, half saw their first response in 6 weeks"
    assert exclusivity_language(claim, ctx_for(claim, index, facts)) is None
    m = exclusivity_language("is the FIRST and ONLY treatment", ctx_for("first", index, facts))
    assert m.detail.count('"') == 2  # overlapping matches are reported once, as the longest phrase


def test_absolute_safety_respects_negation(index, facts):
    assert absolute_safety("Demonstrated safety profile in studies", ctx_for("safety", index, facts)).status == "flag"
    claim = "It is not known if Niktimvo is safe and effective in children"
    assert absolute_safety(claim, ctx_for(claim, index, facts)) is None


def test_superlatives_and_curative_language(index, facts):
    claim = "HEALING IS POSSIBLE with the most powerful treatment"
    assert superlatives(claim, ctx_for(claim, index, facts)).status == "flag"


def test_timing_claim_reports_label_time_points(index, facts):
    claim = "Niktimvo may offer fast and lasting responses"
    ctx = ctx_for(claim, index, facts)
    m = timing_claim(claim, ctx)
    assert m.status == "flag" and "median time to first response was 1.5 months" in m.detail
    assert any(pid.startswith("LINK_cs") for pid in ctx.related) or any("LINK_cs" in p for p in ctx.passage_ids)


def test_comparative_needs_a_comparator_in_the_label(index, facts):
    claim = "~2X MORE PATIENTS ON SKYRIZI DEMONSTRATED ENDOSCOPIC REMISSION VS STELARA AT WEEK 48"
    m = comparative_without_h2h(claim, ctx_for(claim, index, facts))
    assert m.status == "flag" and "STELARA" in m.detail
    claim = "Is your chronic graft-versus-host disease (GVHD) holding you back?"
    assert comparative_without_h2h(claim, ctx_for(claim, index, facts)) is None


def test_responder_subset(index, facts):
    for claim in ("More than half (60%) of the people who showed a response to Niktimvo continued to respond",
                  "84% (57/68) of patients who achieved a CR did not have an RC"):
        assert responder_subset(claim, ctx_for(claim, index, facts)).status == "flag"


def test_population_scope_against_the_indication(index, facts):
    claim = "people who weigh at least 88.2 pounds (40 kg) and received at least two prior treatments"
    assert population_scope(claim, ctx_for(claim, index, facts)).status == "pass"
    claim = "for adults with mild chronic GVHD as a first-line treatment"
    m = population_scope(claim, ctx_for(claim, index, facts))
    assert m.status == "flag" and '"mild"' in m.detail and '"first-line"' in m.detail


def test_pro_claim(index, facts):
    for claim in ("Is your chronic graft-versus-host disease (GVHD) holding you back?",
                  "Give your patients the chance for 100% migraine freedom for a month or more"):
        assert pro_claim(claim, ctx_for(claim, index, facts)).status == "flag"


def test_weak_evidence_in_the_claim_or_the_label_passage(index, facts):
    claim = "Patients reported >2x THE AMOUNT OF MONTHLY GOOD DAYS (post hoc analysis)"
    assert "post hoc" in weak_evidence_terms(claim, ctx_for(claim, index, facts)).detail
    claim = "44 out of 79 people who received Niktimvo (56%) reported improvement in symptom bother"
    m = weak_evidence_terms(claim, ctx_for(claim, index, facts))
    assert m.status == "flag" and "exploratory" in m.detail


def test_run_measurements_order_and_applicability(index, facts):
    claim = "Niktimvo may offer fast and lasting responses"
    assert [m.check for m in run_measurements(claim, ctx_for(claim, index, facts))] == ["timing_claim"]
