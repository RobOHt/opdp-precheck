"""The pipeline end to end, with a scripted model standing in for Claude."""
import json
import re

import pytest

from precheck.agent import prompts, run_check
from precheck.llm import ReplayProvider, TextProvider, Usage
from precheck.models import Report
from precheck.pieces import load_piece, piece_from_text

BAD_QUOTE = "THIS QUOTE IS NOT IN THE LABEL"


class FakeReviewer(TextProvider):
    """Answers the extract, judge and risk prompts the way a careful model would, except that its first
    judgment cites quotes that are not in the label, which must trigger one re-judge."""

    name = "fake"
    model = "fake-reviewer"

    def __init__(self, extracted=None, risk_present=True):
        self.calls = []
        self.extracted = extracted
        self.risk_present = risk_present

    def complete_text(self, system, prompt, *, max_tokens):
        self.calls.append(system)
        if system == prompts.EXTRACT_SYSTEM:
            reply = {"claims": self.extracted or [
                {"text": "Niktimvo may offer fast and lasting respnses", "kind": "efficacy"},  # OCR style typo
                {"text": "75% of people (59 out of 79) experienced a response", "kind": "efficacy"},
                {"text": "Niktimvo is the FIRST and ONLY treatment that takes a different approach.",
                 "kind": "comparative"},
                {"text": "A sentence that appears nowhere in the piece at all", "kind": "other"},
            ]}
        elif system == prompts.JUDGE_SYSTEM:
            reply = {"judgments": self._judge(prompt)}
        else:
            reply = {"risks": [{"risk": "R1", "present": True, "piece_quote": "Infusion-related reactions are common"},
                               {"risk": "R2", "present": self.risk_present,
                                "piece_quote": "may harm your unborn baby" if self.risk_present else None}],
                     "prominence": {"comparable": True, "note": ""},
                     "indication": {"statement": None, "missing": [], "message": ""}}
        return json.dumps(reply), Usage(self.name, self.model, 100, 50, 0.002, 5)

    def _judge(self, prompt):
        passages = dict(re.findall(r"^\[(P\d+)\] \([^)]*\) (.+)$", prompt, flags=re.M))
        retry = "were not found verbatim" in prompt
        out = []
        for claim_id, text in re.findall(r'^Claim (c\d+) \([^)]*\): "(.*)"$', prompt, flags=re.M):
            timing = next((h for h, t in passages.items() if "median time to first response" in t), None)
            table = next((h for h, t in passages.items() if "Complete response, n (%)" in t), None)
            if "FIRST" in text:
                out.append({"claim_id": claim_id, "verdict": "needs_other_reference", "categories": ["SUP"],
                            "evidence": [], "message": "Needs approval history.", "suggestion": None})
            elif "75%" in text:
                quote = "Complete response, n (%)" if retry else BAD_QUOTE
                out.append({"claim_id": claim_id, "verdict": "overstated", "categories": ["EFF", "QNT"],
                            "evidence": [{"passage": table, "quote": quote}],
                            "message": "No complete responses were observed.", "suggestion": None})
            else:
                quote = "The median time to first response was 1.5 months" if retry else BAD_QUOTE
                out.append({"claim_id": claim_id, "verdict": "overstated", "categories": ["EFF"],
                            "evidence": [{"passage": timing, "quote": quote}],
                            "message": "The median time to first response is 1.5 months.", "suggestion": "null"})
        return out


@pytest.fixture()
def piece(piece_pdf):
    return load_piece(piece_pdf, ocr="never")


def test_rules_mode_produces_a_valid_report(piece, label):
    events = []
    report = run_check(piece, label, mode="rules", on_event=events.append)
    assert report.run.steps == ["extract", "retrieve", "measure", "judge", "verify", "risk", "assemble"]
    assert report.run.llm_calls == 0 and report.run.provider is None
    for claim in report.claims:
        assert " ".join(piece.text[claim.start:claim.end].split()) == claim.text
    assert sum(report.summary[k] for k in ("must_fix", "review", "pass")) == len(report.findings)
    assert {e["status"] for e in events} == {"start", "done"}
    assert [f.id for f in report.findings] == [f"f{i}" for i in range(1, len(report.findings) + 1)]


def test_llm_mode_verifies_quotes_and_rejudges_once(piece, label):
    reviewer = FakeReviewer()
    events = []
    report = run_check(piece, label, mode="llm", provider=reviewer, on_event=events.append)
    assert report.run.steps == ["extract", "retrieve", "measure", "judge", "verify", "judge", "verify", "risk",
                                "assemble"]
    assert any(e["status"] == "retry" for e in events)
    assert report.run.llm_calls == 4 and report.run.cost_usd == pytest.approx(0.008)
    texts = {c.id: c.text for c in report.claims}
    assert len(report.claims) == 3  # the invented sentence was not located and is dropped
    assert "Niktimvo may offer fast and lasting responses" in texts.values()  # fuzzy match, piece's own text
    by_text = {texts[f.claim_id]: f for f in report.findings if f.claim_id}
    fast = by_text["Niktimvo may offer fast and lasting responses"]
    assert fast.verdict == "overstated" and fast.severity == "must_fix"
    assert fast.evidence[0].quote == "The median time to first response was 1.5 months"
    assert fast.suggestion is None
    first = next(f for t, f in by_text.items() if "FIRST" in t)
    assert first.verdict == "needs_other_reference" and first.severity == "review"
    assert all(link.quote is None for link in first.evidence)  # retrieval only links
    assert not [f for f in report.findings if f.verdict == "risk_omitted"]


