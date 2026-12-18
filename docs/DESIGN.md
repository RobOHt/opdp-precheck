# OPDP Precheck: design contract

This file is the contract every part of the repository builds against. If you need to change a shape here, change this file in the same commit and say so in your hand-back.

## 1. What this is

A pre-MLR claim check for pharma promotional pieces, graded against the FDA's own enforcement letters.

* Input: a promotional piece (PDF or image, often with no text layer) and the drug's FDA label (DailyMed SPL) **pinned to the version in force on a date**.
* Output: every claim in the piece located on the page, linked to the label passage that supports or contradicts it (section, passage, verbatim quote), a verdict in the FDA Office of Prescription Drug Promotion's own terms, piece level checks (risk information present, indication complete), and an export of those links as Veeva Vault PromoMats annotations (`anchor__sys` on the label, `document_link__sys` on the piece).
* Grading: the FDA published 111 OPDP untitled and warning letters from 2023 to 2026. They quote the violating claims verbatim, explain why, and often name the label section. That is adjudicated ground truth, and the slow ground truth problem in MLR (reviewer outcomes arrive late and in inconsistent formats) is exactly what this repo uses them for.

Independent demo by Robin Zhong. Not affiliated with Solstice Health, Veeva or the FDA. Not regulatory advice.

## 2. Layout and ownership

```
precheck/            core library (Python 3.12+, importable without the service)       owner: core
  models.py          the pydantic models in section 3 (single source of truth)
  labels/            DailyMed client (pinned version), SPL XML -> Label
  pieces/            PDF/image -> Piece (text layer first, RapidOCR fallback, page images)
  retrieve/          BM25 (pure Python) + optional embeddings, hybrid by reciprocal rank fusion
  checks/            deterministic measurement checks + lexicons
  llm/               providers (anthropic, claude_cli, openrouter, null) + on-disk replay cache
  agent/             LangGraph pipeline: extract -> retrieve -> measure -> judge -> verify -> risk -> assemble
  vault/             Vault annotation payload builder + mock Vault API router (FastAPI APIRouter)
  eval/              gold loader, matcher, metrics, CLI runner
  cli.py             `python -m precheck ...`
service/             FastAPI + Celery + Redis + Postgres(pgvector) + MinIO(S3)            owner: service
web/                 Next.js static export for GitHub Pages                               owner: web
data/                gold set, pinned labels, cases (derived data)                       owner: data
  gold/letters.jsonl, gold/records.jsonl, gold/controls.jsonl, gold/parts/*.jsonl
  labels/<setid>/v<version>.json          parsed Label (committed)
  cases/<letter_id>/case.json             case manifest (committed)
  cases/<letter_id>/exhibit-<n>.pdf       raw exhibit (NOT committed, see .gitignore)
  raw/                                    raw downloads, cache (NOT committed)
  llm_cache/                              replay cache for model calls (committed, small JSON)
scripts/             one-off data scripts
tests/               pytest for precheck/ (service has its own tests under service/tests)
docs/                this file, uat/ screenshots
```

