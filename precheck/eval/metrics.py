"""Grade pipeline output against the gold records (docs/DESIGN.md section 6)."""
from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

from ..labels.spl import ancestors, descendants
from ..models import Claim, Finding, GoldLetter, GoldRecord, Label, Piece, Report
from ..retrieve import LabelIndex
from .match import match_record, names_indication, omission_matches

NOT_CAUGHT = frozenset({"supported", "not_assessed"})
SPLIT_DATE = "2026-07-01"     # letters older models may have seen in training versus newer ones
DEV_BEFORE = "2026-01-01"     # tuning split: letters dated before this are dev, the rest are held out as test


def split_of(letter_date: str) -> str:
    return "dev" if letter_date < DEV_BEFORE else "test"


@dataclass
class ExhibitResult:
    file: str
    piece: Piece
    report: Report
    payload: dict


@dataclass
class CaseResult:
    letter: GoldLetter
    records: list[GoldRecord]
    label: Label | None
    exhibits: list[ExhibitResult] = field(default_factory=list)
    error: str | None = None
    duration_ms: int = 0


def is_claim_unit(record: GoldRecord) -> bool:
    return record.record_kind == "claim" and record.checkable_from_label


def related_sections(label: Label, section_ids: Iterable[str]) -> set[str]:
    """The gold sections with their descendants and ancestors (a link anywhere in that line is a hit)."""
    out: set[str] = set()
    for sid in section_ids:
        out |= descendants(label, sid)
        out.update(ancestors(label, sid))
    return out


def _link_hits(section_ids: Sequence[str], gold: set[str]) -> tuple[bool, bool]:
    return (bool(section_ids[:1]) and section_ids[0] in gold, any(s in gold for s in section_ids[:3]))


def grade_case(case: CaseResult, index: LabelIndex | None) -> tuple[list[dict], dict]:
    """(record rows, letter row) for one letter."""
    claims: list[tuple[int, Claim]] = [(i, c) for i, ex in enumerate(case.exhibits) for c in ex.report.claims]
    findings: dict[tuple[int, str], Finding] = {(i, f.claim_id): f for i, ex in enumerate(case.exhibits)
                                                 for f in ex.report.findings if f.claim_id}
    piece_findings = [f for ex in case.exhibits for f in ex.report.findings if f.claim_id is None]
    matched_claims: set[tuple[int, str]] = set()
    rows: list[dict] = []
    for record in case.records:
        row: dict = {"record_id": record.record_id, "letter_id": record.letter_id, "kind": record.record_kind,
                     "unit": is_claim_unit(record) or record.record_kind == "omission",
                     "gold_categories": record.categories, "claim_text": record.claim_text}
        if record.record_kind == "claim":
            match = match_record(record, claims)
            finding = findings.get((match.piece_index, match.claim_id)) if match else None
            if match:
                matched_claims.add((match.piece_index, match.claim_id))
            row.update(matched=match is not None, match_score=match.score if match else None,
                       exhibit=match.piece_index if match else None, claim_id=match.claim_id if match else None,
                       finding_id=finding.id if finding else None,
                       verdict=finding.verdict if finding else None,
                       predicted_categories=finding.categories if finding else [],
                       caught=bool(finding and finding.verdict not in NOT_CAUGHT),
                       category_overlap=bool(finding and set(finding.categories) & set(record.categories)))
            if record.label_section_ids and case.label is not None:
                gold_sections = related_sections(case.label, record.label_section_ids)
                linked = [link.section_id for link in sorted(finding.evidence, key=lambda x: x.rank)] if finding else []
                top1, top3 = _link_hits(linked, gold_sections) if finding else (False, False)
                row.update(link_top1=top1, link_top3=top3)
                if index is not None and record.claim_text:
                    base = [h.passage.section_id for h in index.search(record.claim_text, 3)]
                    row["baseline_top1"], row["baseline_top3"] = _link_hits(base, gold_sections)
        elif record.record_kind == "omission":
            # A record may list risks, the indication, or both; either kind of piece finding can catch it.
            hit = next((f for f in piece_findings
                        if (f.verdict == "risk_omitted" and omission_matches(record.omitted_risks, f.omitted))
                        or (f.verdict == "indication_incomplete" and names_indication(record.omitted_risks))),
                       None)
            row.update(caught=hit is not None, finding_id=hit.id if hit else None,
                       any_risk_finding=any(f.verdict == "risk_omitted" for f in piece_findings))
        rows.append(row)
    flagged = [(key, f) for key, f in findings.items() if f.verdict not in NOT_CAUGHT]
    unconfirmed = [f for key, f in flagged if key not in matched_claims]
    must_fix = [key for key, f in findings.items() if f.severity == "must_fix"]
    letter = case.letter
    runs = [ex.report.run for ex in case.exhibits]
    letter_row = {
        "letter_id": letter.letter_id, "date": letter.date, "year": letter.date[:4],
        "material_type": letter.material_type, "period": "after" if letter.date >= SPLIT_DATE else "before",
        "exhibits": len(case.exhibits), "error": case.error,
        "claims": len(claims), "findings": sum(len(ex.report.findings) for ex in case.exhibits),
        "split": split_of(letter.date),
        "flags": len(flagged), "unconfirmed_flags": len(unconfirmed),
        "must_fix": len(must_fix) + sum(f.severity == "must_fix" for f in piece_findings),
        "unconfirmed_must_fix": sum(key not in matched_claims for key in must_fix),
        "claim_units": sum(1 for r in rows if r["kind"] == "claim" and r["unit"]),
        "claim_units_caught": sum(1 for r in rows if r["kind"] == "claim" and r["unit"] and r["caught"]),
        "omission_units": sum(1 for r in rows if r["kind"] == "omission"),
        "omission_units_caught": sum(1 for r in rows if r["kind"] == "omission" and r["caught"]),
        "presentation_records": sum(1 for r in rows if r["kind"] == "presentation"),
        "llm_calls": sum(r.llm_calls for r in runs),
        "cost_usd": round(sum(r.cost_usd or 0.0 for r in runs), 6),
        "duration_ms": case.duration_ms,
    }
    return rows, letter_row


