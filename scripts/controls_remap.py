"""Remap control support_passage_ids after a label parser change.

Usage: python scripts/controls_remap.py [--write]

Reads the old parse from the label cache (data/labels/<setid>/v<n>.json, before it is refreshed) and the new
parse from the raw SPL XML. Each cited passage follows its own text into the new parse: the same id when
the text is unchanged, else the new passage with the same text, else the one that contains it or that it
contains (a paragraph the old parser split or merged), preferring the same section and kind. Then the
verbatim support_quote must sit in at least one mapped passage; when it does not, the new passage that
holds the quote is added. Only support_passage_ids change: never the text, the quote or the review fields.
Without --write it only reports. Quotes found in no new passage are listed and left for the data owner.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.stdout.reconfigure(encoding="utf-8")

from precheck.labels import parse_spl  # noqa: E402
from precheck.labels.dailymed import zip_url  # noqa: E402
from precheck.labels.store import cached_label_path, raw_xml_path  # noqa: E402
from precheck.models import Label, Passage  # noqa: E402

CONTROLS = REPO / "data" / "gold" / "controls.jsonl"
DRAFT = REPO / "data" / "gold" / "controls.draft.jsonl"   # remapped the same way, so review checks hold
WS = re.compile(r"\s+")
SIMILAR = 0.85   # a changed passage counts as the same one at this similarity or above


def norm(text: str) -> str:
    return WS.sub(" ", text).strip()


def follow(old: Passage, new: Label, new_by_id: dict[str, Passage]) -> str | None:
    """The new passage id that carries the old passage's text."""
    old_text = norm(old.text)
    same = new_by_id.get(old.id)
    if same is not None and norm(same.text) == old_text:
        return old.id

    def rank(p: Passage) -> tuple:
        return (p.section_id == old.section_id, p.kind == old.kind,
                difflib.SequenceMatcher(None, norm(p.text), old_text).ratio())

    exact = [p for p in new.passages if norm(p.text) == old_text]
    if exact:
        return max(exact, key=rank).id
    overlapping = [p for p in new.passages
                   if old_text in norm(p.text) or (len(norm(p.text)) > 20 and norm(p.text) in old_text)]
    if overlapping:
        return max(overlapping, key=rank).id
    # The text itself changed a little (a restored superscript or dash): the most similar passage of the
    # same section, when it is clearly the same passage.
    same_section = [p for p in new.passages if p.section_id == old.section_id]
    best = max(same_section, key=rank, default=None)
    if best is not None and difflib.SequenceMatcher(None, norm(best.text), old_text).ratio() >= SIMILAR:
        return best.id
    return None


def holder(quote: str, new: Label, near: list[Passage]) -> str | None:
    """The new passage that contains the quote, preferring the sections the control already cites."""
    candidates = [p for p in new.passages if quote in norm(p.text)]
    if not candidates:
        return None
    sections = {p.section_id for p in near}
    return max(candidates, key=lambda p: (p.section_id in sections, p.kind != "table")).id


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="rewrite controls.jsonl and controls.draft.jsonl")
    args = ap.parse_args()
    labels: dict[tuple[str, int], tuple[Label | None, Label]] = {}
    for path in (CONTROLS, DRAFT):
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        changed = unresolved = 0
        for row in rows:
            key = (row["setid"], row["version"])
            if key not in labels:
                cache = cached_label_path(*key)
                old_label = Label.model_validate_json(cache.read_text(encoding="utf-8")) if cache.exists() else None
                labels[key] = (old_label, parse_spl(raw_xml_path(*key).read_bytes(), source_url=zip_url(*key)))
            ids, problems = remap(row, *labels[key])
            unresolved += len(problems)
            for problem in problems:
                print(f"UNRESOLVED {path.name} {row['control_id']}: {problem}")
            if ids != row["support_passage_ids"]:
                changed += 1
                print(f"{path.name} {row['control_id']}: {row['support_passage_ids']} -> {ids}")
                row["support_passage_ids"] = ids
        print(f"{path.name}: {changed} controls remapped, {unresolved} ids unresolved, {len(rows)} controls")
        if args.write:
            path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
            print(f"wrote {path}")


def remap(row: dict, old_label: Label | None, new_label: Label) -> tuple[list[str], list[str]]:
    """(new support ids, problems) for one control."""
    old_by_id = {p.id: p for p in old_label.passages} if old_label else {}
    new_by_id = {p.id: p for p in new_label.passages}
    quote = norm(row["support_quote"])
    ids: list[str] = []
    problems: list[str] = []
    for pid in row["support_passage_ids"]:
        old = old_by_id.get(pid)
        target = follow(old, new_label, new_by_id) if old is not None else (pid if pid in new_by_id else None)
        if target is None:
            problems.append(f"passage {pid} has no counterpart in the new parse")
            target = pid
        ids.append(target)
    ids = list(dict.fromkeys(ids))
    if not any(quote in norm(new_by_id[i].text) for i in ids if i in new_by_id):
        extra = holder(quote, new_label, [new_by_id[i] for i in ids if i in new_by_id])
        if extra is None:
            problems.append(f"quote in no passage of the new parse: {quote[:90]!r}")
        else:
            ids.append(extra)
    return ids, problems


if __name__ == "__main__":
    main()