def test_unverifiable_support_is_downgraded(piece, label):
    class Credulous(FakeReviewer):
        def _judge(self, prompt):
            return [{"claim_id": cid, "verdict": "supported", "categories": [], "evidence":
                     [{"passage": "P1", "quote": BAD_QUOTE}], "message": "Supported.", "suggestion": None}
                    for cid in re.findall(r"^Claim (c\d+) ", prompt, flags=re.M)]

    report = run_check(piece, label, mode="llm", provider=Credulous())
    claim_findings = [f for f in report.findings if f.claim_id]
    assert claim_findings and all(f.verdict == "unsupported" and f.severity == "review" for f in claim_findings)
    assert report.run.steps.count("judge") == 2  # re-judged once, then accepted the downgrade


def test_model_says_a_risk_is_missing(piece, label):
    report = run_check(piece, label, mode="llm", provider=FakeReviewer(risk_present=False))
    omitted = [f for f in report.findings if f.verdict == "risk_omitted"]
    assert len(omitted) == 1 and omitted[0].omitted == ["5.2 Embryo-Fetal Toxicity"]
    assert omitted[0].evidence[0].quote.startswith("Based on its mechanism of action")


def test_budget_exhaustion_falls_back_to_rules(piece, label):
    report = run_check(piece, label, mode="llm", provider=FakeReviewer(), max_llm_calls=1)
    assert report.run.llm_calls == 1 and len(report.claims) == 3
    assert all(f.message.startswith("Rules check") for f in report.findings if f.claim_id)


def test_given_claims_skip_extraction(piece, label):
    reviewer = FakeReviewer()
    report = run_check(piece, label, mode="llm", provider=reviewer,
                       claims=["75% of people (59 out of 79) experienced a response"])
    assert prompts.EXTRACT_SYSTEM not in reviewer.calls and len(report.claims) == 1


def test_replay_reproduces_a_recorded_run(piece, label, tmp_path):
    recorded = run_check(piece, label, mode="llm", provider=ReplayProvider(FakeReviewer(), tmp_path))
    replayed = run_check(piece, label, mode="llm",
                         provider=ReplayProvider(None, tmp_path, model="fake-reviewer", family="anthropic"))
    assert replayed.run.provider == "replay" and recorded.run.provider == "fake"
    assert [f.model_dump() for f in replayed.findings] == [f.model_dump() for f in recorded.findings]
    assert Report.model_validate_json(replayed.model_dump_json()) == replayed


def test_a_claim_the_label_seemed_not_to_support_gets_one_second_look(piece, label):
    class Hasty(FakeReviewer):
        """Says the label does not support the claim until it is asked to take a second look."""

        def _judge(self, prompt):
            second = "This is a second look" in prompt
            passages = dict(re.findall(r"^\[(P\d+)\] \([^)]*\) (.+)$", prompt, flags=re.M))
            out = []
            for claim_id, _text in re.findall(r'^Claim (c\d+) \([^)]*\): "(.*)"$', prompt, flags=re.M):
                row = next(iter(passages), None)
                if second and row:
                    out.append({"claim_id": claim_id, "verdict": "supported", "categories": [],
                                "evidence": [{"passage": row, "quote": passages[row][:40]}],
                                "message": "The response table supports it.", "suggestion": None})
                else:
                    out.append({"claim_id": claim_id, "verdict": "needs_other_reference", "categories": [],
                                "evidence": [], "message": "Not in the passages listed.", "suggestion": None})
            return out

    reviewer = Hasty()
    text = ("Before treatment, tell your doctor if you are pregnant or breastfeeding, have an infection, take other "
            "medicines, or had a reaction to an infusion; 75% of people (59 out of 79) experienced a response.")
    report = run_check(piece_from_text(text), label, mode="llm", provider=reviewer, claims=[text],
                       piece_checks=False)
    assert report.run.steps == ["extract", "retrieve", "measure", "judge", "verify", "judge", "verify", "assemble"]
    assert reviewer.calls.count(prompts.JUDGE_SYSTEM) == 2   # one second look, never more
    finding = report.findings[0]
    assert finding.verdict == "supported" and finding.severity == "pass" and finding.evidence[0].quote


def test_rules_mode_takes_no_second_look(piece, label):
    report = run_check(piece, label, mode="rules", claims=["Niktimvo is the FIRST and ONLY treatment that takes a "
                                                           "different approach."], piece_checks=False)
    assert report.run.steps.count("judge") == 1