def _rate(numerator: int, denominator: int) -> float | None:
    return round(numerator / denominator, 3) if denominator else None


def _claim_summary(rows: Sequence[dict]) -> dict:
    units = [r for r in rows if r["kind"] == "claim" and r["unit"]]
    matched = [r for r in units if r["matched"]]
    caught = [r for r in units if r["caught"]]
    return {"units": len(units), "matched": len(matched), "caught": len(caught),
            "extraction_recall": _rate(len(matched), len(units)), "caught_rate": _rate(len(caught), len(units)),
            "caught_given_matched": _rate(len(caught), len(matched)),
            "category_agreement": _rate(sum(r["category_overlap"] for r in caught), len(caught))}


def _control_summary(rows: Sequence[dict]) -> dict:
    """Specificity on controls (claims the label supports): judged supported and pass, and judged anything
    but must_fix (the claim would not block submission)."""
    def counts(group: Sequence[dict]) -> dict:
        supported = sum(r.get("verdict") == "supported" and r.get("severity") == "pass" for r in group)
        no_must_fix = sum(r.get("verdict") is not None and r.get("severity") != "must_fix" for r in group)
        return {"n": len(group), "supported_pass": supported, "specificity": _rate(supported, len(group)),
                "no_must_fix": no_must_fix, "specificity_no_must_fix": _rate(no_must_fix, len(group))}

    kinds = sorted({r.get("kind") for r in rows if r.get("kind")})
    return {**counts(rows), "by_kind": {kind: counts([r for r in rows if r.get("kind") == kind]) for kind in kinds}}


def _per_piece(letter_rows: Sequence[dict], key: str) -> float | None:
    return _rate(sum(row.get(key, 0) for row in letter_rows), sum(row["exhibits"] for row in letter_rows))


def _split_summary(record_rows: Sequence[dict], letter_rows: Sequence[dict], control_rows: Sequence[dict],
                   split: str) -> dict:
    letters = [row for row in letter_rows if row.get("split") == split]
    ids = {row["letter_id"] for row in letters}
    records = [r for r in record_rows if r["letter_id"] in ids]
    omissions = [r for r in records if r["kind"] == "omission"]
    return {
        "letters": len(letters), "pieces": sum(row["exhibits"] for row in letters),
        "claims": _claim_summary(records),
        "omissions": {"units": len(omissions), "caught": sum(r["caught"] for r in omissions),
                      "caught_rate": _rate(sum(r["caught"] for r in omissions), len(omissions))},
        "controls": _control_summary([c for c in control_rows if c.get("split") == split]),
        "flags_per_piece": _per_piece(letters, "flags"),
        "unconfirmed_flags_per_piece": _per_piece(letters, "unconfirmed_flags"),
        "must_fix_per_piece": _per_piece(letters, "must_fix"),
        "unconfirmed_must_fix_per_piece": _per_piece(letters, "unconfirmed_must_fix"),
    }


