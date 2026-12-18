"""Second review aid: print draft controls with their cited passages (and the FDA record for pairs), next to the
current decision, note and any fixed text.

Usage: python scripts/controls_review_second.py LETTER_SUBSTRING k4,k5 [LETTER_SUBSTRING k1 ...] [--brief]
--brief prints only the decision, note and the final text (no passages).
"""
from __future__ import annotations

import sys

from controls_review_common import draft, gold, label_for, passage_map, section_map
from controls_review_qa import decisions

sys.stdout.reconfigure(encoding="utf-8")


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    brief = "--brief" in sys.argv
    _, records = gold()
    dec = decisions()
    pairs = list(zip(args[0::2], args[1::2]))
    for letter, ks in pairs:
        for row in draft():
            if letter.lower() not in row["control_id"].lower():
                continue
            k = row["control_id"].rsplit("#", 1)[1]
            if ks != "all" and k not in ks.split(","):
                continue
            d = dec.get(row["control_id"], {})
            print(f"\n=== {row['control_id']} [{row['kind']}] -> {d.get('decision')}")
            if row["pair_of"]:
                rec = records[row["pair_of"]]
                print(f"  ORIG : {rec['claim_text']}")
                if not brief:
                    print(f"  WHY  : {rec['fda_reasoning']}")
                    print(f"  FDAQ : {rec['fda_quote']}")
            print(f"  DRAFT: {row['text']}")
            if d.get("text"):
                print(f"  FIXED: {d['text']}")
            print(f"  NOTE : {d.get('note')}")
            if brief:
                continue
            label = label_for(row["setid"], row["version"])
            pm, sm = passage_map(label), section_map(label)
            print(f"  QUOTE: {d.get('support_quote', row['support_quote'])}")
            for pid in d.get("support_passage_ids", row["support_passage_ids"]):
                p = pm[pid]
                print(f"    {pid.rsplit('#', 1)[1]} [{sm[p.section_id].title[:40]}] {p.text}")


if __name__ == "__main__":
    main()
