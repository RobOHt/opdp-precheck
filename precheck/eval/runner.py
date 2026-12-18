"""Run the pipeline over the gold letters and grade it (`python -m precheck eval`)."""
from __future__ import annotations

import logging
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from ..agent import PIPELINE_VERSION, run_check
from ..labels import LabelNotAvailable, load_label
from ..llm import LLMProvider, LLMUnavailable, ReplayMiss
from ..models import Control, GoldLetter, GoldRecord
from ..paths import data_dir, relative_to_repo
from ..pieces import PieceError, load_piece, piece_from_text
from ..retrieve import LabelIndex
from ..vault import build_payload
from .export import write_outputs
from .gold import GoldSet, load_gold
from .metrics import DEV_BEFORE, CaseResult, ExhibitResult, grade_case, split_of, summarize

log = logging.getLogger(__name__)

PIECE_SUFFIXES = (".pdf", ".png", ".jpg", ".jpeg")
# Placeholder Vault document versions for exported payloads; a push creates real documents.
LABEL_DOC_VERSION = "1001_0_1"
PIECE_DOC_VERSION = "2001_0_1"


def eligible_letters(gold: GoldSet, root: Path, only: list[str] | None = None) -> list[GoldLetter]:
    """In scope letters with a pinned label and at least one readable exhibit on disk."""
    out = []
    for letter in sorted(gold.letters.values(), key=lambda item: item.letter_id):
        if only and letter.letter_id not in only:
            continue
        if not letter.in_scope or not letter.label:
            continue
        if any(_exhibit_path(root, f) for f in letter.exhibit_files):
            out.append(letter)
    return out


def _exhibit_path(root: Path, file: str) -> Path | None:
    for candidate in (root.parent / file, root / file, Path(file)):
        if candidate.exists() and candidate.suffix.lower() in PIECE_SUFFIXES:
            return candidate
    return None


def evaluate_letter(letter: GoldLetter, records: list[GoldRecord], *, root: Path, mode: str,
                    provider: LLMProvider | None, max_llm_calls: int | None, render: bool) -> CaseResult:
    started = time.monotonic()
    case = CaseResult(letter=letter, records=records, label=None)
    try:
        case.label = load_label(letter.label["setid"], int(letter.label["version"]))
        for file in letter.exhibit_files:
            path = _exhibit_path(root, file)
            if path is None:
                continue
            render_dir = path.parent / "pages" / path.stem if render else None
            piece = load_piece(path, render_dir=render_dir)
            report = run_check(piece, case.label, mode=mode, provider=provider,  # type: ignore[arg-type]
                               max_llm_calls=max_llm_calls)
            payload = build_payload(report, piece, case.label, piece_doc_version_id=PIECE_DOC_VERSION,
                                    label_doc_version_id=LABEL_DOC_VERSION)
            case.exhibits.append(ExhibitResult(file=relative_to_repo(path), piece=piece, report=report,
                                               payload=payload))
    except (LabelNotAvailable, PieceError, OSError, ValueError) as exc:
        case.error = f"{type(exc).__name__}: {exc}"
        log.warning("%s failed: %s", letter.letter_id, case.error)
    except (LLMUnavailable, ReplayMiss):
        raise  # configuration problems stop the run
    except Exception as exc:  # one broken case must not end an hour long run; it is reported, with a trace
        case.error = f"{type(exc).__name__}: {exc}"
        log.exception("%s failed unexpectedly", letter.letter_id)
    case.duration_ms = int((time.monotonic() - started) * 1000)
    return case


