# OPDP Precheck: web

The public site: a static Next.js export (app router, `output: "export"`) served from GitHub Pages at
`https://<user>.github.io/opdp-precheck/`. No server code. Pages read JSON from `public/data/` at build time; the
label viewer, the Vault payload and Try it fetch in the browser. Everything under `public/data/` is written by one
command from an evaluation run of the Python core.

| Page | Path | What it shows |
| --- | --- | --- |
| Overview | `/` | What the check does, recall and precision headline numbers, one FDA cited claim end to end (NIKTIMVO) |
| Cases | `/cases/` | Every gold letter (graded, not graded, all), with caught, missed and not assessed counts |
| Case | `/cases/<letter_id>/` | Per exhibit: page images with every claim boxed, findings, Vault payload. Per letter: the FDA records and how each was graded, the pinned label. Letters that were not graded say why and show the records |
| Results | `/results/` | Recall next to precision (controls, must fix and unconfirmed flags per piece), by category, linking against BM25, controls by kind, development and test letters, splits, model comparison, per letter table |
| Try it | `/try/` | Paste copy, fetch the current label from openFDA, run extraction, retrieval, anchors and the checks in the browser, optionally the judge with your own key |
| Method | `/method/` | Pipeline, grading and its limits, which letters are graded, parity, data sources, independence statement |

## Export a run, build, test

From the repository root, with the repo venv (Python 3.13) and Node 20.9 or later:

```sh
.venv\Scripts\python.exe -I -X utf8 web/scripts/export_data.py --run final-sonnet --compare final-haiku
cd web
npm ci                # once
npm test              # vitest: data, parity (fixtures and every claim of the run), ports, openFDA, verify
npm run build         # next build -> web/out (fails on a data file with the wrong shape)
npm run serve         # serves web/out at http://localhost:4173/opdp-precheck/, like GitHub Pages
```

`--run` is the run the site shows (pages, case files, headline numbers); `--compare` adds a second run to the two judge
table on the overview and Results pages and to the development and test table. Without it those tables are left out. The
export takes about two minutes and is safe to rerun: files under `public/data/` that it did not write are deleted, so a new
run replaces the old one.

`export_data.py` reads `data/results/<run>/results.json` and `cases/*.json` (from `precheck.eval.export`), the gold set for
letters that were not run (`precheck.eval.gold.load_gold`), the parsed labels in `data/labels/` (or the raw SPL XML in
`data/raw/labels/`, parsed with `precheck.labels.spl.parse_spl`), and the page images the core rendered under
`data/cases/<letter_id>/pages/` (rendered with `precheck.pieces.loader._render` when missing). It writes nothing outside
`web/`. It also:

* regenerates `src/lib/precheck/generated/python.ts` from the Python core (`scripts/gen_from_python.py`; `--no-generate`
  skips this),
* builds `public/data/parity.json` with `precheck.parity.build_parity` from the core as it is now, and
* writes `web/.parity/real.json` (git ignored, not deployed): the core's own `retrieve` and `measure` graph nodes run on
  every claim of the run against the exported labels, which the parity test reproduces claim by claim.

