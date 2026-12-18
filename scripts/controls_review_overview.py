"""Overview of the draft for planning the review: per letter counts, material type, and for repaired pairs
the share of the original FDA cited words kept and near duplicate repairs within a letter.

Usage: python scripts/controls_review_overview.py
"""
from __future__ import annotations

import collections
import re
import sys

from controls_review_common import draft, gold

sys.stdout.reconfigure(encoding="utf-8")
TOK = re.compile(r"[a-z0-9.%]+")


def toks(text: str) -> list[str]:
    return TOK.findall(text.lower())


def kept_share(orig: str, new: str) -> float:
    o, n = collections.Counter(toks(orig)), collections.Counter(toks(new))
    total = sum(o.values())
    return sum(min(c, n[w]) for w, c in o.items()) / total if total else 0.0


def jaccard(a: str, b: str) -> float:
    sa, sb = set(toks(a)), set(toks(b))
    return len(sa & sb) / len(sa | sb) if sa | sb else 0.0


def main() -> None:
    letters, records = gold()
    rows = draft()
    by_letter = collections.defaultdict(list)
    for r in rows:
        by_letter[r["letter_id"]].append(r)
    for lid, lrows in by_letter.items():
        lt = letters[lid]
        n_lf = sum(r["kind"] == "label_faithful" for r in lrows)
        n_rp = len(lrows) - n_lf
        print(f"{lid} | {lt['material_type']} | lf {n_lf} rp {n_rp}")
        rps = [r for r in lrows if r["kind"] == "repaired_pair"]
        for r in rps:
            orig = records[r["pair_of"]]["claim_text"] or ""
            print(f"    {r['control_id'].rsplit('#', 1)[1]} pairs {r['pair_of'].rsplit('#', 1)[1]} "
                  f"kept {kept_share(orig, r['text']):.0%}")
        for i, a in enumerate(rps):
            for b in rps[i + 1:]:
                j = jaccard(a["text"], b["text"])
                if j >= 0.5:
                    print(f"    near duplicate {a['control_id'].rsplit('#', 1)[1]} / "
                          f"{b['control_id'].rsplit('#', 1)[1]} jaccard {j:.2f}")


if __name__ == "__main__":
    main()
