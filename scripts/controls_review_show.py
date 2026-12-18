"""Print what the reviewer needs for one letter's draft controls.

Usage:
    python scripts/controls_review_show.py LETTER_SUBSTRING [--no-ind] [--k k1,k2]
    python scripts/controls_review_show.py LETTER_SUBSTRING --find REGEX [--max N]
    python scripts/controls_review_show.py LETTER_SUBSTRING --section SECTION_ID [--grep REGEX]
    python scripts/controls_review_show.py LETTER_SUBSTRING --toc

For every control: the text, the support quote, every cited passage in full with its section title, and
for repaired pairs the FDA cited claim, its reasoning and the letter's quote. The Indications and Usage
section is printed once per letter (unless --no-ind).
"""
from __future__ import annotations

import argparse
import re
import sys

from controls_review_common import draft, gold, label_for, passage_map, section_map, section_text

sys.stdout.reconfigure(encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("letter")
    ap.add_argument("--no-ind", action="store_true")
    ap.add_argument("--k")
    ap.add_argument("--find")
    ap.add_argument("--max", type=int, default=100000)
    ap.add_argument("--section")
    ap.add_argument("--grep")
    ap.add_argument("--toc", action="store_true")
    args = ap.parse_args()

    letters, records = gold()
    rows = [r for r in draft() if args.letter.lower() in r["letter_id"].lower()]
    if not rows:
        sys.exit("no controls match")
    letter_ids = sorted({r["letter_id"] for r in rows})
    for lid in letter_ids:
        letter = letters[lid]
        lrows = [r for r in rows if r["letter_id"] == lid]
        label = label_for(lrows[0]["setid"], lrows[0]["version"])
        pm, sm = passage_map(label), section_map(label)
        if args.find:
            pat = re.compile(args.find, re.I)
            for p in label.passages:
                if pat.search(p.text):
                    print(f"{p.id} [{sm[p.section_id].title}] <{p.kind}> {p.text[: args.max]}")
            continue
        if args.section:
            print(section_text(label, args.section, grep=args.grep))
            continue
        if args.toc:
            for s in label.sections:
                print(f"{'  ' * (s.level - 1)}{s.id} {s.code} {s.title[:100]}")
            continue
        print(f"=== {lid} | {letter['letter_type']} | {letter['material_type']}")
        print(f"    {letter['material_description']}")
        print(f"    LABEL {label.brand} {label.setid} v{label.version} eff {label.effective_date}: {label.title[:160]}")
        if not args.no_ind:
            for s in label.sections:
                if s.code == "34067-9" and s.parent_id is None:
                    print(section_text(label, s.id))
        for r in lrows:
            k = r["control_id"].rsplit("#", 1)[1]
            if args.k and k not in args.k.split(","):
                continue
            print(f"\n--- {k} [{r['kind']}]" + (f" pairs {r['pair_of'].rsplit('#', 1)[1]}" if r["pair_of"] else ""))
            if r["pair_of"]:
                rec = records[r["pair_of"]]
                print(f"  ORIG : {rec['claim_text']}")
                print(f"  LOC  : {rec['location']} | cats={rec['categories']} | checkable={rec['checkable_from_label']}"
                      f" | other_ref={rec['needs_other_reference']}")
                print(f"  WHY  : {rec['fda_reasoning']}")
                print(f"  FDAQ : {rec['fda_quote']}")
                print(f"  SECS : {rec['label_sections_cited']}")
            print(f"  TEXT : {r['text']}")
            print(f"  QUOTE: {r['support_quote']}")
            for pid in r["support_passage_ids"]:
                p = pm.get(pid)
                if p is None:
                    print(f"    {pid}: MISSING")
                    continue
                print(f"    {pid.rsplit('#', 1)[1]} [{sm[p.section_id].title}] <{p.kind}> {p.text}")


if __name__ == "__main__":
    main()
