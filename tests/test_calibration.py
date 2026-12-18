"""Precision calibration: number anchored retrieval, the severity rubric, and the specificity metrics."""
import pytest

from precheck.agent import run_check
from precheck.agent.graph import _verdict_and_severity
from precheck.agent.judge import Evidence, Judgment
from precheck.checks import LabelFacts
from precheck.checks.anchors import anchor_passages, trial_names
from precheck.eval.metrics import _control_summary, _split_summary, split_of
from precheck.pieces import piece_from_text
from precheck.retrieve import LabelIndex

ORR_ROW = "Overall response rate, n (%)"


@pytest.fixture(scope="module")
def facts(label):
    return LabelFacts.from_label(label)


def _texts(label, ids):
    by_id = {p.id: p.text for p in label.passages}
    return [by_id[i] for i in ids]


def test_anchors_add_passages_that_state_the_claims_figures(label, facts):
    claim = "75% of people (59 out of 79) experienced a response"
    retrieved = [h.passage.id for h in LabelIndex(label).search(claim, 1)]
    anchors = anchor_passages(claim, facts, exclude=retrieved)
    assert anchors and all(a not in retrieved for a in anchors)
    assert any(ORR_ROW in text or "Partial response" in text for text in _texts(label, anchors))


def test_anchors_ignore_bare_counts_and_unknown_figures(label, facts):
    assert anchor_passages("Treatment helped 44 people", facts) == []          # a lone count is too weak
    assert anchor_passages("Responses in 91% of patients", facts) == []         # the label never says 91%
    assert anchor_passages("Patients felt better", facts) == []


def test_anchors_follow_trial_names(label, facts):
    assert trial_names("In AGAVE-201 and Study 2, responses...") == ["AGAVE-201", "Study 2"]
    anchors = anchor_passages("Results from AGAVE-201 support use", facts)
    assert anchors and all("AGAVE-201" in text for text in _texts(label, anchors))


def _judgment(verdict, severity=None, evidence=True):
    return Judgment(claim_id="c1", verdict=verdict, severity=severity, message="m",
                    evidence=[Evidence(passage="P1", quote="q")] if evidence else [])


@pytest.mark.parametrize(("verdict", "severity", "has_evidence", "expected"), [
    ("supported", "review", True, ("supported", "pass")),             # a supported claim is always pass
    ("supported", None, False, ("unsupported", "review")),            # support that could not be verified
    ("overstated", "review", True, ("overstated", "review")),         # accurate but could mislead in context
    ("overstated", "must_fix", True, ("overstated", "must_fix")),
    ("unsupported", None, True, ("unsupported", "must_fix")),         # rules mode gives no severity
    ("unsupported", "must_fix", False, ("unsupported", "review")),    # never must fix without evidence
    ("overstated", "pass", True, ("overstated", "review")),           # inconsistent pass is read as review
    ("needs_other_reference", "must_fix", True, ("needs_other_reference", "review")),
])
def test_severity_rubric_within_the_evidence_rules(verdict, severity, has_evidence, expected):
    result = _verdict_and_severity(_judgment(verdict, severity), has_evidence)
    assert result[:2] == expected


def test_judgment_normalizes_severity_strings():
    assert Judgment(claim_id="c1", verdict="Overstated", severity="Must Fix", message="m").severity == "must_fix"
    assert Judgment(claim_id="c1", verdict="overstated", severity="high", message="m").severity is None


def test_piece_checks_can_be_skipped_for_single_claims(label):
    piece = piece_from_text("75% of people (59 out of 79) experienced a response")
    report = run_check(piece, label, mode="rules", claims=[piece.text], piece_checks=False)
    assert "risk" not in report.run.steps and all(f.claim_id for f in report.findings)


def test_control_summary_reports_both_specificities():
    rows = [{"kind": "label_faithful", "verdict": "supported", "severity": "pass"},
            {"kind": "label_faithful", "verdict": "overstated", "severity": "review"},
            {"kind": "repaired_pair", "verdict": "overstated", "severity": "must_fix"},
            {"kind": "repaired_pair", "error": "label not available"}]
    summary = _control_summary(rows)
    assert (summary["n"], summary["supported_pass"], summary["no_must_fix"]) == (4, 1, 2)
    assert summary["specificity"] == 0.25 and summary["specificity_no_must_fix"] == 0.5
    assert summary["by_kind"]["repaired_pair"]["no_must_fix"] == 0


