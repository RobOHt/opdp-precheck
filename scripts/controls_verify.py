"""Verify data/gold/controls.draft.jsonl (docs/CONTROLS_BRIEF.md, Part 1, step 4).

Hard checks (errors, exit code 1):
* every row validates as precheck.models.Control; control_id is f"{letter_id}#k{n}", numbered 1..n per letter
* letter_id is an in scope gold letter and setid/version are that letter's pinned label
* author "writer-agent", reviewer and review_note null
* every support passage id exists in the loaded label
* support_quote is a verbatim substring (after whitespace normalization only) of one cited passage
* three label_faithful controls per in scope letter; at most two repaired pairs, each pairing a distinct
  checkable claim record of the same letter
* every number in the control text appears in the cited passages
* no em or en dashes; no exclusivity, superlative or absolute safety words; no outcome or timing words
  (remission, fast, ...) that the cited passages do not use. A data module may allow a listed word for one
  control with `lint_ok`, which this file re-checks against the writer's data modules.

Usage: python scripts/controls_verify.py [path]
"""
from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from controls_common import DRAFT, gold, label_for, norm_ws, passage_map, read_jsonl

sys.stdout.reconfigure(encoding="utf-8")

from precheck.models import Control  # noqa: E402

# Words a careful reviewer would not pass without a specific reason. Matched case insensitively.
BANNED = {
    "only": r"\bonly\b",
    "first": r"\bfirst\b(?![- ](?:line|doses?|injection|infusion|cycle|treatment|part|phase|weeks?|months?|years?|days?|\d))",
    "best": r"\bbest\b",
    "better": r"\bbetter\b",
    "superior": r"\bsuperior",
    "proven": r"\bproven\b",
    "unique": r"\bunique\b",
    "unparalleled": r"\bunparalleled\b",
    "breakthrough": r"\bbreakthrough\b",
    "revolutionary": r"\brevolution",
    "powerful": r"\bpowerful\b",
    "strongest": r"\bstrongest\b",
    "fastest": r"\bfastest\b",
    "leading": r"\bleading\b",
    "#1": r"#\s?1\b",
    "unlike": r"\bunlike\b",
    "outperform": r"\boutperform",
    "most+adjective": r"\bmost (?:effective|powerful|potent|advanced|prescribed|trusted|complete)\b",
    "safe": r"\bsafe(?:ly|ty profile you can trust)?\b",
    "no side effects": r"\bno side effects\b",
    "well tolerated": r"\bwell[- ]tolerated\b",
    "gentle": r"\bgentle\b",
    "guarantee": r"\bguarantee",
    "miracle": r"\bmiracle",
}
# Outcome and timing words allowed only when a cited passage uses the same stem.
OUTCOME = {
    "fast": r"\bfast(?:er)?\b",
    "rapid": r"\brapid(?:ly)?\b",
    "quick": r"\bquick(?:ly|er)?\b",
    "immediate": r"\bimmediate(?:ly)?\b",
    "remission": r"\bremission",
    "heal": r"\bheal(?:s|ed|ing)?\b",
    "cure": r"\bcur(?:e|es|ed|ative)\b",
    "normal life": r"\bnormal (?:life|lives)\b",
    "clear": r"\bclear(?:er|ed)?\b",
    "freedom": r"\bfreedom\b",
    "symptom free": r"\bsymptom[- ]free\b",
    "durable": r"\bdurab(?:le|ility)\b",
    "lasting": r"\blasting\b",
    "life-changing": r"\blife[- ]chang",
}
DASHES = "–—―−"
NUM = re.compile(r"(?<![\w.])(\d+(?:,\d{3})*(?:\.\d+)?)")


def numbers_in(text: str) -> list[str]:
    return [m.group(1).replace(",", "") for m in NUM.finditer(text)]


def number_present(num: str, hay: str) -> bool:
    hay = hay.replace(",", "")
    return re.search(rf"(?<![\d.]){re.escape(num)}(?!\d|\.\d)", hay) is not None


def lint_text(text: str, cited_text: str, lint_ok: tuple[str, ...] = ()) -> list[str]:
    """Problems with the claim wording itself. Returns messages (empty when clean)."""
    problems = []
    if any(ch in text for ch in DASHES):
        problems.append("contains an em or en dash")
    low = text.lower()
    cited = cited_text.lower()
    for name, pat in BANNED.items():
        if name in lint_ok:
            continue
        if re.search(pat, low):
            problems.append(f"uses '{name}'")
    for name, pat in OUTCOME.items():
        if name in lint_ok:
            continue
        if re.search(pat, low) and not re.search(pat, cited):
            problems.append(f"uses '{name}' but no cited passage does")
    missing = [n for n in numbers_in(text) if not number_present(n, cited_text)]
    if missing:
        problems.append(f"numbers not in cited passages: {sorted(set(missing))}")
    return problems


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:\.[0-9]+)?%?", text.lower())


def retained_share(original: str, repaired: str) -> float:
    """Share of the original claim's tokens that the repaired text keeps (multiset)."""
    a, b = Counter(tokens(original)), Counter(tokens(repaired))
    total = sum(a.values())
    return sum((a & b).values()) / total if total else 0.0


def writer_lint_ok(controls: list[dict] | None = None) -> dict[tuple[str, str], tuple[str, ...]]:
    """(letter_id, text) -> lint_ok, from the given writer rows or else from every data module."""
    if controls is None:
        from controls_build import collect  # local import: build imports this module too

        controls = collect()[0]
    return {(row["letter_id"], norm_ws(row["text"])): tuple(row.get("lint_ok") or ()) for row in controls}


