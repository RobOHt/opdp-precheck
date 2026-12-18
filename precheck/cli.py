"""Command line: `python -m precheck check | eval | parity | label`."""
from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import date
from pathlib import Path
from typing import TextIO

from .agent import run_check
from .labels import LabelNotAvailable, load_label, resolve_pinned
from .labels.dailymed import DailyMedError
from .llm import DEFAULT_MODEL, PROVIDERS, LLMError, make_provider
from .models import Report
from .pieces import PieceError, load_piece


def _print_report(report: Report, out: TextIO | None = None) -> None:
    out = out or sys.stdout
    claims = {c.id: c for c in report.claims}
    run = report.run
    print(f"{report.label['brand']} label v{report.label['version']}: {len(report.claims)} claims, "
          f"{report.summary['must_fix']} must fix, {report.summary['review']} review, {report.summary['pass']} pass "
          f"({run.mode}, {run.provider or 'no model'}, {run.llm_calls} model calls, "
          f"${run.cost_usd or 0:.4f}, {run.duration_ms / 1000:.1f}s)", file=out)
    for f in report.findings:
        claim = claims.get(f.claim_id) if f.claim_id else None
        where = f"p{claim.page + 1}" if claim and claim.page is not None else "piece"
        text = claim.text if claim else ", ".join(f.omitted) or f.verdict
        print(f"\n{f.id} [{f.severity}] {f.verdict} {','.join(f.categories)} ({where}): {text[:160]}", file=out)
        print(f"    {f.message}", file=out)
        for link in f.evidence:
            if link.quote:
                print(f"    > {link.section_title}: \"{link.quote[:200]}\"", file=out)


def _progress(event: dict) -> None:
    print(f"  [{event['node']} {event['status']}] {event['detail']}", file=sys.stderr, flush=True)


def _provider(args: argparse.Namespace):
    if args.mode == "rules":
        return None
    return make_provider(args.provider, model=args.model, record=not args.no_record)


def cmd_check(args: argparse.Namespace) -> int:
    if args.setid:
        if args.version is None:
            args.setid, args.version = resolve_pinned(args.setid, date.fromisoformat(args.as_of) if args.as_of
                                                      else date.today())
        setid, version = args.setid, args.version
    else:
        setid, version = resolve_pinned(args.brand, date.fromisoformat(args.as_of))
    label = load_label(setid, version)
    piece = load_piece(Path(args.piece), ocr=args.ocr, render_dir=Path(args.render_dir) if args.render_dir else None)
    report = run_check(piece, label, mode=args.mode, provider=_provider(args), max_llm_calls=args.max_llm_calls,
                       on_event=None if args.quiet else _progress)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(report.model_dump_json(indent=1), encoding="utf-8")
    if args.vault_out:
        from .vault import build_payload

        payload = build_payload(report, piece, label, piece_doc_version_id=args.piece_doc,
                                label_doc_version_id=args.label_doc)
        Path(args.vault_out).write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    _print_report(report)
    return 0


def cmd_eval(args: argparse.Namespace) -> int:
    from .eval import run_eval

    summary = run_eval(args.run_name, mode=args.mode, provider=_provider(args),
                       provider_name=None if args.mode == "rules" else args.provider,
                       model=None if args.mode == "rules" else args.model, workers=args.workers,
                       letters=args.letters.split(",") if args.letters else None, limit=args.limit,
                       controls=not args.no_controls, max_llm_calls=args.max_llm_calls,
                       render_pages=not args.no_render, split=args.split,
                       on_progress=lambda message: print(message, file=sys.stderr, flush=True))
    print(json.dumps({k: summary[k] for k in ("letters", "claims", "omissions", "linking", "unconfirmed_flags",
                                              "must_fix", "controls", "dev_test", "cost_usd", "llm_calls")}, indent=1))
    return 0


