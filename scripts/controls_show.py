"""Print draft controls for reading: text, quote, and for repaired pairs the FDA cited original.

Usage: python scripts/controls_show.py [LETTER_SUBSTRING ...] [--passages]
"""
from __future__ import annotations

import sys

from controls_common import DRAFT, gold, label_for, passage_map, read_jsonl

sys.stdout.reconfigure(encoding="utf-8")


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    show_passages = "--passages" in sys.argv
    _, records = gold()
    for row in read_jsonl(DRAFT):
        if args and not any(a.lower() in row["control_id"].lower() for a in args):
            continue
        head = f"{row['control_id']} [{row['kind']}]"
        if row["pair_of"]:
            head += f" pairs {row['pair_of'].rsplit('#', 1)[1]}"
        print(head)
        if row["pair_of"]:
            print(f"  ORIG : {records[row['pair_of']]['claim_text']}")
            print(f"  WHY  : {records[row['pair_of']]['fda_reasoning']}")
        print(f"  TEXT : {row['text']}")
        print(f"  QUOTE: {row['support_quote']}")
        if show_passages:
            pm = passage_map(label_for(row["setid"], row["version"]))
            for pid in row["support_passage_ids"]:
                print(f"    {pid.rsplit('#', 1)[1]}: {pm[pid].text}")
        else:
            print(f"  PIDS : {len(row['support_passage_ids'])}")


if __name__ == "__main__":
    main()
