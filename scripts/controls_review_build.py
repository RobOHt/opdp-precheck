"""Merge the review decisions, verify them against the pinned labels, and write the reviewed controls.

Usage:
    python scripts/controls_review_build.py                 # merge, verify, write data/gold/controls*.jsonl
    python scripts/controls_review_build.py --check MODULE  # verify one decisions module, write nothing
    python scripts/controls_review_build.py --dry-run       # merge and verify, write nothing

Decisions live in scripts/controls_review_decisions_*.py (each defines DECISIONS). An optional
scripts/controls_review_overrides.py (DECISIONS) is applied last and replaces earlier decisions for the
same control; every replacement is reported.

Checks, all of which must pass before anything is written:
* every draft control has exactly one decision (approve, fix or reject) with a non-empty note;
* a fix changes the text, and its note says what changed;
* every approved or fixed control cites passages that exist in its pinned label (loaded with
  precheck.labels.load_label, offline), and its support_quote is a verbatim substring, after whitespace
  normalization, of at least one cited passage;
* repaired pairs point at an existing gold record that is a claim checkable from the label;
* the parsed label cache equals a fresh parse of the raw SPL XML (so passage ids are stable);
* no em or en dashes in fixed texts or notes (house style);
* every output line validates against precheck.models.Control, and precheck.eval.gold.load_gold loads the
  result strictly with no conflicts.
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import re
import sys
from pathlib import Path

from controls_review_common import (DRAFT, OUT_CONTROLS, OUT_REVIEW, REPO, draft, gold, label_for, norm_ws,
                                    passage_map)

sys.stdout.reconfigure(encoding="utf-8")

SCRIPTS = Path(__file__).resolve().parent
REVIEWER = "reviewer-agent"
DASHES = re.compile("[–—]")
# words a reviewer must have looked at; reported, not failed
WATCH = re.compile(r"\b(only|first|best|fast(?:er|est)?|rapid(?:ly)?|quick(?:ly)?|proven|safe(?:ly)?|"
                   r"well[- ]tolerated|remission|cure[sd]?|normal life|superior|powerful|unique|"
                   r"significant(?:ly)?|leading|#1)\b", re.I)


def load_module(path: Path) -> list[dict]:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(SCRIPTS))
    spec.loader.exec_module(mod)
    return list(mod.DECISIONS)


def check_labels_stable(pairs: set[tuple[str, int]]) -> list[str]:
    from precheck.labels import parse_spl
    from precheck.labels.dailymed import zip_url

    errors = []
    for setid, version in sorted(pairs):
        cached = label_for(setid, version)
        xml = (REPO / "data" / "raw" / "labels" / setid / f"v{version}.xml").read_bytes()
        fresh = parse_spl(xml, source_url=zip_url(setid, version), published_date=cached.published_date)
        if [(p.id, p.text) for p in cached.passages] != [(p.id, p.text) for p in fresh.passages]:
            errors.append(f"label cache differs from a fresh parse: {setid} v{version}")
    return errors


def verify(decisions: dict[str, dict], *, partial: bool) -> tuple[list[dict], list[str], list[str]]:
    """(final controls in draft order, errors, warnings)."""
    _, records = gold()
    rows = draft()
    by_id = {r["control_id"]: r for r in rows}
    errors: list[str] = []
    warnings: list[str] = []
    for cid in decisions:
        if cid not in by_id:
            errors.append(f"{cid}: not a draft control")
    out = []
    for row in rows:
        cid = row["control_id"]
        dec = decisions.get(cid)
        if dec is None:
            if not partial:
                errors.append(f"{cid}: no decision")
            continue
        if dec["decision"] not in ("approve", "fix", "reject"):
            errors.append(f"{cid}: bad decision {dec['decision']!r}")
            continue
        if not dec.get("note", "").strip():
            errors.append(f"{cid}: empty note")
        if DASHES.search(dec.get("note", "")):
            errors.append(f"{cid}: em or en dash in note")
        if dec["decision"] == "reject":
            continue
        final = dict(row)
        if dec["decision"] == "fix":
            if norm_ws(dec["text"]) == norm_ws(row["text"]):
                errors.append(f"{cid}: fix does not change the text")
            final["text"] = norm_ws(dec["text"])
            if DASHES.search(final["text"]):
                errors.append(f"{cid}: em or en dash in fixed text")
            for key in ("support_passage_ids", "support_quote"):
                if key in dec:
                    final[key] = dec[key]
        final["reviewer"] = REVIEWER
        final["review_note"] = dec["note"].strip()
        label = label_for(final["setid"], final["version"])
        pm = passage_map(label)
        missing = [pid for pid in final["support_passage_ids"] if pid not in pm]
        if missing:
            errors.append(f"{cid}: passage ids not in {label.brand} v{label.version}: {missing}")
        if not final["support_passage_ids"]:
            errors.append(f"{cid}: no support passages")
        quote = norm_ws(final["support_quote"])
        if not quote:
            errors.append(f"{cid}: empty support quote")
        elif not any(quote in norm_ws(pm[pid].text) for pid in final["support_passage_ids"] if pid in pm):
            errors.append(f"{cid}: support quote is not verbatim in any cited passage: {quote[:80]!r}")
        if final["kind"] == "repaired_pair":
            rec = records.get(final["pair_of"] or "")
            if rec is None:
                errors.append(f"{cid}: pair_of {final['pair_of']!r} is not a gold record")
            elif rec["record_kind"] != "claim" or not rec["checkable_from_label"]:
                errors.append(f"{cid}: pair_of {final['pair_of']} is not a checkable claim record")
        hits = sorted({m.group(0).lower() for m in WATCH.finditer(final["text"])})
        if hits:
            warnings.append(f"{cid} [{dec['decision']}] watch words {hits}")
        out.append(final)
    return out, errors, warnings


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    from precheck.models import Control

    decisions: dict[str, dict] = {}
    errors: list[str] = []
    if args.check:
        path = Path(args.check)
        if not path.is_absolute():
            path = SCRIPTS / path.name
        modules = [path]
    else:
        modules = sorted(SCRIPTS.glob("controls_review_decisions_*.py"))
    for path in modules:
        for dec in load_module(path):
            cid = dec["control_id"]
            if cid in decisions:
                errors.append(f"{cid}: decided twice ({path.name})")
            decisions[cid] = dec
    overridden = []
    overrides = SCRIPTS / "controls_review_overrides.py"
    if not args.check and overrides.exists():
        for dec in load_module(overrides):
            cid = dec["control_id"]
            prev = decisions.get(cid)
            if prev is not None and prev != dec:
                overridden.append(f"{cid}: {prev['decision']} -> {dec['decision']}")
            decisions[cid] = dec

    final, verrors, warnings = verify(decisions, partial=bool(args.check))
    errors += verrors
    pairs = {(r["setid"], r["version"]) for r in draft()}
    if not args.check:
        errors += check_labels_stable(pairs)
    for row in final:
        try:
            Control.model_validate(row)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{row['control_id']}: does not validate as Control: {str(exc).splitlines()[0]}")

    kinds = {r["control_id"]: r["kind"] for r in draft()}
    counts = collections.Counter((kinds[c], d["decision"]) for c, d in decisions.items() if c in kinds)
    print(f"decisions: {len(decisions)} of {len(draft())} draft controls from {len(modules)} module(s)")
    for kind in ("label_faithful", "repaired_pair"):
        print(f"  {kind:15s} " + "  ".join(f"{d} {counts[(kind, d)]}" for d in ("approve", "fix", "reject")))
    if overridden:
        print(f"overrides applied: {len(overridden)}")
        for line in overridden:
            print(f"  {line}")
    if warnings and not args.quiet:
        print(f"watch words (look, do not fail): {len(warnings)}")
        for line in warnings:
            print(f"  {line}")
    if errors:
        print(f"ERRORS: {len(errors)}")
        for line in errors:
            print(f"  {line}")
        sys.exit(1)
    print(f"verified: {len(final)} approved or fixed controls, every support quote verbatim in a cited passage")
    if args.check or args.dry_run:
        return

    with OUT_CONTROLS.open("w", encoding="utf-8", newline="\n") as fh:
        for row in final:
            fh.write(json.dumps(Control.model_validate(row).model_dump(), ensure_ascii=False) + "\n")
    with OUT_REVIEW.open("w", encoding="utf-8", newline="\n") as fh:
        for row in draft():
            dec = decisions[row["control_id"]]
            fh.write(json.dumps({"control_id": row["control_id"], "kind": row["kind"], "decision": dec["decision"],
                                 "note": dec["note"].strip()}, ensure_ascii=False) + "\n")

    from precheck.eval.gold import load_gold

    gs = load_gold(strict=True)
    ids = {c.control_id for c in gs.controls}
    if ids != {r["control_id"] for r in final} or gs.conflicts:
        sys.exit(f"load_gold mismatch: {len(ids)} controls loaded, conflicts {gs.conflicts[:3]}")
    print(f"wrote {OUT_CONTROLS.relative_to(REPO)} ({len(final)}) and {OUT_REVIEW.relative_to(REPO)} "
          f"({len(draft())}); load_gold(strict=True) loads {len(ids)} controls, no conflicts")
    print(f"draft untouched: {DRAFT.relative_to(REPO)}")


if __name__ == "__main__":
    main()