def cmd_parity(args: argparse.Namespace) -> int:
    from .parity import build_parity

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(build_parity(), indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {out}")
    return 0


def cmd_label(args: argparse.Namespace) -> int:
    if args.version is not None:
        setid, version = args.name, args.version
    else:
        setid, version = resolve_pinned(args.name, date.fromisoformat(args.as_of) if args.as_of else date.today())
    label = load_label(setid, version, refresh=args.refresh)
    print(json.dumps({"setid": label.setid, "version": label.version, "brand": label.brand,
                      "effective_date": label.effective_date, "published_date": label.published_date,
                      "sections": len(label.sections), "passages": len(label.passages)}, indent=1))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m precheck", description="OPDP pre-MLR claim check.")
    parser.add_argument("-v", "--verbose", action="store_true", help="log warnings and progress details")
    sub = parser.add_subparsers(dest="command", required=True)

    def model_options(p: argparse.ArgumentParser) -> None:
        p.add_argument("--mode", choices=["llm", "rules"], default="llm")
        p.add_argument("--provider", choices=PROVIDERS, default="claude_cli",
                       help="replay answers only from data/llm_cache and never calls a model")
        p.add_argument("--model", default=DEFAULT_MODEL)
        p.add_argument("--no-record", action="store_true", help="do not write live responses to the replay cache")
        p.add_argument("--max-llm-calls", type=int, default=None, help="per piece (default 12)")

    check = sub.add_parser("check", help="check one piece against a pinned label")
    check.add_argument("piece", help="PDF, PNG or JPEG")
    who = check.add_mutually_exclusive_group(required=True)
    who.add_argument("--setid", help="label set id (with --version, or --as-of to pin)")
    who.add_argument("--brand", help="brand name; needs --as-of")
    check.add_argument("--version", type=int)
    check.add_argument("--as-of", help="YYYY-MM-DD: use the label version in force on this date")
    check.add_argument("--ocr", choices=["auto", "always", "never"], default="auto")
    check.add_argument("--render-dir", help="write page images here")
    check.add_argument("--out", help="write the Report JSON here")
    check.add_argument("--vault-out", help="write the Vault annotation payload JSON here")
    check.add_argument("--piece-doc", default="2001_0_1", help="Vault document version id of the piece")
    check.add_argument("--label-doc", default="1001_0_1", help="Vault document version id of the label")
    check.add_argument("--quiet", action="store_true")
    model_options(check)
    check.set_defaults(func=cmd_check)

    ev = sub.add_parser("eval", help="run and grade the gold letters")
    ev.add_argument("--run-name", required=True)
    ev.add_argument("--workers", type=int, default=1, help="letters processed in parallel")
    ev.add_argument("--letters", help="comma separated letter ids")
    ev.add_argument("--limit", type=int)
    ev.add_argument("--no-controls", action="store_true")
    ev.add_argument("--no-render", action="store_true", help="skip page images")
    ev.add_argument("--split", choices=["all", "dev", "test"], default="all",
                    help="dev: letters dated before 2026-01-01 and their controls; test: the rest")
    model_options(ev)
    ev.set_defaults(func=cmd_eval)

    par = sub.add_parser("parity", help="write fixtures for the TypeScript port")
    par.add_argument("--out", default="data/parity/parity.json")
    par.set_defaults(func=cmd_parity)

    lab = sub.add_parser("label", help="resolve, fetch and parse a label")
    lab.add_argument("name", help="brand or set id")
    lab.add_argument("--version", type=int)
    lab.add_argument("--as-of")
    lab.add_argument("--refresh", action="store_true", help="re-parse even when cached")
    lab.set_defaults(func=cmd_label)
    return parser


def _utf8_streams() -> None:
    """Label and piece text is full of symbols (≥, ™) that a Windows code page cannot print."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        encoding = (getattr(stream, "encoding", "") or "").lower().replace("-", "")
        if reconfigure is not None and encoding != "utf8":
            reconfigure(encoding="utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    _utf8_streams()
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(levelname)s %(message)s")
    if args.command == "check" and args.brand and not args.as_of:
        print("error: --brand needs --as-of", file=sys.stderr)
        return 2
    try:
        return args.func(args)
    except (LabelNotAvailable, DailyMedError, PieceError, LLMError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