Rules for every contributor:
* Never edit another owner's directory. If you need something from it, write it down in your hand-back.
* Python runs from the repo virtual environment (`.venv` at the repository root). Do not pip install into any other interpreter. If you need a new package, install it into this venv and add it to `pyproject.toml` (core deps or the right extra).
* No secrets in the repo. No network calls in unit tests (use recorded fixtures).
* Copy in the UI and docs is plain, direct English. Do not use em dashes or en dashes anywhere in prose or UI text (this is the author's house style). Hyphens inside real names (Server-Sent Events) are fine.

## 3. Data contracts (`precheck/models.py`)

All models are pydantic v2 `BaseModel`s with `model_config = ConfigDict(extra="forbid")`. JSON on disk is UTF-8, one object per line for `.jsonl`.

### 3.1 Label

```python
class Section(BaseModel):
    id: str                 # SPL <section ID="..."> attribute; synthesize "sec-<n>" if missing
    code: str | None        # LOINC code, e.g. "34092-7" Clinical Studies, "43685-7" Warnings and Precautions
    code_name: str | None   # LOINC displayName
    title: str              # e.g. "5.3 Liver Injury" (as printed)
    number: str | None      # "5.3" when the title starts with a number
    parent_id: str | None
    level: int              # 1 for top level sections

class Passage(BaseModel):
    id: str                 # f"{section_id}#p{ordinal}"
    section_id: str
    kind: Literal["paragraph", "list_item", "table_row", "table", "highlights"]
    text: str               # whitespace normalized, no markup
    ordinal: int            # order within the section

class Label(BaseModel):
    setid: str
    version: int
    effective_date: str     # YYYYMMDD from <effectiveTime>
    published_date: str | None  # DailyMed history published date, YYYY-MM-DD
    title: str
    brand: str
    generic: str | None
    source_url: str         # the exact URL the XML came from
    sections: list[Section]
    passages: list[Passage]
```

Anchor id for a passage, used everywhere outside the Label: `f"{setid}:v{version}:{passage_id}"`.

### 3.2 Piece

```python
class PageInfo(BaseModel):
    index: int              # 0 based
    width: float            # PDF points
    height: float
    source: Literal["text_layer", "ocr", "mixed"]
    image: str | None       # relative path to a rendered JPEG, if rendered

class TextBlock(BaseModel):
    id: str                 # "b<page>-<n>"
    page: int
    bbox: tuple[float, float, float, float]   # x0, y0, x1, y1 in PDF points, origin top left
    text: str
    source: Literal["text_layer", "ocr"]
    confidence: float | None

class Piece(BaseModel):
    id: str                 # first 16 hex chars of sha256(file bytes)
    filename: str
    media_type: str
    pages: list[PageInfo]
    blocks: list[TextBlock]
    text: str               # blocks in reading order joined with "\n"
    block_spans: list[tuple[str, int, int]]   # (block_id, start, end) char offsets into text
```

### 3.3 Claims, links, findings, report

```python
Category = Literal["EFF", "RISK", "SEC", "QNT", "MS", "IND", "QOL", "SUP", "ADM", "PRE", "OTHER"]
# EFF overstated efficacy, RISK omitted or minimized risk, SEC secondary/subgroup/post hoc/single arm/open label data,
# QNT misleading quantitative presentation, MS TV major statement not clear/conspicuous/neutral,
# IND broadened or incomplete indication, QOL unsupported quality of life or PRO claim,
# SUP unsubstantiated superiority/comparison/"only"/"first", ADM misleading administration/convenience/mechanism,
# PRE promotion of an investigational drug.

class Claim(BaseModel):
    id: str                 # "c1", "c2", ...
    text: str               # verbatim span of piece.text (whitespace normalized)
    start: int              # char offset into piece.text, -1 if it could not be located
    end: int
    page: int | None
    bbox: tuple[float, float, float, float] | None   # union of the blocks the span touches
    kind: Literal["efficacy", "safety", "dosing", "administration", "mechanism", "indication",
                  "comparative", "quality_of_life", "other"]

class Link(BaseModel):
    anchor: str             # f"{setid}:v{version}:{passage_id}"
    passage_id: str
    section_id: str
    section_title: str
    rank: int               # 1 = best
    score: float            # retrieval score after fusion (higher is better)
    quote: str | None       # verbatim substring of the passage text chosen as evidence, None for retrieval only links

class Measurement(BaseModel):
    check: str              # e.g. "numbers_match", "exclusivity_language", "absolute_safety", "timing_claim",
                            # "comparative_without_h2h", "responder_subset", "population_scope", "pro_claim"
    status: Literal["pass", "flag", "info"]
    detail: str

class Finding(BaseModel):
    id: str                 # "f1", ...
    claim_id: str | None    # None for piece level findings
    verdict: Literal["supported", "overstated", "unsupported", "needs_other_reference",
                     "risk_omitted", "indication_incomplete", "not_assessed"]
    categories: list[Category]
    severity: Literal["must_fix", "review", "pass"]
    message: str            # one or two plain sentences in OPDP's terms
    measurements: list[Measurement]
    evidence: list[Link]    # passages cited by the judgment; quotes verified verbatim
    omitted: list[str] = [] # for risk_omitted: the label risks missing from the piece, by section title
    suggestion: str | None = None   # optional compliant rewording

class RunInfo(BaseModel):
    run_id: str
    pipeline_version: str
    mode: Literal["rules", "llm"]
    provider: str | None    # "claude_cli", "anthropic", "replay", None
    model: str | None
    started_at: str         # ISO 8601
    duration_ms: int
    llm_calls: int
    cost_usd: float | None
    steps: list[str]        # node names in execution order, including retries

class Report(BaseModel):
    run: RunInfo
    piece_id: str
    label: dict             # {"setid","version","effective_date","title","brand"}
    claims: list[Claim]
    findings: list[Finding]
    summary: dict           # {"must_fix": int, "review": int, "pass": int, "by_category": {code: int}}
```

### 3.4 Gold set (`data/gold/*.jsonl`)

```python
class GoldLetter(BaseModel):
    letter_id: str          # "<YYYY-MM-DD>_<BRAND>_<fda media id or slug>", e.g. "2026-04-22_NIKTIMVO_192125"
    date: str               # YYYY-MM-DD issued
    letter_type: Literal["untitled", "warning"]
    company: str
    brand: str
    generic: str | None
    letter_url: str
    material_type: str      # curated type, e.g. "TV ad", "HCP website/webpage", "patient brochure"
    material_description: str
    exhibit_urls: list[str]
    exhibit_files: list[str]        # repo relative paths under data/cases/<letter_id>/
    exhibit_text_layer: bool | None # True if the exhibit PDF has a usable text layer
    label: dict | None      # {"setid","version","published_date","effective_date","path"} pinned to the letter date
    in_scope: bool          # True if at least one record is checkable from the piece text plus the label
    scope_note: str         # why not, when False (for example "TV ad, only presentation findings")
    categories: list[Category]

class GoldRecord(BaseModel):
    record_id: str          # f"{letter_id}#r{n}"
    letter_id: str
    record_kind: Literal["claim", "omission", "presentation"]
    claim_text: str | None  # verbatim as the letter quotes it (claims only)
    location: str | None    # as the letter gives it ("page 2", "SUPER at 0:13", "homepage hero")
    categories: list[Category]
    fda_reasoning: str      # short faithful paraphrase of why FDA objects
    fda_quote: str          # one verbatim sentence from the letter that states the objection
    label_sections_cited: list[str]   # section titles as the letter names them, e.g. "WARNINGS AND PRECAUTIONS, Liver Injury"
    label_section_ids: list[str]      # resolved SPL section ids in the pinned label, [] if none
    omitted_risks: list[str]          # omissions only: the risks FDA says are missing, as label section titles
    checkable_from_label: bool        # can a reader with only the piece and the pinned PI judge this record?
    needs_other_reference: bool       # FDA relies on a study or fact that is not in the PI
    verified: dict          # {"claim_in_letter": bool|None, "quote_in_letter": bool, "claim_in_exhibit": bool|None}

class Control(BaseModel):
    control_id: str
    letter_id: str | None
    setid: str
    version: int
    kind: Literal["label_faithful", "repaired_pair"]
    text: str               # promotional style claim that is consistent with the pinned label
    pair_of: str | None     # record_id of the FDA cited claim it repairs (repaired_pair only)
    support_passage_ids: list[str]
    support_quote: str      # verbatim from the label
    author: str             # who wrote it ("writer-agent")
    reviewer: str | None    # who checked it ("reviewer-agent"), None until reviewed
    review_note: str | None
```

### 3.5 Case manifest (`data/cases/<letter_id>/case.json`)

`{"letter": GoldLetter, "records": [GoldRecord], "piece": Piece | null, "label_path": str | null}`. The web reads a derived, slimmer version (section 6).

## 4. Pipeline (`precheck/agent/graph.py`)

A LangGraph `StateGraph` with a step budget. Measurement checks run before judgment checks, and a judgment must cite verbatim label text or it is downgraded.

1. `extract`: claims from `piece.text`. LLM mode asks for verbatim spans (JSON list); every span is located in `piece.text` with exact then fuzzy matching (rapid character alignment, no external service) to get offsets, page and bbox. Rules mode splits sentences and keeps the ones that look like claims (numbers, efficacy verbs, comparatives, safety words). Spans that cannot be located are dropped and counted.
2. `retrieve`: for each claim, top 5 label passages by BM25 over passages (plus optional embeddings, fused by reciprocal rank). Section titles are indexed with their passages.
3. `measure`: deterministic checks per claim, each a `Measurement`:
   * `numbers_match`: every percentage, ratio, n, time point and dose in the claim appears in a top passage (allowing 50% == 50 percent == one half where simple); flag otherwise.
   * `exclusivity_language`: only, first, first and only, #1, leading, unique, unlike any.
   * `absolute_safety`: safe, no side effects, well tolerated without qualification, gentle.
   * `superlatives`: best, most, fastest, strongest, powerful, unparalleled, proven.
   * `timing_claim`: fast, rapid, quickly, in N days or weeks, starts working; compare with label time points.
   * `comparative_without_h2h`: vs, compared with, better than, more than, superior, outperformed, when no top passage names the comparator.
   * `responder_subset`: "of responders", "among patients who responded", denominators that are not the randomized population.
   * `population_scope`: ages, line of therapy, disease severity or combination terms in the claim that are absent from or contradict Indications and Usage.
   * `pro_claim`: quality of life, feel, live, everyday life, freedom, normal, remission language.
   * `weak_evidence_terms`: post hoc, exploratory, subgroup, open label, single arm, real world, case study, data on file in the claim or its footnote.
4. `judge`: LLM, batched claims per call (at most 8 per call). For each claim it gets the claim, its measurements, its top passages with ids, the label's indication text and the boxed warning. It returns verdict, categories, evidence (passage id plus a verbatim quote), a one or two sentence message in OPDP's terms, and an optional suggestion. Rules mode maps measurements to verdicts with fixed rules instead.
5. `verify`: every evidence quote must be a verbatim substring (after whitespace and quote normalization) of the cited passage; drop the ones that are not. A `supported` verdict with no surviving evidence becomes `unsupported` with severity `review`. A non pass verdict with no surviving evidence keeps its verdict but severity drops to `review`. If more than a third of a batch failed verification, re-judge that batch once (counts against the budget).
6. `risk`: piece level. Collect the boxed warning and the Warnings and Precautions subsection titles. Measure whether each risk is mentioned in the piece (keywords from the title plus fuzzy match), then (LLM mode) judge whether the piece presents the most serious risks with prominence comparable to benefits. Emits at most one `risk_omitted` finding listing the omitted risks, and an `indication_incomplete` finding when the piece's indication statement is missing populations, limitations or required combinations from Indications and Usage.
7. `assemble`: the `Report`, plus `summary` counts.

Budget: at most 12 LLM calls per piece by default (`PRECHECK_MAX_LLM_CALLS`). The graph records every node it runs in `RunInfo.steps`.

Entry point used by everything else:

```python
def run_check(piece: Piece, label: Label, *, mode: Literal["rules", "llm"] = "llm",
              provider: LLMProvider | None = None, max_llm_calls: int = 12,
              on_event: Callable[[dict], None] | None = None) -> Report
```

`on_event` receives `{"type": "step", "node": str, "status": "start"|"done"|"retry", "detail": str}` so the service can stream progress.

Other public helpers: `precheck.labels.load_label(setid, version) -> Label`, `precheck.labels.resolve_pinned(brand_or_setid, as_of: date) -> (setid, version)`, `precheck.pieces.load_piece(path_or_bytes, filename, *, ocr="auto") -> Piece`, `precheck.vault.build_payload(report, piece, label, *, piece_doc_version_id, label_doc_version_id) -> dict`.

## 5. LLM providers (`precheck/llm/`)

```python
class LLMProvider(Protocol):
    name: str
    model: str
    def complete_json(self, system: str, prompt: str, *, schema_hint: str, max_tokens: int = 4000) -> tuple[dict | list, Usage]: ...
```

* `ClaudeCLIProvider(model="claude-haiku-5-5")` shells out to `claude -p --model <model> --output-format json --max-turns 1 --tools ""` with the prompt on stdin, parses `result`, and reads `total_cost_usd` and usage. This is how recorded runs are made on the author's machine.
* `AnthropicProvider` uses the `anthropic` SDK when `ANTHROPIC_API_KEY` is set (this is what a deployment uses).
* `ReplayProvider(cache_dir="data/llm_cache")` wraps any provider. The key is sha256 of (provider family, model, system, prompt). A hit returns the stored response with no call; a miss calls through (or raises in `strict` mode). Tests and CI run in strict replay.
* `NullProvider` for rules mode.

JSON parsing is tolerant: strip code fences, take the first JSON value, validate with pydantic, retry once with the validation error appended.

## 6. Evaluation (`precheck/eval/`)

* Units: gold records with `record_kind == "claim"` and `checkable_from_label` true, plus all `omission` records, per in scope letter. Presentation records are counted and reported as "not assessed" (they depend on video, audio or layout).
* Matching a gold claim to a pipeline claim: normalize (lowercase, strip punctuation and footnote markers, collapse whitespace). Match if token F1 >= 0.5, or if at least 80% of the gold tokens appear in order inside the pipeline claim. One pipeline claim may match several gold claims.
* Caught: a matched pipeline claim has a finding with verdict not in {supported, not_assessed}. Category agreement is reported separately (any overlap between gold and predicted categories).
* Omissions caught: a `risk_omitted` finding whose `omitted` list fuzzily matches at least one of the gold `omitted_risks`.
* Extraction recall: share of gold claims matched by any pipeline claim (independent of verdict).
* Linking: for gold claims with `label_section_ids`, top 1 and top 3 section hit rate of the claim's evidence links (a hit if the linked passage's section is the gold section or its descendant or ancestor), against a pure BM25 baseline.
* Controls: share of controls judged `supported` with severity `pass` (specificity). Controls are run as single claim pieces against their pinned label.
* Unconfirmed flags: pipeline findings on claims that no gold record matched. Not counted as false positives, because letters are not exhaustive, but reported as a rate per piece.
* Splits: by year, by material type, and before versus after 2026-07-01 (to be honest about letters that older models may have seen during training).
* Output: `data/results/<run_name>/results.json` with all metrics, per letter rows and per record rows, and a `report.md` summary.

