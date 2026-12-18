"""Export an evaluation run to web/public/data, the static site's data. One command, re-runnable.

  .venv\\Scripts\\python.exe -I -X utf8 web/scripts/export_data.py --run final-haiku [--compare final-sonnet]
  cd web && npm run build

Reads data/results/<run>/ (results.json and cases/*.json from precheck.eval.export), the gold set for
letters that were not run, the parsed labels in data/labels, and the page images the core rendered under
data/cases/<letter_id>/pages. Writes, under web/public/data:

  index.json                               every gold letter, graded or not
  cases/<letter_id>.json                   letter, records, label excerpt, exhibits (piece, report), matches
  vault/<letter_id>/<exhibit>.json         Vault annotation payload per exhibit (loaded on demand)
  labels/<setid>-v<version>.json           full parsed labels for the label viewer
  pages/<letter_id>/<exhibit>/<n>.jpg      page images (copied; rendered with PyMuPDF when missing)
  results.json                             the run's results.json plus web summaries and the comparison
  parity.json                              parity fixtures built from the current Python core (precheck.parity)

and web/.parity/real.json (not deployed): the core's retrieve and measure steps on every claim of the run,
which the TypeScript parity test reproduces claim by claim.

Files under those folders that this export did not write are deleted, so a new run replaces the old one
cleanly. It also regenerates src/lib/precheck/generated/python.ts from the Python core (--no-generate
skips that). Writes nothing outside web/.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True  # import the core without writing __pycache__ outside web/
WEB = Path(__file__).resolve().parents[1]
ROOT = WEB.parent
OUT = WEB / "public" / "data"
sys.path.insert(0, str(ROOT))

from precheck.eval.gold import load_gold  # noqa: E402
from precheck.eval.match import names_indication, omission_matches  # noqa: E402
from precheck.labels.dailymed import zip_url  # noqa: E402
from precheck.labels.spl import ancestors, parse_spl, section_by_id  # noqa: E402
from precheck.models import Label  # noqa: E402

DATA = ROOT / "data"
IMAGE_WIDTH_PX = 1100
DEV_TEST_YEAR = "2026"  # letters before this year are the development set, letters from it the test set


class Exporter:
    def __init__(self, run: str, compare: str | None) -> None:
        self.run = run
        self.compare = compare
        self.run_dir = DATA / "results" / run
        if not (self.run_dir / "results.json").exists():
            raise SystemExit(f"No results at {self.run_dir / 'results.json'}")
        self.results = json.loads((self.run_dir / "results.json").read_text(encoding="utf-8"))
        self.gold = load_gold()
        self.written: set[Path] = set()
        self.labels: dict[tuple[str, int], Label | None] = {}
        self.stats = Counter()

    # ------------------------------------------------------------ files

    def write_json(self, rel: str, obj: object, indent: int | None = None) -> None:
        path = OUT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(obj, ensure_ascii=False, indent=indent, separators=None if indent else (",", ":"))
        path.write_text(text + "\n", encoding="utf-8")
        self.written.add(path.resolve())

    def label(self, setid: str, version: int, published: str | None = None) -> Label | None:
        """The parsed label (data/labels, else parsed from data/raw/labels), written for the viewer."""
        key = (setid, int(version))
        if key in self.labels:
            return self.labels[key]
        parsed = DATA / "labels" / setid / f"v{version}.json"
        raw = DATA / "raw" / "labels" / setid / f"v{version}.xml"
        label: Label | None = None
        if parsed.exists():
            label = Label.model_validate_json(parsed.read_text(encoding="utf-8"))
        elif raw.exists():
            label = parse_spl(raw, source_url=zip_url(setid, int(version)), published_date=published)
            self.stats["labels parsed from XML"] += 1
        if label is not None:
            self.write_json(f"labels/{setid}-v{version}.json", label.model_dump())
            self.stats["labels"] += 1
        self.labels[key] = label
        return label

    def page_image(self, letter_id: str, stem: str, page: dict, exhibit_file: str) -> str | None:
        rel = f"pages/{letter_id}/{stem}/{page['index']}.jpg"
        dest = OUT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        src = ROOT / page["image"] if page.get("image") else None
        if src is not None and src.exists():
            if not dest.exists() or dest.stat().st_size != src.stat().st_size:
                shutil.copyfile(src, dest)
            self.stats["page images copied"] += 1
        else:
            pdf = ROOT / exhibit_file
            if not pdf.exists() or pdf.suffix.lower() != ".pdf":
                return None
            import pymupdf
            from precheck.pieces.loader import _render

            with pymupdf.open(pdf) as doc:
                _render(doc[page["index"]], dest)
            self.stats["page images rendered"] += 1
        self.written.add(dest.resolve())
        return rel

    # ------------------------------------------------------------ cases

    @staticmethod
    def exhibit_urls(letter: dict) -> list[str | None]:
        """FDA exhibit URL per downloaded exhibit file, when the two lists line up."""
        docs = [u for u in letter.get("exhibit_urls", []) if not u.lower().split("?")[0].endswith((".mp4", ".mov"))]
        files = letter.get("exhibit_files", [])
        return docs if len(docs) == len(files) else [None] * len(files)

    def label_meta(self, letter: dict, label: Label | None, doc_label: dict | None) -> dict | None:
        pinned = letter.get("label") or {}
        if label is None and not pinned and not doc_label:
            return None
        src = doc_label or {}
        linked = src.get("linked_passages", [])
        return {
            "setid": (label.setid if label else src.get("setid") or pinned.get("setid")),
            "version": (label.version if label else src.get("version") or pinned.get("version")),
            "effective_date": (label.effective_date if label else src.get("effective_date") or pinned.get("effective_date")),
            "published_date": (label.published_date if label and label.published_date else src.get("published_date") or pinned.get("published_date")),
            "title": (label.title if label else src.get("title", "")),
            "brand": (label.brand if label else src.get("brand", letter["brand"])),
            "generic": (label.generic if label else letter.get("generic")),
            "source_url": (label.source_url if label else src.get("source_url", "")),
            "available": label is not None,
            "matches_run": self.matches_run(label, linked),
        }

    def matches_run(self, label: Label | None, linked: list[dict]) -> bool:
        """True when every passage the run linked is in the exported label file with the same text. False
        means data/labels was re-parsed after the run; the case page then relies on the run's own passages."""
        if label is None or not linked:
            return True
        by_id = {p.id: p for p in label.passages}
        same = all(p["id"] in by_id and " ".join(by_id[p["id"]].text.split()) == " ".join(p["text"].split()) for p in linked)
        if not same:
            self.stats["cases whose linked passages differ from data/labels (re-parsed after the run)"] += 1
        return same

    @staticmethod
    def excerpt(label: Label | None, linked: list[dict]) -> dict | None:
        """The label passages the run linked, as the run saw them, with their sections and the sections
        above them (from the label file when it has the section, else from the run's section title)."""
        if not linked:
            return None
        sections_by_id = section_by_id(label) if label is not None else {}
        wanted: set[str] = set()
        made: dict[str, dict] = {}
        for p in linked:
            sid = p["section_id"]
            if sid in sections_by_id:
                wanted.add(sid)
                wanted.update(ancestors(label, sid))
            elif sid not in made:
                made[sid] = {"id": sid, "code": None, "code_name": None, "title": p.get("section_title", ""),
                             "number": p.get("section_number"), "parent_id": None, "level": 1}
        sections = [s.model_dump() for s in label.sections if s.id in wanted] if label is not None else []
        passages = [{"id": p["id"], "section_id": p["section_id"], "kind": p["kind"], "text": p["text"], "ordinal": n}
                    for n, p in enumerate(linked)]
        return {"sections": sections + list(made.values()), "passages": passages}

    def web_piece(self, letter_id: str, stem: str, ex: dict) -> dict:
        piece = ex["piece"]
        blocks = piece.get("blocks", [])
        text = "\n".join(b["text"] for b in blocks)  # the loader joins blocks in this order (Piece.text)
        page_spans: dict[int, list[int]] = {}
        pos = 0
        for i, b in enumerate(blocks):
            if i:
                pos += 1
            span = page_spans.setdefault(b["page"], [pos, pos])
            span[1] = pos + len(b["text"])
            pos += len(b["text"])
        pages = []
        for page in piece["pages"]:
            image = self.page_image(letter_id, stem, page, ex["file"])
            pages.append({**page, "image": image})
        for claim in ex["report"]["claims"]:
            if claim["start"] >= 0 and " ".join(text[claim["start"]:claim["end"]].split()) != claim["text"]:
                self.stats["claims whose offsets do not match the rebuilt text"] += 1
        return {"id": piece["id"], "filename": piece["filename"], "media_type": piece["media_type"], "pages": pages,
                "text": text, "page_spans": [[p, s, e] for p, (s, e) in sorted(page_spans.items())]}

    def graded_case(self, doc: dict) -> dict:
        letter = doc["letter"]
        letter_id = letter["letter_id"]
        dl = doc.get("label")
        label = self.label(dl["setid"], dl["version"], dl.get("published_date")) if dl else None
        urls = self.exhibit_urls(letter)
        exhibits = []
        for i, ex in enumerate(doc.get("exhibits", [])):
            stem = Path(ex["file"]).stem
            try:
                file_index = letter.get("exhibit_files", []).index(ex["file"])
            except ValueError:
                file_index = i
            vault_rel = None
            counts: dict[str, int] = {}
            if ex.get("vault_payload"):
                vault_rel = f"vault/{letter_id}/{stem}.json"
                self.write_json(vault_rel, ex["vault_payload"], indent=1)
                counts = count_types(ex["vault_payload"])
            exhibits.append({
                "file": ex["file"], "name": f"Exhibit {file_index + 1}",
                "url": urls[file_index] if file_index < len(urls) else None,
                "piece": self.web_piece(letter_id, stem, ex),
                "report": ex["report"],
                "vault_path": vault_rel, "vault_counts": counts,
            })
            self.stats["pieces"] += 1
        return {
            "letter": letter, "records": doc["records"], "graded": True, "not_graded_reason": None,
            "error": doc.get("error"), "run": doc.get("run"),
            "label": self.label_meta(letter, label, dl),
            "label_excerpt": self.excerpt(label, (dl or {}).get("linked_passages", [])),
            "exhibits": exhibits, "matches": self.locate_omissions(doc),
        }

    @staticmethod
    def locate_omissions(doc: dict) -> list[dict]:
        """Omission rows name the catching finding but not its exhibit, and finding ids repeat across
        exhibits. Apply grade_case's own rule (the first piece level finding, in exhibit order, that lists
        the risk or the indication) to recover the exhibit."""
        records = {r["record_id"]: r for r in doc["records"]}
        rows = []
        for row in doc.get("matches", []):
            if row.get("kind") == "omission" and row.get("finding_id") and row.get("exhibit") is None:
                risks = records.get(row["record_id"], {}).get("omitted_risks", [])
                for i, ex in enumerate(doc.get("exhibits", [])):
                    hit = next((f for f in ex["report"]["findings"] if f.get("claim_id") is None and (
                        (f["verdict"] == "risk_omitted" and omission_matches(risks, f.get("omitted", [])))
                        or (f["verdict"] == "indication_incomplete" and names_indication(risks)))), None)
                    if hit is not None:
                        if hit["id"] == row["finding_id"]:
                            row = {**row, "exhibit": i}
                        break
            rows.append(row)
        return rows

    def ungraded_case(self, letter: dict, records: list[dict]) -> dict:
        pinned = letter.get("label") or {}
        label = self.label(pinned["setid"], pinned["version"], pinned.get("published_date")) if pinned.get("setid") else None
        reason = letter.get("scope_note") or ("Not in scope." if not letter.get("in_scope") else "Not part of this run.")
        if letter.get("in_scope"):
            reason = f"In scope, but not part of the {self.run} run. {reason}".strip()
        return {"letter": letter, "records": records, "graded": False, "not_graded_reason": reason, "error": None,
                "run": None, "label": self.label_meta(letter, label, None), "label_excerpt": None, "exhibits": [],
                "matches": []}

    # ------------------------------------------------------------ index and results

    @staticmethod
    def record_status(row: dict | None, graded: bool) -> str:
        if not graded or row is None:
            return "not_assessed"
        if row["kind"] == "presentation" or (row["kind"] == "claim" and not row.get("unit")):
            return "not_assessed"
        return "caught" if row.get("caught") else "missed"

    def index_row(self, case: dict) -> dict:
        letter = case["letter"]
        rows = {m["record_id"]: m for m in case["matches"]}
        statuses = [self.record_status(rows.get(r["record_id"]), case["graded"]) for r in case["records"]]
        sums = Counter()
        for ex in case["exhibits"]:
            s = ex["report"]["summary"]
            sums.update({k: s.get(k, 0) for k in ("must_fix", "review", "pass")})
        thumb = None
        if case["exhibits"] and case["exhibits"][0]["piece"]["pages"]:
            thumb = case["exhibits"][0]["piece"]["pages"][0]["image"]
        return {
            "letter_id": letter["letter_id"], "date": letter["date"], "letter_type": letter["letter_type"],
            "company": letter["company"], "brand": letter["brand"], "generic": letter.get("generic"),
            "material_type": letter["material_type"], "material_description": letter["material_description"],
            "letter_url": letter["letter_url"], "in_scope": letter["in_scope"], "graded": case["graded"],
            "scope_note": letter.get("scope_note", ""), "categories": letter.get("categories", []),
            "material_group": material_group(letter["material_type"]),
            "thumbnail": thumb, "exhibits": len(case["exhibits"]),
            "counts": {"must_fix": sums["must_fix"], "review": sums["review"], "pass": sums["pass"],
                       "records": len(case["records"]), "caught": statuses.count("caught"),
                       "missed": statuses.count("missed"), "not_assessed": statuses.count("not_assessed")},
        }

    def run_summary(self, results: dict, run_dir: Path) -> dict:
        """Precision side numbers and the development / test split in one stable shape: the core's own
        summary fields when the run has them, otherwise the same quantities computed from its case files."""
        summary = results["summary"]
        letters = results["letters"]
        records = results["records"]
        # every control counts, as in the core's summary: a control that errored was not judged supported
        controls = results.get("controls", [])
        pieces = sum(row.get("exhibits", 0) for row in letters)
        per_letter = Counter()
        findings = review = 0
        matched_claims = {(r["letter_id"], r.get("exhibit"), r.get("claim_id")) for r in records if r.get("matched")}
        for f in sorted((run_dir / "cases").glob("*.json")):
            doc = json.loads(f.read_text(encoding="utf-8"))
            lid = doc["letter"]["letter_id"]
            for i, ex in enumerate(doc.get("exhibits", [])):
                findings += len(ex["report"].get("findings", []))
                review += ex["report"]["summary"].get("review", 0)
                for fd in ex["report"].get("findings", []):
                    if fd["severity"] != "must_fix":
                        continue
                    per_letter[(lid, "must_fix")] += 1
                    if fd.get("claim_id") and (lid, i, fd["claim_id"]) not in matched_claims:
                        per_letter[(lid, "unconfirmed_must_fix")] += 1
        letter_value = lambda row, key: row.get(key, per_letter[(row["letter_id"], key)])  # noqa: E731
        flags = sum(row.get("flags", 0) for row in letters)
        unconfirmed = sum(row.get("unconfirmed_flags", 0) for row in letters)
        must_fix_total = sum(letter_value(row, "must_fix") for row in letters)
        unconfirmed_mf = sum(letter_value(row, "unconfirmed_must_fix") for row in letters)

        def controls_block(group: list[dict]) -> dict:
            sp = sum(c.get("verdict") == "supported" and c.get("severity") == "pass" for c in group)
            nmf = sum(c.get("verdict") is not None and c.get("severity") != "must_fix" for c in group)
            return {"n": len(group), "supported_pass": sp, "supported_pass_rate": rate(sp, len(group)),
                    "no_must_fix": nmf, "no_must_fix_rate": rate(nmf, len(group))}

        kinds = sorted({c.get("kind") for c in controls if c.get("kind")})
        web_controls = {**controls_block(controls), "errors": sum(bool(c.get("error")) for c in controls),
                        "by_kind": {k: controls_block([c for c in controls if c.get("kind") == k]) for k in kinds}}

        def split_of(date: str) -> str:
            return "test" if str(date)[:4] >= DEV_TEST_YEAR else "dev"

        letter_split = {row["letter_id"]: row.get("split") or split_of(row["date"]) for row in letters}
        dev_test = []
        for key, label in (("dev", f"Development (before {DEV_TEST_YEAR})"), ("test", f"Test ({DEV_TEST_YEAR} letters)")):
            lrows = [row for row in letters if letter_split[row["letter_id"]] == key]
            ids = {row["letter_id"] for row in lrows}
            rows = [r for r in records if r["letter_id"] in ids]
            units = [r for r in rows if r["kind"] == "claim" and r.get("unit")]
            omissions = [r for r in rows if r["kind"] == "omission"]
            n_pieces = sum(row.get("exhibits", 0) for row in lrows)
            ctrl = [c for c in controls if (c.get("split") or letter_split.get(c.get("control_id", "").split("#")[0])) == key]
            cb = controls_block(ctrl)
            dev_test.append({
                "key": key, "label": label, "letters": len(lrows), "pieces": n_pieces,
                "claim_units": len(units), "caught": sum(bool(r.get("caught")) for r in units),
                "caught_rate": rate(sum(bool(r.get("caught")) for r in units), len(units)),
                "extraction_recall": rate(sum(bool(r.get("matched")) for r in units), len(units)),
                "omission_units": len(omissions), "omissions_caught": sum(bool(r.get("caught")) for r in omissions),
                "omission_rate": rate(sum(bool(r.get("caught")) for r in omissions), len(omissions)),
                "controls_n": cb["n"], "controls_supported_pass": cb["supported_pass"],
                "controls_supported_pass_rate": cb["supported_pass_rate"],
                "controls_no_must_fix": cb["no_must_fix"], "controls_no_must_fix_rate": cb["no_must_fix_rate"],
                "flags_per_piece": per(sum(row.get("flags", 0) for row in lrows), n_pieces),
                "unconfirmed_per_piece": per(sum(row.get("unconfirmed_flags", 0) for row in lrows), n_pieces),
                "must_fix_per_piece": per(sum(letter_value(row, "must_fix") for row in lrows), n_pieces),
                "unconfirmed_must_fix_per_piece": per(sum(letter_value(row, "unconfirmed_must_fix") for row in lrows), n_pieces),
            })
        return {
            "source": "core" if "dev_test" in summary else "computed by the exporter",
            "pieces": pieces, "findings": findings, "findings_per_piece": per(findings, pieces),
            "review_per_piece": per(review, pieces),
            "flags": flags, "flags_per_piece": per(flags, pieces),
            "unconfirmed_flags": unconfirmed, "unconfirmed_per_piece": per(unconfirmed, pieces),
            "confirmed_flags": flags - unconfirmed, "confirmed_share": rate(flags - unconfirmed, flags),
            "must_fix": {"total": must_fix_total, "per_piece": per(must_fix_total, pieces),
                         "unconfirmed_total": unconfirmed_mf, "unconfirmed_per_piece": per(unconfirmed_mf, pieces)},
            "controls": web_controls,
            "by_category": category_recall(records),
            "dev_test": dev_test,
            "material_groups": group_split(letters, records),
        }

    def comparison(self, main: dict, main_web: dict) -> dict | None:
        if not self.compare:
            return None
        other_dir = DATA / "results" / self.compare
        if not (other_dir / "results.json").exists():
            raise SystemExit(f"--compare: no results at {other_dir / 'results.json'}")
        other = json.loads((other_dir / "results.json").read_text(encoding="utf-8"))
        other_web = self.run_summary(other, other_dir)

        def row(results: dict, web: dict) -> dict:
            s = results["summary"]
            return {
                "run_name": results["run"]["run_name"], "model": results["run"].get("model"),
                "provider": results["run"].get("provider"), "letters": s["letters"], "pieces": s["pieces"],
                "claim_units": s["claims"]["units"], "claims_caught_rate": s["claims"]["caught_rate"],
                "extraction_recall": s["claims"]["extraction_recall"],
                "category_agreement": s["claims"]["category_agreement"],
                "omissions_caught_rate": s["omissions"]["caught_rate"],
                "linking_top1": s["linking"]["top1"], "linking_top3": s["linking"]["top3"],
                "controls_supported_pass_rate": web["controls"]["supported_pass_rate"],
                "controls_no_must_fix_rate": web["controls"]["no_must_fix_rate"],
                "confirmed_share": web["confirmed_share"],
                "must_fix_per_piece": web["must_fix"]["per_piece"],
                "unconfirmed_must_fix_per_piece": web["must_fix"]["unconfirmed_per_piece"],
                "unconfirmed_per_piece": web["unconfirmed_per_piece"],
                "cost_usd": s.get("cost_usd"), "llm_calls": s.get("llm_calls"), "mean_duration_s": s.get("mean_duration_s"),
                "claims_caught": s["claims"]["caught"], "omission_units": s["omissions"]["units"],
                "omissions_caught": s["omissions"]["caught"], "controls_n": web["controls"]["n"],
                "controls_supported_pass": web["controls"]["supported_pass"],
                "controls_no_must_fix": web["controls"]["no_must_fix"], "dev_test": web["dev_test"],
            }

        return {"runs": [row(main, main_web), row(other, other_web)]}

    # ------------------------------------------------------------ run

    def export(self) -> None:
        OUT.mkdir(parents=True, exist_ok=True)
        docs = {}
        for f in sorted((self.run_dir / "cases").glob("*.json")):
            doc = json.loads(f.read_text(encoding="utf-8"))
            docs[doc["letter"]["letter_id"]] = doc
        cases = []
        for letter_id in sorted(set(self.gold.letters) | set(docs)):
            if letter_id in docs:
                case = self.graded_case(docs[letter_id])
            else:
                letter = self.gold.letters[letter_id]
                case = self.ungraded_case(letter.model_dump(), [r.model_dump() for r in self.gold.records_for(letter_id)])
            self.write_json(f"cases/{letter_id}.json", case)
            cases.append(case)
        index = {"run_name": self.run, "model": self.results["run"].get("model"),
                 "generated_at": self.results["run"].get("finished_at"),
                 "cases": sorted((self.index_row(c) for c in cases), key=lambda r: r["date"], reverse=True)}
        self.write_json("index.json", index, indent=1)
        web = self.run_summary(self.results, self.run_dir)
        results = {**self.results, "web": web, "compare": self.comparison(self.results, web)}
        self.write_json("results.json", results)
        self.write_parity(docs)
        self.stats["cases"] = len(cases)
        self.stats["graded"] = sum(c["graded"] for c in cases)

    def write_parity(self, docs: dict[str, dict]) -> None:
        """parity.json for the TypeScript parity tests, built from the Python core as it is now (the same
        function as `python -m precheck parity`), so a core change cannot hide behind a stale copy. Also
        web/.parity/real.json: the core's retrieve and measure nodes on every claim of the run, against
        the exported labels, for the port to reproduce exactly (not deployed)."""
        try:
            from precheck.parity import build_parity

            self.write_json("parity.json", build_parity(), indent=1)
            self.stats["parity fixtures built from the current core"] = 1
        except Exception as err:  # noqa: BLE001 - fall back to the committed fixtures
            parity = DATA / "parity" / "parity.json"
            print(f"warning: could not build parity fixtures ({err}); copying {parity.relative_to(ROOT)}")
            if parity.exists():
                shutil.copyfile(parity, OUT / "parity.json")
                self.written.add((OUT / "parity.json").resolve())

        sys.path.insert(0, str(WEB / "scripts"))
        from gen_from_python import context_json, core_contexts

        from precheck.models import Claim
        from precheck.pieces.loader import piece_from_text

        piece = piece_from_text("parity", filename="parity.txt")  # retrieve and measure do not read the piece
        cases = []
        for letter_id, doc in sorted(docs.items()):
            dl = doc.get("label")
            label = self.label(dl["setid"], dl["version"], dl.get("published_date")) if dl else None
            if label is None:
                continue
            for i, ex in enumerate(doc.get("exhibits", [])):
                claims = [Claim.model_validate(c) for c in ex["report"]["claims"]]
                if not claims:
                    continue
                contexts = core_contexts(piece, label, claims)
                cases.append({"letter_id": letter_id, "exhibit": i, "setid": label.setid, "version": label.version,
                              "claims": [{"id": c.id, "text": c.text} for c in claims],
                              "contexts": [context_json(cc) for cc in contexts]})
        out = WEB / ".parity" / "real.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps({"run": self.run, "cases": cases}, ensure_ascii=False), encoding="utf-8")
        self.stats["claims in the real data parity file"] = sum(len(c["claims"]) for c in cases)

    def clean(self) -> None:
        """Delete files under the export folders that this run did not write (and old fixtures)."""
        removed = 0
        for path in sorted(OUT.rglob("*"), reverse=True):
            if path.is_file() and path.resolve() not in self.written:
                path.unlink()
                removed += 1
            elif path.is_dir() and not any(path.iterdir()):
                path.rmdir()
        self.stats["stale files removed"] = removed