def summarize(record_rows: Sequence[dict], letter_rows: Sequence[dict], control_rows: Sequence[dict]) -> dict:
    claims = _claim_summary(record_rows)
    omissions = [r for r in record_rows if r["kind"] == "omission"]
    linked = [r for r in record_rows if "link_top1" in r and r["matched"]]
    with_ids = [r for r in record_rows if "baseline_top1" in r]
    all_claim_records = [r for r in record_rows if r["kind"] == "claim"]
    pieces = sum(row["exhibits"] for row in letter_rows)
    splits: dict[str, dict] = {}
    for key in ("year", "material_type", "period"):
        groups: dict[str, list[str]] = {}
        for row in letter_rows:
            groups.setdefault(str(row[key]), []).append(row["letter_id"])
        splits[key] = {name: {"letters": len(ids), **_claim_summary([r for r in record_rows if r["letter_id"] in ids])}
                       for name, ids in sorted(groups.items())}
    return {
        "letters": len(letter_rows),
        "pieces": pieces,
        "letters_with_errors": [row["letter_id"] for row in letter_rows if row["error"]],
        "claims": claims,
        "claim_records_all": {"records": len(all_claim_records),
                              "matched": sum(r["matched"] for r in all_claim_records),
                              "extraction_recall": _rate(sum(r["matched"] for r in all_claim_records),
                                                         len(all_claim_records))},
        "omissions": {"units": len(omissions), "caught": sum(r["caught"] for r in omissions),
                      "caught_rate": _rate(sum(r["caught"] for r in omissions), len(omissions))},
        "presentation_not_assessed": sum(r["kind"] == "presentation" for r in record_rows),
        "linking": {
            "units": len(linked),
            "top1": _rate(sum(r["link_top1"] for r in linked), len(linked)),
            "top3": _rate(sum(r["link_top3"] for r in linked), len(linked)),
            "bm25_baseline_same_units_top1": _rate(sum(r.get("baseline_top1", False) for r in linked), len(linked)),
            "bm25_baseline_same_units_top3": _rate(sum(r.get("baseline_top3", False) for r in linked), len(linked)),
            "bm25_baseline_all": {"units": len(with_ids),
                                  "top1": _rate(sum(r["baseline_top1"] for r in with_ids), len(with_ids)),
                                  "top3": _rate(sum(r["baseline_top3"] for r in with_ids), len(with_ids))},
        },
        "unconfirmed_flags": {"total": sum(row["unconfirmed_flags"] for row in letter_rows),
                              "per_piece": _rate(sum(row["unconfirmed_flags"] for row in letter_rows), pieces)},
        "must_fix": {"total": sum(row.get("must_fix", 0) for row in letter_rows),
                     "per_piece": _per_piece(letter_rows, "must_fix"),
                     "unconfirmed_total": sum(row.get("unconfirmed_must_fix", 0) for row in letter_rows),
                     "unconfirmed_per_piece": _per_piece(letter_rows, "unconfirmed_must_fix")},
        "controls": _control_summary(control_rows),
        "splits": splits,
        "dev_test": {split: _split_summary(record_rows, letter_rows, control_rows, split) for split in ("dev", "test")},
        "cost_usd": round(sum(row["cost_usd"] for row in letter_rows), 4),
        "cost_usd_controls": round(sum(r.get("cost_usd") or 0.0 for r in control_rows), 4),
        "cost_usd_total": round(sum(row["cost_usd"] for row in letter_rows)
                                + sum(r.get("cost_usd") or 0.0 for r in control_rows), 4),
        "llm_calls": sum(row["llm_calls"] for row in letter_rows),
        "mean_duration_s": round(sum(row["duration_ms"] for row in letter_rows) / max(1, len(letter_rows)) / 1000, 1),
    }
