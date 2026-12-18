"""Print what a controls writer needs for one letter: its records and the key sections of its pinned label.

Usage:
    python scripts/controls_dump.py <letter_id> [--parts rec,ind,bw,wp,dose,ar,cs,toc] [--max N] [--grep REGEX]
    python scripts/controls_dump.py <letter_id> --section <section_id> [--grep REGEX]
    python scripts/controls_dump.py <letter_id> --find REGEX      (search every passage)
"""
from __future__ import annotations

import argparse
import re
import sys

from controls_common import LOINC, gold, label_for, letter_records, print_section

sys.stdout.reconfigure(encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("letter_id")
    ap.add_argument("--parts", default="rec,toc,ind,bw,wp,ar,cs")
    ap.add_argument("--max", type=int, default=700)
    ap.add_argument("--section")
    ap.add_argument("--grep")
    ap.add_argument("--find")
    args = ap.parse_args()

    letters, _ = gold()
    letter = letters[args.letter_id]
    lab = letter["label"]
    label = label_for(lab["setid"], int(lab["version"]))
    parts = set(args.parts.split(","))

    if args.find:
        pat = re.compile(args.find, re.I)
        secs = {s.id: s for s in label.sections}
        for p in label.passages:
            if pat.search(p.text):
                print(f"{p.id} [{secs[p.section_id].title}] <{p.kind}> {p.text[: args.max]}")
        return
    if args.section:
        print_section(label, args.section, max_chars=None, grep=args.grep)
        return

    print(f"LETTER {letter['letter_id']} | {letter['letter_type']} | {letter['material_type']}")
    print(f"  {letter['material_description']}")
    print(f"  scope: {letter['scope_note']}")
    print(f"LABEL {label.title[:200]} | {label.setid} v{label.version} eff {label.effective_date}")

    if "rec" in parts:
        print("RECORDS")
        for r in letter_records(letter["letter_id"]):
            flag = "CHECKABLE" if r["checkable_from_label"] else "not-checkable"
            print(f"  {r['record_id']} {r['record_kind']} {flag} cats={r['categories']}")
            if r["claim_text"]:
                print(f"    CLAIM: {r['claim_text']}")
            print(f"    WHY: {r['fda_reasoning']}")
    top = [s for s in label.sections if s.parent_id is None]
    if "toc" in parts:
        print("TOC")
        for s in label.sections:
            if s.level <= 2:
                print(f"  {'  ' * (s.level - 1)}{s.id} {s.code} {s.title[:90]}")
    wanted = {"ind": "34067-9", "bw": "34066-1", "dose": "34068-7", "ar": "34084-4", "cs": "34092-7",
              "wp": "43685-7"}
    for key, code in wanted.items():
        if key not in parts:
            continue
        for s in top:
            if s.code == code or (key == "wp" and s.code == "34071-1"):
                print(f"== {LOINC.get(code, code)}")
                if key == "wp":
                    for sub in label.sections:
                        if sub.parent_id == s.id:
                            print(f"  {sub.id} {sub.title}")
                    print_section(label, s.id, max_chars=160, grep=args.grep)
                elif key == "ar":
                    print_section(label, s.id, max_chars=args.max,
                                  grep=args.grep or r"most common|most frequent")
                else:
                    print_section(label, s.id, max_chars=args.max, grep=args.grep)


if __name__ == "__main__":
    main()