Other scripts: `npm run dev` (http://localhost:3000/opdp-precheck/), `npm run typecheck`. The `postbuild` step
(`scripts/fix-export-segments.mjs`) works around a Windows only bug in the Next.js 16 static export, which writes segment
prefetch files as `__next.cases/__PAGE__.txt` folders instead of the `__next.cases.__PAGE__.txt` names the client requests;
on Linux and macOS it does nothing.

## Data contract

All data access is in `src/lib/data/`: `types.ts` (mirrors of `precheck/models.py` and the web shapes below), `paths.ts`
(layout, base path, `dataUrl()`, `pageImageUrl()`), `server.ts` (build time loaders; `PRECHECK_WEB_DATA_DIR` points them
at another folder), `browser.ts` (`fetchLabel`, `fetchVault`), `validate.ts` (shape checks with the file and key in the
message).

```
public/data/
  index.json                               every gold letter, graded or not
  cases/<letter_id>.json                   one letter: records, label excerpt, exhibits, matches
  vault/<letter_id>/<exhibit>.json         Vault annotation payload of one exhibit, loaded on demand
  labels/<setid>-v<version>.json           full parsed Label for the label viewer, loaded on demand
  pages/<letter_id>/<exhibit>/<n>.jpg      page images
  results.json                             the run's results.json plus web summaries and the comparison
  parity.json                              parity fixtures for the tests (about 16 KB)
```

With final-sonnet the folder is about 70 MB, most of it page images (47 MB) and labels (15 MB).

### `cases/<letter_id>.json`

```jsonc
{
  "letter": GoldLetter, "records": [GoldRecord],
  "graded": true,                         // false: out of scope, or not part of the run
  "not_graded_reason": null,              // the gold set's scope note when not graded
  "error": null,                          // the run's error for this letter, if any
  "run": { "run_name", "mode", "provider", "model", "pipeline_version", "started_at", "finished_at" },
  "label": { "setid", "version", "effective_date", "published_date", "title", "brand", "generic", "source_url",
             "available",                 // labels/<setid>-v<version>.json was exported
             "matches_run" },             // false when data/labels was re-parsed after the run (see below)
  "label_excerpt": { "sections": [Section], "passages": [Passage] },  // the passages the run linked, as it saw them
  "exhibits": [{                          // one per exhibit, never merged
    "file": "data/cases/<id>/exhibit-1.pdf", "name": "Exhibit 1", "url": "https://www.fda.gov/media/.../download",
    "piece": { "id", "filename", "media_type", "pages": [PageInfo], "text", "page_spans": [[page, start, end]] },
    "report": Report,                     // claims, findings, summary, run (precheck.models.Report)
    "vault_path": "vault/<id>/exhibit-1.json", "vault_counts": { "anchor__sys": 40, ... }
  }],
  "matches": [MatchRow]                   // precheck.eval.metrics.grade_case rows; omission rows get "exhibit" too
}
```

`piece.text` is rebuilt from the core's blocks exactly as `Piece.text` joins them, and the export checks every claim's
offsets against it. The core's omission rows name the catching finding but not its exhibit; the exporter applies
`grade_case`'s own rule to recover it. Record status on the pages: not graded, or presentation, or a claim not checkable
from the label: not assessed; otherwise caught or missed as the core graded it.

### `index.json` and `results.json`

`index.json` is `{ run_name, model, generated_at, cases: [row] }` with one row per gold letter: letter fields, `graded`,
`exhibits`, `thumbnail`, and `counts` (must fix, review and pass summed over exhibits; records caught, missed and not
assessed).

`results.json` is the run's `results.json` unchanged (`run`, `summary`, `letters`, `records`, `controls`) plus:

* `web`: the precision side in one stable shape, computed from the run's rows and cases with the core's definitions
  (flags and unconfirmed flags per piece, must fix per piece and on claims no letter cites, the share of flags on cited
  claims, controls judged supported and with no must fix, by kind), recall by category, the development and test rows
  (letters before 2026, letters from 2026), and recall by canonical material group (`material_groups`: TV ad, Online video,
  HCP webpage, Consumer webpage, Sales aid or deck, Email or newsletter, Social or search ad, Exhibit panel or print, from
  `MATERIAL_GROUPS` in the exporter; case pages keep the raw type). A data test checks the numbers against the core's own
  summary fields.
* `compare`: one row per run when `--compare` is given, the shown run first, with counts and its development and test
  rows.

## Try it

* The label comes from `https://api.fda.gov/drug/label.json?search=openfda.brand_name:"<brand>"&limit=1` (CORS open): the
  current label, not a pinned one. `openfda.ts` splits it into sections with their SPL LOINC codes, numbered subsections,
  passages of a few sentences and one passage per table row.
* `check.ts` runs the core's steps as TypeScript ports: rules mode extraction (`rules.ts`), retrieval with long claims also
  searched part by part (`labelIndex.ts`, `bm25.ts`, `tokenize.ts`), figure and trial anchored passages (`anchors.ts`),
  the measurement checks (`measures.ts`, `numbers.ts`), and the lead paragraphs of the linked sections. BM25 only: the
  browser has no embedding model.
* The judge runs only when the user pastes an Anthropic API key. The key lives in React state: never in storage, cookies,
  logs or the URL. Requests go from the browser to `api.anthropic.com` through `@anthropic-ai/sdk` with
  `dangerouslyAllowBrowser`, which sends `anthropic-dangerous-direct-browser-access: true`; the SDK loads only when the
  judge runs. Model `claude-haiku-5-5` and the core's graph order (`judge.ts`, `judgePrompt.ts`): batches of 8 claims
  (at most 3), verify, one re-judge of a batch where more than a third of the claims lost a quote, then a second look
  (`LOOK_AGAIN_NOTE`) for claims judged unsupported or needing another reference, with the passages a clause by clause
  search adds; then the severity rubric within the evidence rules. At most 8 calls per check (the core allows 12 per
  piece). `judge.test.ts` runs this flow against a stand in client.

## Parity with the Python core

Constants and text are generated, never copied: stopwords, token pattern, lexicons, number patterns, check order,
category hints, prompt text, schema, batch sizes and the other knobs come from the Python modules into
`src/lib/precheck/generated/python.ts`, with a hash of each source file. Logic is ported by hand, and the tests hold it to
the core:

* `parity.json`: tokens, BM25 scores to 6 decimals, search hits, rank fusion, lexicons and measurement details.
* A golden judge batch, built by the core's `retrieve` and `measure` nodes and `build_batch`: the claim contexts and the
  prompt must match byte for byte.
* `.parity/real.json`: every claim of the exported run (1,001 for final-sonnet) against its real label: the same hits and
  scores, anchors, measurements with the same wording, related passages, section lead paragraphs, and the second look's
  clause search. This is the core's first pass with BM25 only (`PRECHECK_EMBEDDINGS` unset), which is what the browser runs.
  The model steps (judge, re-judge, second look) cannot be compared without a model: `judge.test.ts` checks their order and
  rules against a stand in client, and the golden batch checks the prompt.

`regex.ts` compiles every Python pattern with Python's Unicode semantics (`\b`, `\w`, `\d`), since JavaScript's are ASCII
only and a claim like "over 2 years²" otherwise matches differently.

When the core changes, rerun the export: it regenerates the constants and the parity files, and `npm test` shows any port
that needs updating.

## Data notes

* If `data/labels/` is re-parsed after a run, the run's linked passages can differ from the label files (eval-haiku-1 had
  this for 40 of 48 letters; final-sonnet has none). The export counts such cases, case pages use the run's own linked
  passages, and the full label viewer places quotes by text and says so.
