"""Reviewer QA: surface controls that deserve a second look, across all draft controls.

Usage: python scripts/controls_review_qa.py [--only aa,design,comparator,mc]

* aa:         the label's Indications section mentions accelerated approval, and an indication-like control
              does not.
* design:     a cited Clinical Studies passage says single arm or open label, and the control text names no
              design (single arm, open label, no comparison, no placebo, uncontrolled).
* comparator: a cited passage mentions placebo or a comparator, and the control has exactly one percentage.
* mc:         a "most common" control printed next to the label's own most common statements.
The current decision for each surfaced control is printed so the reviewer can compare.
"""
from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

from controls_review_common import draft, label_for, passage_map, section_map

sys.stdout.reconfigure(encoding="utf-8")
SCRIPTS = Path(__file__).resolve().parent


def decisions() -> dict[str, dict]:
    out: dict[str, dict] = {}
    paths = sorted(SCRIPTS.glob("controls_review_decisions_*.py"))
    over = SCRIPTS / "controls_review_overrides.py"
    for path in paths + ([over] if over.exists() else []):
        spec = importlib.util.spec_from_file_location(path.stem, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for d in mod.DECISIONS:
            out[d["control_id"]] = d
    return out


IND_LIKE = re.compile(r"\b(indicated|used to treat|prescription medicine|is a prescription|approved for|"
                      r"is for (?:adults|patients|people|the treatment))\b", re.I)
DESIGN = re.compile(r"single[- ]arm|open[- ]label|no (?:comparison|comparator|placebo|control)|uncontrolled|"
                    r"not (?:randomized|controlled)|without a (?:comparison|control|placebo)", re.I)
PCT = re.compile(r"\d+(?:\.\d+)?\s?%")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="aa,design,comparator,mc")
    args = ap.parse_args()
    want = set(args.only.split(","))
    dec = decisions()
    for row in draft():
        cid = row["control_id"]
        d = dec.get(cid, {})
        text = d.get("text", row["text"])
        label = label_for(row["setid"], row["version"])
        pm, sm = passage_map(label), section_map(label)
        cited = [pm[p] for p in d.get("support_passage_ids", row["support_passage_ids"]) if p in pm]
        flags = []
        if "aa" in want and IND_LIKE.search(text):
            ind = [p.text for p in label.passages if sm[p.section_id].code == "34067-9"
                   or (sm[p.section_id].parent_id and sm.get(sm[p.section_id].parent_id)
                       and sm[sm[p.section_id].parent_id].code == "34067-9")]
            if any("accelerated approval" in t.lower() for t in ind) and "accelerated approval" not in text.lower():
                flags.append("aa: label indication has accelerated approval language, control does not")
        if "design" in want:
            cs = [p for p in cited if re.search(r"single[- ]arm|open[- ]label", p.text, re.I)]
            if cs and not DESIGN.search(text) and PCT.search(text):
                flags.append("design: cited passage is single arm or open label; control names no design")
        if "comparator" in want:
            if len(set(PCT.findall(text))) == 1 and any(re.search(r"placebo|vehicle|comparator|versus|vs\.?\b",
                                                                  p.text, re.I) for p in cited):
                flags.append("comparator: one percentage, cited passages mention a comparator")
        if "mc" in want and re.search(r"most common", text, re.I):
            mc = [p.text for p in label.passages if re.search(r"most common", p.text, re.I)
                  and re.search(r"adverse reactions|side effects", p.text, re.I)]
            flags.append("mc: label says:\n        " + "\n        ".join(t[:600] for t in mc[:4]))
        if flags:
            print(f"\n{cid} [{row['kind']}] decision={d.get('decision')}")
            print(f"  TEXT: {text}")
            for f in flags:
                print(f"  ! {f}")


if __name__ == "__main__":
    main()