def verify(path: Path = DRAFT, *, quiet: bool = False) -> int:
    return verify_rows(read_jsonl(path), label=str(path), quiet=quiet)


def verify_rows(rows: list[dict], *, letters_subset: set[str] | None = None, label: str = "rows",
                quiet: bool = False, controls: list[dict] | None = None) -> int:
    """Run every check on built rows. With `letters_subset`, per letter counts cover only those letters.
    `controls` are the writer rows the built rows came from (for `lint_ok`); default: every data module."""
    letters, records = gold()
    in_scope = {lid for lid, x in letters.items() if x["in_scope"]}
    allow = writer_lint_ok(controls)
    errors: list[str] = []
    warnings: list[str] = []
    per_letter: dict[str, list[dict]] = defaultdict(list)
    seen_ids: set[str] = set()
    seen_text: dict[str, str] = {}

    for i, row in enumerate(rows, 1):
        where = f"line {i} {row.get('control_id')}"
        try:
            c = Control.model_validate(row)
        except Exception as exc:  # pydantic ValidationError
            errors.append(f"{where}: does not validate as Control: {exc}")
            continue
        if c.control_id in seen_ids:
            errors.append(f"{where}: duplicate control_id")
        seen_ids.add(c.control_id)
        if c.letter_id not in in_scope:
            errors.append(f"{where}: letter {c.letter_id} is not an in scope gold letter")
            continue
        letter = letters[c.letter_id]
        if (c.setid, c.version) != (letter["label"]["setid"], int(letter["label"]["version"])):
            errors.append(f"{where}: setid/version {c.setid} v{c.version} is not the letter's pinned label")
        if c.author != "writer-agent" or c.reviewer is not None or c.review_note is not None:
            errors.append(f"{where}: author/reviewer/review_note not set as the brief requires")
        if not re.fullmatch(re.escape(c.letter_id) + r"#k\d+", c.control_id):
            errors.append(f"{where}: control_id is not f'{{letter_id}}#k{{n}}'")
        key = norm_ws(c.text).lower()
        if key in seen_text:
            errors.append(f"{where}: same text as {seen_text[key]}")
        seen_text[key] = c.control_id
        per_letter[c.letter_id].append(row)

        pm = passage_map(label_for(c.setid, c.version))
        missing = [pid for pid in c.support_passage_ids if pid not in pm]
        if not c.support_passage_ids:
            errors.append(f"{where}: no support passages")
        if missing:
            errors.append(f"{where}: passage ids not in label: {missing}")
        cited = [pm[pid] for pid in c.support_passage_ids if pid in pm]
        quote = norm_ws(c.support_quote)
        if not quote:
            errors.append(f"{where}: empty support_quote")
        elif not any(quote in norm_ws(p.text) for p in cited):
            errors.append(f"{where}: support_quote is not verbatim in any cited passage: {quote[:120]!r}")
        cited_text = " \n ".join(p.text for p in cited)
        for problem in lint_text(c.text, cited_text, allow.get((c.letter_id, norm_ws(c.text)), ())):
            errors.append(f"{where}: {problem}")

        if c.kind == "label_faithful":
            if c.pair_of is not None:
                errors.append(f"{where}: label_faithful with pair_of set")
        else:
            rec = records.get(c.pair_of or "")
            if rec is None:
                errors.append(f"{where}: pair_of {c.pair_of} is not a gold record")
            elif rec["letter_id"] != c.letter_id:
                errors.append(f"{where}: pair_of {c.pair_of} belongs to another letter")
            elif rec["record_kind"] != "claim" or not rec["checkable_from_label"]:
                errors.append(f"{where}: pair_of {c.pair_of} is not a checkable claim record")
            else:
                share = retained_share(rec["claim_text"] or "", c.text)
                if share < 0.4:
                    warnings.append(f"{where}: keeps {share:.0%} of the original claim's words")

    for lid in sorted(in_scope if letters_subset is None else (letters_subset & in_scope)):
        rows_l = per_letter.get(lid, [])
        n_lf = sum(r["kind"] == "label_faithful" for r in rows_l)
        pairs = [r["pair_of"] for r in rows_l if r["kind"] == "repaired_pair"]
        if n_lf != 3:
            errors.append(f"{lid}: {n_lf} label_faithful controls, expected 3")
        if len(pairs) > 2:
            errors.append(f"{lid}: {len(pairs)} repaired pairs, at most 2 allowed")
        if len(set(pairs)) != len(pairs):
            errors.append(f"{lid}: the same record is repaired twice")
        ids = [r["control_id"] for r in rows_l]
        expected = [f"{lid}#k{n}" for n in range(1, len(rows_l) + 1)]
        if ids != expected:
            errors.append(f"{lid}: control ids {ids} are not numbered 1..n in file order")

    if not quiet:
        by_kind = Counter(r["kind"] for r in rows)
        by_year = defaultdict(Counter)
        for r in rows:
            by_year[letters[r["letter_id"]]["date"][:4]][r["kind"]] += 1
        print(f"{label}: {len(rows)} controls for {len(per_letter)} of {len(in_scope)} in scope letters")
        print("  by kind:", dict(by_kind))
        for year in sorted(by_year):
            print(f"  {year}: {dict(by_year[year])}")
        for w in warnings:
            print("WARN", w)
        for e in errors:
            print("ERROR", e)
        print("OK, all checks pass" if not errors else f"{len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(verify(Path(sys.argv[1]) if len(sys.argv) > 1 else DRAFT))