## 7. Service (`service/`)

FastAPI app, Celery workers on Redis, Postgres with pgvector, S3 compatible object storage (MinIO in compose). Docker Compose brings it all up with `docker compose up`.

HTTP API (JSON, versioned under `/v1`):

* `POST /v1/pieces` multipart upload. Stores bytes in S3 under `pieces/<sha256>`, creates or returns the existing piece row (idempotent by content hash). 201 or 200 with `{"piece_id", "pages", "status"}`.
* `POST /v1/labels/resolve` `{"brand" | "setid", "as_of": "YYYY-MM-DD"}` resolves the pinned version and enqueues a fetch if not cached. Returns `{"setid","version","status"}`.
* `POST /v1/checks` `{"piece_id", "label": {"setid","version"} | {"brand","as_of"}, "mode": "rules"|"llm"}` with header `Idempotency-Key`. Same key and same body returns the same check (200); same key with a different body returns 409. New checks return 202 with `{"check_id","status":"queued"}`.
* `GET /v1/checks/{id}` status, progress (node events), timings, error if any.
* `GET /v1/checks/{id}/events` Server-Sent Events stream of node events until done.
* `GET /v1/checks/{id}/report` the `Report`.
* `GET /v1/checks/{id}/vault-payload` the Vault annotation batch payloads.
* `POST /v1/checks/{id}/vault-push` pushes the piece and label renditions and the annotations to a Vault (the bundled mock by default) with retries and backoff. Returns created annotation ids.
* `GET /healthz`, `GET /readyz` (checks Postgres, Redis, S3).
* The mock Vault router from `precheck.vault.mock` is mounted at `/mock-vault` (implements auth, create document, add rendition, annotations batch create and list, as documented for API v26.3).