* `material_type` is free text with near duplicates (`HCP webpage`, `HCP webpages`), hence the canonical groups.

## Deploying to GitHub Pages

The site is built for the path `/opdp-precheck/` (`basePath` in `next.config.ts`; change it there for another repository
name, or set it to `""` for a custom domain at the root).

```sh
cd web
npm ci
npm run build                       # writes web/out, including .nojekyll
# publish the contents of web/out at the root of the gh-pages branch, for example:
git worktree add ../gh-pages-tree gh-pages
cp -r out/. ../gh-pages-tree/
cd ../gh-pages-tree && git add -A && git commit -m "Deploy site" && git push origin gh-pages
```

Then in the repository settings, Pages, deploy from the `gh-pages` branch, root folder. Keep `.nojekyll`: without it GitHub
Pages runs Jekyll, which drops the `_next/` folder and breaks every page. Unknown paths get `404.html`. With final-sonnet,
`web/out` is about 95 MB (69 MB data, 24 MB prerendered case pages), within the GitHub Pages limit of 1 GB.

## House style

Plain, short copy. No emojis, and no em or en dashes in UI text (quotes from labels and letters keep their own punctuation,
because they are verbatim). One accent color, status shown with icon and label as well as color, visible focus rings,
keyboard reachable claim boxes in reading order, a table view for every chart, system fonts (nothing to download).