def rate(k: int, n: int) -> float | None:
    return round(k / n, 3) if n else None


def per(k: int, n: int) -> float | None:
    return round(k / n, 3) if n else None  # same rounding as the core's per piece rates


def count_types(payload: object) -> dict[str, int]:
    counts: Counter[str] = Counter()

    def walk(v: object) -> None:
        if isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, dict):
            if isinstance(v.get("type__sys"), str) and "document_version_id__sys" in v:
                counts[v["type__sys"]] += 1
            for x in v.values():
                walk(x)

    walk(payload)
    return dict(counts)


# Canonical material groups for the Results split, first match wins. The raw material type stays on case pages.
MATERIAL_GROUPS: list[tuple[str, str]] = [
    ("Online video", r"^online video|\bmoa videos?\b"),
    ("TV ad", r"\b(?:tv|television)\b"),
    ("Social or search ad", r"instagram|facebook|social media|influencer|\breels?\b|tiktok|youtube|sponsored links|search ads?"),
    ("HCP webpage", r"\bhcp\b.*\bweb ?pages?\b|professional web ?pages?"),
    ("Consumer webpage", r"web ?pages?|homepage|website"),
    ("Sales aid or deck", r"sales aid|visual aid|detail aid|\bdeck\b|slides?|virtual meeting"),
    ("Email or newsletter", r"e-?mails?|newsletter"),
    ("Exhibit panel or print", r"exhibit|booth|brochure|pamphlet|print|poster|leave[- ]behind|journal ad"),
]