Workers: `ingest_piece` (text layer, OCR fallback, page images to S3), `resolve_label` (DailyMed fetch, parse, store passages and embeddings), `run_check` (calls `precheck.run_check`, writes claims and findings, emits events through Redis pub/sub), `push_vault`. Tasks use `acks_late`, `autoretry_for` transient errors with exponential backoff and jitter, a Redis `SET NX` lock per idempotency key, and a Redis token bucket to rate limit model calls. Results live in Postgres, not the Celery result backend. A beat schedule checks tracked labels nightly for new DailyMed versions (label drift).

## 8. Web (`web/`)

Next.js (app router) with `output: "export"` and `basePath: "/opdp-precheck"`, deployed to GitHub Pages from the `gh-pages` branch. No server code. Data comes from `web/public/data/`:

* `index.json`: list of cases with letter metadata, verdict counts, caught and missed counts.
* `cases/<letter_id>.json`: letter, records, piece (blocks and page image paths), claims, findings, label excerpt (only the passages that are linked, with their section titles), matches between gold records and findings, the Vault payload.
* `labels/<setid>-v<version>.json`: full parsed label for the label viewer (lazy loaded).
* `results.json`: the evaluation summary from section 6.
* `pages/<letter_id>/<n>.jpg`: exhibit page images.

