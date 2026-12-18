"""Write evaluation output: results.json, report.md and one JSON file per case for the web app."""
from __future__ import annotations

import json
from pathlib import Path

from ..labels.spl import section_by_id
from .metrics import CaseResult


def case_document(case: CaseResult, record_rows: list[dict], run: dict) -> dict:
    """Everything the case page shows: letter, records, pieces, reports, linked label text, matches, Vault."""
    linked: dict[str, dict] = {}
    if case.label is not None:
        sections = section_by_id(case.label)
        passages = {p.id: p for p in case.label.passages}
        for ex in case.exhibits:
            for finding in ex.report.findings:
                for link in finding.evidence:
                    passage = passages.get(link.passage_id)
                    if passage is None or passage.id in linked:
                        continue
                    section = sections.get(passage.section_id)
                    linked[passage.id] = {"id": passage.id, "anchor": link.anchor, "section_id": passage.section_id,
                                          "section_title": section.title if section else "",
                                          "section_number": section.number if section else None,
                                          "kind": passage.kind, "text": passage.text}
    return {
        "run": run,
        "letter": case.letter.model_dump(),
        "records": [r.model_dump() for r in case.records],
        "error": case.error,
        "label": None if case.label is None else {
            "setid": case.label.setid, "version": case.label.version, "title": case.label.title,
            "brand": case.label.brand, "effective_date": case.label.effective_date,
            "published_date": case.label.published_date, "source_url": case.label.source_url,
            "linked_passages": list(linked.values())},
        "exhibits": [{
            "file": ex.file,
            "piece": ex.piece.model_dump(include={"id", "filename", "media_type", "pages", "blocks"}),
            "report": ex.report.model_dump(),
            "vault_payload": ex.payload,
        } for ex in case.exhibits],
        "matches": [row for row in record_rows if row["letter_id"] == case.letter.letter_id],
    }


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{100 * value:.0f}%"


def report_markdown(run: dict, summary: dict, letter_rows: list[dict], record_rows: list[dict]) -> str:
    c, o, link = summary["claims"], summary["omissions"], summary["linking"]
    lines = [
        f"# Evaluation run `{run['run_name']}`",
        "",
        f"Mode {run['mode']}, provider {run['provider']}, model {run['model']}, pipeline {run['pipeline_version']}, "
        f"started {run['started_at']}. {summary['letters']} letters, {summary['pieces']} pieces, "
        f"{summary['llm_calls']} model calls, cost ${summary['cost_usd']:.4f}, "
        f"mean {summary['mean_duration_s']} s per letter.",
        "",
        "## Headline",
        "",
        "| Measure | Value |",
        "| --- | --- |",
        f"| Claim units caught (FDA cited, checkable from the label) | {c['caught']} of {c['units']} "
        f"({_pct(c['caught_rate'])}) |",
        f"| Extraction recall (claim units found on the piece) | {c['matched']} of {c['units']} "
        f"({_pct(c['extraction_recall'])}) |",
        f"| Caught when found | {_pct(c['caught_given_matched'])} |",
        f"| Category agreement on caught units | {_pct(c['category_agreement'])} |",
        f"| Omission units caught | {o['caught']} of {o['units']} ({_pct(o['caught_rate'])}) |",
        f"| Linking top 1 / top 3 (pipeline) | {_pct(link['top1'])} / {_pct(link['top3'])} on {link['units']} units |",
        f"| Linking top 1 / top 3 (BM25 only, same units) | {_pct(link['bm25_baseline_same_units_top1'])} / "
        f"{_pct(link['bm25_baseline_same_units_top3'])} |",
        f"| Unconfirmed flags per piece | {summary['unconfirmed_flags']['per_piece']} |",
        f"| Controls judged supported (specificity) | {summary['controls']['supported_pass']} of "
        f"{summary['controls']['n']} ({_pct(summary['controls']['specificity'])}) |",
        f"| Controls with no must fix finding | {summary['controls']['no_must_fix']} of "
        f"{summary['controls']['n']} ({_pct(summary['controls']['specificity_no_must_fix'])}) |",
        f"| Must fix findings per piece (on claims no letter cites) | {summary['must_fix']['per_piece']} "
        f"({summary['must_fix']['unconfirmed_per_piece']}) |",
        f"| Presentation records (not assessed) | {summary['presentation_not_assessed']} |",
        "",
        "Unconfirmed flags are findings on claims no gold record names. Letters are not exhaustive, so they are",
        "not counted as false positives.",
        "",
        "## Dev and test",
        "",
        "Prompts and rules were tuned on dev (letters dated before 2026-01-01 and their controls); test is held out.",
        "",
        "| Split | Letters | Units caught | Omissions caught | Controls supported | Controls no must fix | "
        "Must fix per piece | Unconfirmed must fix per piece |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for name, part in summary["dev_test"].items():
        pc, po, pk = part["claims"], part["omissions"], part["controls"]
        lines.append(f"| {name} | {part['letters']} | {pc['caught']} of {pc['units']} ({_pct(pc['caught_rate'])}) | "
                     f"{po['caught']} of {po['units']} | {pk['supported_pass']} of {pk['n']} "
                     f"({_pct(pk['specificity'])}) | {pk['no_must_fix']} of {pk['n']} "
                     f"({_pct(pk['specificity_no_must_fix'])}) | {part['must_fix_per_piece']} | "
                     f"{part['unconfirmed_must_fix_per_piece']} |")
    lines += [
        "",
        "## Splits",
        "",
    ]
    for key, groups in summary["splits"].items():
        lines += [f"### By {key.replace('_', ' ')}", "", "| Group | Letters | Units | Caught | Extraction recall |",
                  "| --- | --- | --- | --- | --- |"]
        lines += [f"| {name} | {g['letters']} | {g['units']} | {g['caught']} | {_pct(g['extraction_recall'])} |"
                  for name, g in groups.items()]
        lines.append("")
    lines += ["## Letters", "",
              "| Letter | Units | Caught | Omissions caught | Claims | Flags | Unconfirmed | Cost | Error |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for row in letter_rows:
        lines.append(f"| {row['letter_id']} | {row['claim_units']} | {row['claim_units_caught']} | "
                     f"{row['omission_units_caught']} of {row['omission_units']} | {row['claims']} | {row['flags']} | "
                     f"{row['unconfirmed_flags']} | ${row['cost_usd']:.4f} | {row['error'] or ''} |")
    lines += ["", "## Claim units", "", "| Record | Found | Verdict | Caught | Gold categories | Predicted |",
              "| --- | --- | --- | --- | --- | --- |"]
    for row in record_rows:
        if row["kind"] == "claim" and row["unit"]:
            lines.append(f"| {row['record_id']} | {'yes' if row['matched'] else 'no'} | {row.get('verdict') or ''} | "
                         f"{'yes' if row['caught'] else 'no'} | {', '.join(row['gold_categories'])} | "
                         f"{', '.join(row.get('predicted_categories') or [])} |")
    return "\n".join(lines) + "\n"


def write_outputs(out_dir: Path, run: dict, summary: dict, letter_rows: list[dict], record_rows: list[dict],
                  control_rows: list[dict], cases: list[CaseResult]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {"run": run, "summary": summary, "letters": letter_rows, "records": record_rows,
               "controls": control_rows}
    (out_dir / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    (out_dir / "report.md").write_text(report_markdown(run, summary, letter_rows, record_rows), encoding="utf-8")
    case_dir = out_dir / "cases"
    case_dir.mkdir(exist_ok=True)
    for case in cases:
        doc = case_document(case, record_rows, run)
        (case_dir / f"{case.letter.letter_id}.json").write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