def test_split_summary_keeps_dev_and_test_apart():
    assert (split_of("2025-12-31"), split_of("2026-01-01")) == ("dev", "test")
    letters = [{"letter_id": "a", "split": "dev", "exhibits": 2, "flags": 4, "unconfirmed_flags": 2,
                "must_fix": 3, "unconfirmed_must_fix": 1},
               {"letter_id": "b", "split": "test", "exhibits": 1, "flags": 9, "unconfirmed_flags": 9,
                "must_fix": 9, "unconfirmed_must_fix": 9}]
    records = [{"letter_id": "a", "kind": "claim", "unit": True, "matched": True, "caught": True,
                "category_overlap": True},
               {"letter_id": "b", "kind": "claim", "unit": True, "matched": False, "caught": False,
                "category_overlap": False}]
    controls = [{"split": "dev", "kind": "label_faithful", "verdict": "supported", "severity": "pass"}]
    dev = _split_summary(records, letters, controls, "dev")
    assert dev["claims"]["caught"] == 1 and dev["must_fix_per_piece"] == 1.5
    assert dev["unconfirmed_must_fix_per_piece"] == 0.5 and dev["controls"]["n"] == 1
    test = _split_summary(records, letters, controls, "test")
    assert test["claims"]["caught"] == 0 and test["controls"]["n"] == 0


def test_long_claims_are_also_searched_part_by_part(label):
    from precheck.retrieve.index import CLAIM_LIMIT, claim_parts

    claim = ("In AGAVE-201, 75% of people (59 out of 79) had a response by Cycle 7 Day 1. Infusion-related "
             "reactions can happen during treatment, so your healthcare provider will monitor you. Use effective "
             "contraception during treatment and for 30 days after the last dose.")
    assert len(claim_parts(claim)) == 3 and claim_parts("A short claim. Two parts.") == []
    index = LabelIndex(label)
    hits = index.search_claim(claim, 5)
    assert 5 < len(hits) <= CLAIM_LIMIT and [h.rank for h in hits] == list(range(1, len(hits) + 1))
    sections = {h.passage.section_id for h in hits}
    assert {"LINK_cs", "LINK_wp1", "LINK_wp2"} <= sections   # each part found its own section


def test_percent_in_a_claim_matches_a_bare_number_under_a_percent_heading():
    from precheck.checks.measures import PassageFacts
    from precheck.checks.numbers import all_numbers, extract

    row = "Table 4 | ACR 50 Response | BIMZELX N=267 n (%): 116 (43.4) | Placebo N=133 n (%): 9 (6.8)"
    passage = PassageFacts("p", row, tuple(extract(row)), frozenset(all_numbers(row)), percent_column=True)
    assert passage.states(extract("43.4% of people taking it had an ACR50 response")[0])
    plain = PassageFacts("q", row, tuple(extract(row)), frozenset(all_numbers(row)), percent_column=False)
    assert not plain.states(extract("43.4% of people")[0])


def test_units_given_as_headings():
    from precheck.checks.numbers import extract, percent_heading, time_headings

    assert percent_heading("Overall response rate, n (%) | 35 (49)")
    assert percent_heading("Body Weight | % change from Week 36 at Week 88 | 14.0 | -5.5")
    assert not percent_heading("ORR 43% (95% CI: 34, 53)") and not percent_heading("rose by 5 %")
    assert time_headings("OS | Median in months (95% CI) | 7.4 (6.7, 8.2)") == {"month"}
    assert time_headings("Median (months, 95% CI) | 63.9 (52.4, 71.0)") == {"month"}
    assert time_headings("Time to response (weeks): 8.1") == {"week"}
    assert time_headings("for 6 months (n=20), then every 2 weeks") == frozenset()
    assert extract("lived a median of 7.4 months")[0].kind == "duration"


def test_a_duration_matches_a_bare_number_under_a_time_heading():
    from precheck.checks.measures import PassageFacts
    from precheck.checks.numbers import all_numbers, extract, time_headings

    row = "Table 7 | OS | Median in months (95% CI) | Drug N=461: 7.4 (6.7, 8.2) | Placebo N=230: 4.8 (4.0, 5.8)"
    passage = PassageFacts("p", row, tuple(extract(row)), frozenset(all_numbers(row)), time_units=time_headings(row))
    assert passage.states(extract("a median of 7.4 months")[0])
    assert not passage.states(extract("a median of 7.4 weeks")[0])        # 7.4 weeks is 1.7 months
    assert not passage.states(extract("a median of 3 months")[0])         # small whole numbers are everywhere
    plain = PassageFacts("q", row, tuple(extract(row)), frozenset(all_numbers(row)))
    assert not plain.states(extract("a median of 7.4 months")[0])