Pages: Overview (`/`), Cases (`/cases`), Case (`/cases/[id]`, statically generated from `index.json`), Results (`/results`), Try it (`/try`), Method (`/method`).

Try it runs in the browser: the user pastes promotional copy and picks a drug, the page fetches the current label from openFDA (`https://api.fda.gov/drug/label.json`, which sends `Access-Control-Allow-Origin: *`), runs the TypeScript port of BM25 and the measurement checks, and, if the user pastes their own Anthropic API key, runs the judge with direct browser access (`anthropic-dangerous-direct-browser-access: true`). The key stays in memory only. Parity fixtures produced by the Python implementation (`web/public/data/parity.json`) keep the two ports honest.

## 9. Vault export (`precheck/vault/`)

For a report, build two batches for `POST /api/v26.3/objects/documents/annotations/batch`:

1. On the label rendition (`document_version_id__sys` of the label document): one `anchor__sys` per linked passage, `anchor_name__sys` = section number plus a short passage label (at most 140 chars), placemark with `page_number__sys`, `text_start_index__sys`, `text_end_index__sys` and `coordinates__sys` when the label rendition PDF is available, otherwise text indices only.
2. On the piece (`document_version_id__sys` of the piece document): one `document_link__sys` per claim with surviving evidence, `title__sys` = the claim text (selected text), placemark `type__sys: text__sys`, `style__sys: text_link__sys`, `page_number__sys`, `coordinates__sys` from the claim bbox (8 numbers per rectangle, 72 DPI, origin bottom left), and `references: [{"type__sys": "anchor__sys", "document_version_id__sys": <label>, "annotation__sys": <anchor id>}]`. Findings that are not `pass` also add a `note__sys` with the message so the reviewer sees it in Vault.

