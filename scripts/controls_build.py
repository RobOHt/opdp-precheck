"""Build data/gold/controls.draft.jsonl from the writer's data modules (scripts/controls_data_*.py).

Each data module defines CONTROLS (rows made with controls_common.lf / rp) and optionally SKIPS (rows made
with controls_common.skip). The build:

1. orders controls per in scope letter (label faithful first, then repaired pairs, in module order) and
   numbers them f"{letter_id}#k{n}";
2. snaps each support_quote to the exact label characters when it differs from a cited passage only in
   typography (curly versus straight quotes, dash variants, non breaking spaces), and reports each snap;
3. fills setid/version from the letter's pinned label, author "writer-agent", reviewer and review_note null;
4. writes the draft and runs scripts/controls_verify.py on it.

Usage:
    python scripts/controls_build.py                 build the draft and verify it
    python scripts/controls_build.py --check [MOD]   check rows only (no file written), optionally one module,
                                                     e.g. --check controls_data_g2
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

from controls_common import DRAFT, gold, in_scope_letters, label_for, norm_ws, passage_map

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
TYPO = {"‘": "'", "’": "'", "‚": "'", "‛": "'", "′": "'", "“": '"', "”": '"',
        "„": '"', "″": '"', "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-",
        "―": "-", "−": "-", " ": " ", " ": " ", " ": " "}


def _fold_with_map(text: str) -> tuple[str, list[int]]:
    out, src = [], []
    for i, ch in enumerate(text):
        ch = TYPO.get(ch, ch)
        if ch.isspace():
            if not out or out[-1] == " ":
                continue
            ch = " "
        out.append(ch)
        src.append(i)
    return "".join(out), src


def snap_quote(quote: str, texts: list[str]) -> str | None:
    """The exact label span for `quote` when it matches a passage up to typography, else None."""
    folded_q, _ = _fold_with_map(norm_ws(quote))
    for text in texts:
        folded, src = _fold_with_map(text)
        pos = folded.find(folded_q)
        if pos >= 0 and folded_q:
            return norm_ws(text[src[pos]: src[pos + len(folded_q) - 1] + 1])
    return None


def load_modules(only: str | None = None) -> list:
    mods = []
    for path in sorted(HERE.glob("controls_data_*.py")):
        if only and path.stem != only:
            continue
        spec = importlib.util.spec_from_file_location(path.stem, path)
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(mod)
        mods.append(mod)
    return mods


def collect(only: str | None = None) -> tuple[list[dict], list[dict]]:
    controls, skips = [], []
    for mod in load_modules(only):
        for row in getattr(mod, "CONTROLS", []):
            controls.append({**row, "_module": mod.__name__})
        skips.extend(getattr(mod, "SKIPS", []))
    return controls, skips


def build_rows(controls: list[dict], *, verbose: bool = True) -> list[dict]:
    letters, _ = gold()
    order = {x["letter_id"]: i for i, x in enumerate(in_scope_letters())}
    by_letter: dict[str, list[dict]] = {}
    for row in controls:
        by_letter.setdefault(row["letter_id"], []).append(row)
    out = []
    for lid in sorted(by_letter, key=lambda x: (order.get(x, 10**6), x)):
        rows = by_letter[lid]
        rows = [r for r in rows if r["kind"] == "label_faithful"] + [r for r in rows if r["kind"] != "label_faithful"]
        lab = letters[lid]["label"] if lid in letters else {"setid": "?", "version": 0}
        setid, version = lab["setid"], int(lab["version"])
        pm = passage_map(label_for(setid, version)) if lid in letters else {}
        for n, r in enumerate(rows, 1):
            quote = norm_ws(r["support_quote"])
            texts = [pm[p].text for p in r["support_passage_ids"] if p in pm]
            if texts and not any(quote in norm_ws(t) for t in texts):
                snapped = snap_quote(quote, texts)
                if snapped is not None:
                    if verbose:
                        print(f"snapped quote for {lid}#k{n}: {snapped[:80]!r}")
                    quote = snapped
            out.append({
                "control_id": f"{lid}#k{n}", "letter_id": lid, "setid": setid, "version": version,
                "kind": r["kind"], "text": norm_ws(r["text"]), "pair_of": r["pair_of"],
                "support_passage_ids": list(r["support_passage_ids"]), "support_quote": quote,
                "author": "writer-agent", "reviewer": None, "review_note": None,
            })
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", nargs="?", const="", default=None,
                    help="check rows without writing; optional module stem")
    args = ap.parse_args()

    from controls_verify import verify_rows

    if args.check is not None:
        controls, skips = collect(args.check or None)
        rows = build_rows(controls)
        lids = sorted({r["letter_id"] for r in rows} | {s["letter_id"] for s in skips})
        for s in skips:
            print(f"skip {s['letter_id']} {s['record_id']}: {s['reason']}")
        return verify_rows(rows, letters_subset=set(lids), label=f"check {args.check or 'all modules'}",
                           controls=controls)

    controls, skips = collect()
    rows = build_rows(controls)
    DRAFT.parent.mkdir(parents=True, exist_ok=True)
    tmp = DRAFT.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    tmp.replace(DRAFT)
    print(f"wrote {len(rows)} controls to {DRAFT}")
    for s in skips:
        print(f"skip {s['letter_id']} {s['record_id']}: {s['reason']}")
    from controls_verify import verify

    return verify(DRAFT)


if __name__ == "__main__":
    sys.exit(main())
