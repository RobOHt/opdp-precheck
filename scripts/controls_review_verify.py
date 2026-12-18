"""Independent check of the written review outputs (reads only files on disk).

Usage: python scripts/controls_review_verify.py

* data/gold/controls.jsonl: every line validates as precheck.models.Control, reviewer is reviewer-agent with
  a note; every support passage id exists in the pinned label loaded with precheck.labels.load_label
  (offline), and in a fresh parse of the raw SPL XML; the support quote is a verbatim substring (after
  whitespace normalization) of at least one cited passage in both.
* data/gold/controls.review.jsonl: exactly one decision per draft control; approved and fixed ids are exactly
  the ids in controls.jsonl; an approved control is unchanged from the draft except reviewer and note; a fixed
  control has new text; a rejected control is absent.
* repaired pairs point at checkable claim records; no em or en dashes in notes or texts that changed.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.stdout.reconfigure(encoding="utf-8")

from precheck.labels import load_label, parse_spl  # noqa: E402
from precheck.labels.dailymed import zip_url  # noqa: E402
from precheck.models import Control  # noqa: E402

GOLD = REPO / "data" / "gold"
WS = re.compile(r"\s+")
DASH = re.compile("[–—]")


def norm(text: str) -> str:
    return WS.sub(" ", text).strip()


def jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def main() -> None:
    draft = {r["control_id"]: r for r in jsonl(GOLD / "controls.draft.jsonl")}
    final = jsonl(GOLD / "controls.jsonl")
    review = jsonl(GOLD / "controls.review.jsonl")
    records = {}
    for path in sorted((GOLD / "parts").glob("*.records.jsonl")):
        for r in jsonl(path):
            records[r["record_id"]] = r
    errors: list[str] = []

    labels, fresh = {}, {}
    for row in final:
        key = (row["setid"], row["version"])
        if key not in labels:
            labels[key] = {p.id: p.text for p in load_label(*key, offline=True).passages}
            xml = (REPO / "data" / "raw" / "labels" / key[0] / f"v{key[1]}.xml").read_bytes()
            fresh[key] = {p.id: p.text for p in parse_spl(xml, source_url=zip_url(*key)).passages}

    final_ids = set()
    for row in final:
        cid = row["control_id"]
        final_ids.add(cid)
        Control.model_validate(row)
        if row["reviewer"] != "reviewer-agent" or not (row["review_note"] or "").strip():
            errors.append(f"{cid}: reviewer or note missing")
        key = (row["setid"], row["version"])
        quote = norm(row["support_quote"])
        for name, passages in (("cache", labels[key]), ("fresh XML", fresh[key])):
            missing = [p for p in row["support_passage_ids"] if p not in passages]
            if missing:
                errors.append(f"{cid}: passage ids missing in {name}: {missing}")
            hits = [p for p in row["support_passage_ids"] if p in passages and quote in norm(passages[p])]
            if not hits:
                errors.append(f"{cid}: quote not verbatim in any cited passage ({name})")
        if row["kind"] == "repaired_pair":
            rec = records.get(row["pair_of"])
            if not rec or rec["record_kind"] != "claim" or not rec["checkable_from_label"]:
                errors.append(f"{cid}: pair_of is not a checkable claim record")

    by_review = {}
    for r in review:
        if r["control_id"] in by_review:
            errors.append(f"{r['control_id']}: decided twice")
        by_review[r["control_id"]] = r
        if r["decision"] not in ("approve", "fix", "reject") or not r["note"].strip():
            errors.append(f"{r['control_id']}: bad decision or empty note")
        if DASH.search(r["note"]):
            errors.append(f"{r['control_id']}: dash in note")
    if set(by_review) != set(draft):
        errors.append("review file ids differ from the draft ids")
    kept = {c for c, r in by_review.items() if r["decision"] in ("approve", "fix")}
    if kept != final_ids:
        errors.append(f"approved and fixed ids differ from controls.jsonl ids: {sorted(kept ^ final_ids)[:5]}")
    fin = {r["control_id"]: r for r in final}
    for cid, r in by_review.items():
        d = draft[cid]
        if r["decision"] == "approve":
            same = {k: v for k, v in fin[cid].items() if k not in ("reviewer", "review_note")}
            orig = {k: v for k, v in d.items() if k not in ("reviewer", "review_note")}
            if same != orig:
                errors.append(f"{cid}: approved but changed")
        elif r["decision"] == "fix":
            if norm(fin[cid]["text"]) == norm(d["text"]):
                errors.append(f"{cid}: fix without a text change")
            if DASH.search(fin[cid]["text"]):
                errors.append(f"{cid}: dash in fixed text")

    counts = collections.Counter((draft[c]["kind"], r["decision"]) for c, r in by_review.items())
    print(f"draft {len(draft)}, review decisions {len(review)}, controls.jsonl {len(final)}, "
          f"labels {len(labels)} (cache and fresh XML parse)")
    for kind in ("label_faithful", "repaired_pair"):
        print(f"  {kind:15s} " + "  ".join(f"{d} {counts[(kind, d)]}" for d in ("approve", "fix", "reject")))
    if errors:
        print(f"ERRORS {len(errors)}")
        for e in errors:
            print(f"  {e}")
        sys.exit(1)
    print("OK: every approved or fixed control has its support quote verbatim in an existing cited passage "
          "(parsed cache and fresh XML parse); review file covers every draft control exactly once")


if __name__ == "__main__":
    main()