def run_control(control: Control, mode: str, provider: LLMProvider | None, split: str) -> dict:
    """Judge one control claim on its own (no extraction, no piece level checks)."""
    row = {"control_id": control.control_id, "kind": control.kind, "letter_id": control.letter_id,
           "split": split, "setid": control.setid, "version": control.version}
    try:
        label = load_label(control.setid, control.version)
        piece = piece_from_text(control.text, filename=f"{control.control_id}.txt")
    except (LabelNotAvailable, PieceError) as exc:
        return {**row, "error": str(exc)}
    report = run_check(piece, label, mode=mode, provider=provider, claims=[control.text],  # type: ignore[arg-type]
                       piece_checks=False)
    finding = next((f for f in report.findings if f.claim_id), None)
    return {**row, "verdict": finding.verdict if finding else None,
            "severity": finding.severity if finding else None,
            "cited_support": bool(finding and {link.passage_id for link in finding.evidence if link.quote}
                                  & set(control.support_passage_ids)),
            "message": finding.message if finding else "no claim located", "cost_usd": report.run.cost_usd}


def _control_split(control: Control, gold: GoldSet) -> str:
    letter = gold.letters.get(control.letter_id or "")
    return split_of(letter.date) if letter is not None else "unassigned"


def run_eval(run_name: str, *, mode: Literal["rules", "llm"], provider: LLMProvider | None,
             provider_name: str | None, model: str | None, workers: int = 1, letters: list[str] | None = None,
             limit: int | None = None, controls: bool = True, max_llm_calls: int | None = None,
             render_pages: bool = True, root: Path | None = None, split: Literal["dev", "test", "all"] = "all",
             on_progress: Callable[[str], None] | None = None) -> dict:
    """Run, grade and write data/results/<run_name>/. Returns the summary.

    `split` limits the run to the dev letters (dated before DEV_BEFORE) and their controls, or to the
    held out test letters and theirs.
    """
    root = root or data_dir()
    say = on_progress or (lambda message: None)
    gold = load_gold(root)
    selected = [letter for letter in eligible_letters(gold, root, letters)
                if split == "all" or split_of(letter.date) == split]
    selected = selected[:limit] if limit else selected
    started_at = datetime.now(UTC).isoformat(timespec="seconds")
    say(f"{len(selected)} letters to evaluate with {workers} worker(s)")

    cases: list[CaseResult] = []
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = {pool.submit(evaluate_letter, letter, gold.records_for(letter.letter_id), root=root, mode=mode,
                               provider=provider, max_llm_calls=max_llm_calls, render=render_pages): letter
                   for letter in selected}
        for future in as_completed(futures):
            case = future.result()  # configuration errors (LLMUnavailable, ReplayMiss) propagate here
            cases.append(case)
            calls = sum(ex.report.run.llm_calls for ex in case.exhibits)
            say(f"{case.letter.letter_id}: {len(case.exhibits)} piece(s), {calls} model calls, "
                f"{case.duration_ms / 1000:.0f}s{', ERROR ' + case.error if case.error else ''}")
    cases.sort(key=lambda c: c.letter.letter_id)

    record_rows: list[dict] = []
    letter_rows: list[dict] = []
    for case in cases:
        index = LabelIndex(case.label) if case.label is not None else None
        rows, letter_row = grade_case(case, index)
        record_rows += rows
        letter_rows.append(letter_row)

    control_rows: list[dict] = []
    if controls:
        chosen = [(c, _control_split(c, gold)) for c in gold.controls]
        chosen = [(c, s) for c, s in chosen if split == "all" or s == split]
        with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            control_rows = list(pool.map(lambda pair: run_control(pair[0], mode, provider, pair[1]), chosen))
        say(f"{len(control_rows)} controls run")

    run = {"run_name": run_name, "mode": mode, "provider": provider_name, "model": model, "split": split,
           "dev_before": DEV_BEFORE, "pipeline_version": PIPELINE_VERSION, "started_at": started_at,
           "finished_at": datetime.now(UTC).isoformat(timespec="seconds"),
           "letters_selected": [letter.letter_id for letter in selected]}
    summary = summarize(record_rows, letter_rows, control_rows)
    write_outputs(root / "results" / run_name, run, summary, letter_rows, record_rows, control_rows, cases)
    return summary