Batches are at most 500 annotations. The mock validates required fields and returns `{"responseStatus":"SUCCESS","data":[{"responseStatus":"SUCCESS","id__sys": "...", "document_version_id__sys": "..."}]}` like the real API.

## 10. Changes made during the build

Recorded here so the sections above stay true to the code.

* `run_check(piece, label, *, mode, provider, max_llm_calls=None, claims=None, piece_checks=True, on_event=None)`. `claims` judges a fixed list of claims (used for single claim controls), `piece_checks=False` skips the piece level risk and indication step, and `max_llm_calls=None` means `PRECHECK_MAX_LLM_CALLS` or 12 (the evaluation uses 24 because long decks run out at 12).
* Retrieval (step 2) also searches long claims sentence by sentence, adds passages that state the claim's own figures or name its trial (including figures under table headings such as "n (%)" and "Median (months)"), and adds the lead paragraphs of each linked section. Section cross references such as "(5.1, 5.2)" are not figures. The tokenizer folds plurals and has about 40 stopwords; searches drop the product's own names.
* A second look (after step 5): a claim judged unsupported or `needs_other_reference` is searched again part by part, and judged once more if that finds new passages. One call is always kept for the piece level step.
* The judge returns `severity` with the verdict: `must_fix` only when the claim is false, contradicts the label, broadens the population or indication, makes an unsupported comparison, superlative or exclusivity claim, or drops a qualifier that changes the meaning; `review` for accurate claims whose presentation could mislead in context; `pass` for supported claims. It is never `must_fix` without verified evidence.
* `Finding.evidence` lists the verified, quoted links first, then up to 3 retrieval only links with no quote. `numbers_match` reports `info` when a figure is elsewhere in the label but not in the linked passages.
* The SPL parser skips Recent Major Changes, keeps line breaks and unit superscripts as text, parses patient leaflets laid out as tables cell by cell, and gives untitled Medication Guide, patient information and boxed warning sections a standard title. Missing section ids are synthesized as `sec-<n>` in document order, the same way as `scripts/gold_tools.py`.
* Omission records that name Indications and Usage count as caught by an `indication_incomplete` finding.
* Results files only gained fields: control rows carry `letter_id` and `split`, letter rows `split`, `must_fix` and `unconfirmed_must_fix`, and the summary `dev_test`, `must_fix`, `cost_usd_controls`, `cost_usd_total`, plus `no_must_fix`, `specificity_no_must_fix` and `by_kind` under `controls`. The split is dev (letters before 2026, used for tuning) and test (2026 letters, held out).
* The Vault payload is `{"batches": [...]}` with `anchor_keys`; piece links point to anchors through `{{anchor:<id>}}` placeholders that the client fills in after the anchors are created. The mock router is created by `precheck.vault.mock.create_mock_vault_router()`.
* Page images live under `data/cases/<id>/pages/<exhibit>/<i>.jpg`. The per case JSON for the web is `data/results/<run>/cases/<id>.json` with an `exhibits` list, and `web/scripts/export_data.py` turns a run into `web/public/data/` in the shapes documented in `web/README.md`.
* The service's `POST /v1/checks/{id}/vault-push` returns 202 and runs the push in the background, `POST /v1/pieces` returns `pages: null` until ingestion finishes, and `/v1/labels/resolve` returns 202 while a label is fetched.
