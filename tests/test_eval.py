import json
from pathlib import Path

import pytest
from conftest import PIECE_PAGES, SETID, make_pdf

from precheck.eval import GoldError, in_order_share, load_gold, match_record, omission_matches, run_eval, token_f1
from precheck.eval.match import names_indication, normalize_tokens
from precheck.models import Claim, GoldRecord

LETTER_ID = "2026-04-22_NIKTIMVO_192125"


def letter(**overrides) -> dict:
    base = {"letter_id": LETTER_ID, "date": "2026-04-22", "letter_type": "untitled", "company": "Incyte",
            "brand": "NIKTIMVO", "generic": "axatilimab-csfr", "letter_url": "https://www.fda.gov/media/192125/download",
            "material_type": "DTC webpages", "material_description": "Responses webpage", "exhibit_urls": [],
            "exhibit_files": [f"data/cases/{LETTER_ID}/exhibit-1.pdf"], "exhibit_text_layer": True,
            "label": {"setid": SETID, "version": 5, "published_date": "2025-11-18", "effective_date": "20250116",
                      "path": f"data/raw/labels/{SETID}/v5.xml"},
            "in_scope": True, "scope_note": "", "categories": ["EFF", "QNT"]}
    return {**base, **overrides}


def record(n: int, kind: str, claim: str | None = None, **overrides) -> dict:
    base = {"record_id": f"{LETTER_ID}#r{n}", "letter_id": LETTER_ID, "record_kind": kind, "claim_text": claim,
            "location": None, "categories": ["EFF"], "fda_reasoning": "r", "fda_quote": "q",
            "label_sections_cited": [], "label_section_ids": [], "omitted_risks": [],
            "checkable_from_label": kind == "claim", "needs_other_reference": False,
            "verified": {"claim_in_letter": True, "quote_in_letter": True, "claim_in_exhibit": True}}
    return {**base, **overrides}


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def test_match_measures():
    gold = normalize_tokens("75% of people (59 out of 79) experienced a response¹")
    assert gold == ["75%", "of", "people", "59", "out", "of", "79", "experienced", "a", "response"]
    assert token_f1(gold, gold) == 1.0 and token_f1(gold, []) == 0.0
    assert in_order_share(["a", "b", "c"], ["x", "a", "y", "b", "c"]) == 1.0
    assert in_order_share(["a", "b", "c"], ["c", "b", "a"]) == pytest.approx(1 / 3)


def test_match_record_prefers_the_best_claim_and_accepts_quoted_parts():
    rec = GoldRecord.model_validate(record(1, "claim", "Niktimvo provided lasting responses"))
    claims = [(0, Claim(id="c1", text="Niktimvo provided lasting responses 000 More than half (60%) of the people",
                        start=0, end=1, page=0, bbox=None, kind="efficacy")),
              (1, Claim(id="c9", text="Something else entirely", start=0, end=1, page=0, bbox=None, kind="other"))]
    match = match_record(rec, claims)
    assert match.claim_id == "c1" and match.in_order == 1.0
    assert match_record(GoldRecord.model_validate(record(2, "omission")), claims) is None


def test_omission_matching():
    assert omission_matches(["5.3 Liver Injury"], ["5.3 Liver Injury", "5.1 Infections"])
    assert omission_matches(["BOXED WARNING"], ["WARNING: SUICIDAL THOUGHTS AND BEHAVIORS"])
    assert not omission_matches(["5.3 Liver Injury"], ["5.1 Infusion-Related Reactions"])
    assert names_indication(["1 INDICATIONS AND USAGE"]) and not names_indication(["5.2 Seizure"])


def test_load_gold_merges_parts_and_prefers_the_merged_file(tmp_path):
    gold = tmp_path / "gold"
    write_jsonl(gold / "parts" / "a.letters.jsonl", [letter(scope_note="from part")])
    write_jsonl(gold / "parts" / "a.records.jsonl", [record(1, "claim", "x"), record(2, "omission")])
    write_jsonl(gold / "letters.jsonl", [letter(scope_note="merged")])
    data = load_gold(tmp_path)
    assert data.letters[LETTER_ID].scope_note == "merged" and len(data.conflicts) == 1
    assert [r.record_id for r in data.records_for(LETTER_ID)] == [f"{LETTER_ID}#r1", f"{LETTER_ID}#r2"]


def test_load_gold_reports_invalid_lines(tmp_path):
    write_jsonl(tmp_path / "gold" / "parts" / "b.letters.jsonl", [letter(unexpected="key")])
    with pytest.raises(GoldError, match=r"b\.letters\.jsonl:1"):
        load_gold(tmp_path)
    assert load_gold(tmp_path, strict=False).letters == {}


def test_rules_mode_eval_end_to_end(data_root):
    (data_root / "cases" / LETTER_ID).mkdir(parents=True)
    make_pdf(PIECE_PAGES, data_root / "cases" / LETTER_ID / "exhibit-1.pdf")
    write_jsonl(data_root / "gold" / "parts" / "t.letters.jsonl", [letter()])
    write_jsonl(data_root / "gold" / "parts" / "t.records.jsonl", [
        record(1, "claim", "75% of people (59 out of 79) experienced a response", label_section_ids=["LINK_cs"]),
        record(2, "claim", "A claim that is not on this exhibit at all"),
        record(3, "omission", omitted_risks=["5.2 Embryo-Fetal Toxicity"], checkable_from_label=True),
        record(4, "presentation", checkable_from_label=False),
    ])
    summary = run_eval("unit", mode="rules", provider=None, provider_name=None, model=None, controls=False,
                       render_pages=False, root=data_root)
    assert summary["claims"]["units"] == 2 and summary["claims"]["matched"] == 1
    assert summary["omissions"] == {"units": 1, "caught": 1, "caught_rate": 1.0}
    assert summary["presentation_not_assessed"] == 1 and summary["linking"]["units"] == 1
    assert summary["dev_test"]["test"]["claims"]["units"] == 2 and summary["dev_test"]["dev"]["letters"] == 0
    assert set(summary["must_fix"]) == {"total", "per_piece", "unconfirmed_total", "unconfirmed_per_piece"}
    out = data_root / "results" / "unit"
    results = json.loads((out / "results.json").read_text(encoding="utf-8"))
    assert results["letters"][0]["letter_id"] == LETTER_ID and (out / "report.md").exists()
    case = json.loads((out / "cases" / f"{LETTER_ID}.json").read_text(encoding="utf-8"))
    assert case["exhibits"][0]["report"]["claims"] and case["label"]["linked_passages"]
    assert case["exhibits"][0]["vault_payload"]["batches"]