def material_group(material_type: str) -> str:
    import re

    t = material_type.lower()
    return next((name for name, pattern in MATERIAL_GROUPS if re.search(pattern, t)), "Other")


def group_split(letters: list[dict], records: list[dict]) -> list[dict]:
    """FDA cited claims caught by canonical material group, from the per letter rows."""
    groups: dict[str, list[str]] = {}
    for row in letters:
        groups.setdefault(material_group(row["material_type"]), []).append(row["letter_id"])
    out = []
    for name, ids in groups.items():
        units = [r for r in records if r["letter_id"] in ids and r["kind"] == "claim" and r.get("unit")]
        caught = sum(bool(r.get("caught")) for r in units)
        out.append({"group": name, "letters": len(ids), "units": len(units), "caught": caught,
                    "rate": rate(caught, len(units)),
                    "types": sorted({row["material_type"] for row in letters if row["letter_id"] in ids})})
    return sorted(out, key=lambda g: (-g["units"], g["group"]))


def category_recall(records: list[dict]) -> list[dict]:
    units = [r for r in records if r["kind"] == "claim" and r.get("unit")]
    out = []
    for code in sorted({c for r in units for c in r.get("gold_categories", [])}):
        group = [r for r in units if code in r.get("gold_categories", [])]
        caught = sum(bool(r.get("caught")) for r in group)
        out.append({"category": code, "units": len(group), "caught": caught, "rate": rate(caught, len(group))})
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", required=True, help="evaluation run name under data/results")
    parser.add_argument("--compare", help="a second run name to compare against")
    parser.add_argument("--no-generate", action="store_true", help="do not regenerate the TypeScript constants")
    args = parser.parse_args()
    if not args.no_generate:
        subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(WEB / "scripts" / "gen_from_python.py")], check=True)
    exporter = Exporter(args.run, args.compare)
    exporter.export()
    exporter.clean()
    for key, value in exporter.stats.items():
        print(f"{key}: {value}")
    print(f"wrote {OUT.relative_to(ROOT)} from run {args.run}" + (f", compared with {args.compare}" if args.compare else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