def _facts(texts):
    from precheck.checks.measures import PassageFacts
    from precheck.checks.numbers import all_numbers, extract

    return LabelFacts(indication="", timing=(), passages=tuple(
        PassageFacts(f"p{i}", t, tuple(extract(t)), frozenset(all_numbers(t))) for i, t in enumerate(texts)))


def test_common_figures_anchor_only_together():
    from precheck.checks.anchors import COMMON

    figures = ["4.3%", "0.7%", "4.1%", "0.9%"]
    filler = [f"In another table, {figures[i % 4]} of patients had event {i}." for i in range(4 * (COMMON + 1))]
    source = ("Severe reactions occurred in 4.1% of treated patients versus 0.9% on placebo, and 4.3% versus 0.7% "
              "stopped treatment.")
    label = _facts([*filler, source])
    claim = "Severe reactions in 4.1% vs 0.9%, and 4.3% stopped treatment, compared with 0.7% on placebo."
    assert anchor_passages(claim, label)[0] == f"p{len(filler)}"           # all four figures, together
    assert anchor_passages("4.3% of people stopped treatment", label) == []   # one common figure anchors nothing


def test_anchors_prefer_the_row_that_states_the_figures_over_a_long_table():
    long_table = "Table 2 | " + " | ".join(f"Event {i}: {i + 0.5}%" for i in range(40)) + " | ORR: 49% | CR: 21%"
    row = "Table 2 | Objective response, n (%) | 35 (49%) | CR 15 (21%)"
    label = _facts([long_table, row])
    assert anchor_passages("49% responded, 21% completely", label) == ["p1", "p0"]


def test_untitled_sub_blocks_take_their_parents_title():
    from precheck.labels.spl import parse_spl

    xml = (b'<document xmlns="urn:hl7-org:v3"><setId root="s"/><versionNumber value="1"/><component><structuredBody>'
           b'<component><section ID="d"><title>2.2 Recommended Dosage</title><component><section>'
           b'<code code="42229-5" displayName="SPL UNCLASSIFIED SECTION"/><text><paragraph>Adults: 200 mg once daily.'
           b'</paragraph></text></section></component></section></component></structuredBody></component></document>')
    sections = parse_spl(xml, source_url="x").sections
    assert [(s.title, s.number) for s in sections] == [("2.2 Recommended Dosage", "2.2"),
                                                       ("2.2 Recommended Dosage", None)]


def test_rating_scale_points_are_figures_and_cross_references_are_not():
    from precheck.checks.numbers import all_numbers, extract, matches

    assert [(f.kind, f.value) for f in extract("MADRS scores fell by 8.4 points on a 60-point scale")] == [
        ("score", 8.4), ("score", 60.0)]
    assert extract("a 10 percentage point difference") == []
    row = "Table 12 | REXULTI 2 mg + ADT | LS Mean Change from Baseline (SE): -8.4 (0.6)"
    assert matches(extract("fell by 8.4 points")[0], extract(row), all_numbers(row))
    text = "Monitor closely [see Warnings and Precautions (5.1, 5.2)] (see Section 8.4); 116 (43.4) patients"
    assert all_numbers(text) == {116.0, 43.4}


def test_claims_split_into_clauses_for_a_second_look(label):
    from precheck.retrieve.index import claim_clauses

    assert claim_clauses("Serious side effects include inflammation of your pancreas (pancreatitis), gallbladder "
                         "problems, low blood sugar, and kidney problems.") == [
        "Serious side effects include inflammation of your pancreas", "gallbladder problems", "low blood sugar",
        "kidney problems"]
    index = LabelIndex(label)
    claim = "Tell your doctor if you are pregnant, have an infection, or had a reaction to an infusion."
    shown = [h.passage.id for h in index.search_claim(claim, 5)]
    more = index.search_clauses(claim, exclude=shown)
    assert more and not {h.passage.id for h in more} & set(shown)


def test_lead_paragraphs_give_a_rows_section_context(label):
    index = LabelIndex(label)
    row = next(p for p in label.passages if p.kind == "table_row" and "Overall response rate" in p.text)
    leads = index.lead_passages([row.id])
    assert leads and all(index.by_id[pid].section_id == row.section_id for pid in leads)
    assert all(index.by_id[pid].kind == "paragraph" for pid in leads)
    assert index.lead_passages([*leads, row.id]) == []   # nothing new to add
