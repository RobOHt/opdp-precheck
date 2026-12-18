# OPDP Precheck

A pre-MLR claim check for pharma promotional pieces, graded against the FDA's own enforcement letters.

**Live: https://roboht.github.io/opdp-precheck/**

![The NIKTIMVO case, with every claim located on the page the FDA published, the finding for the selected claim and the FDA letter beside it](docs/uat/02-case-niktimvo.png)

It reads a promotional piece (a PDF or image, usually with no usable text layer), finds every claim on the page, links each claim to the passage of the drug's label that supports or contradicts it, quoted verbatim from the label version in force on the piece's date, judges it in the terms the FDA's Office of Prescription Drug Promotion (OPDP) uses, and exports the links as Veeva Vault PromoMats annotations. Then it is scored against the 111 untitled and warning letters OPDP issued from 2023 to 2026, which quote the violating claims word for word and say why they are misleading.

Independent demo by Robin Zhong. Not affiliated with Solstice Health, Veeva or the FDA, and not regulatory advice.

## Why I built it

I built this as a working answer to Solstice's posting for a founding full stack engineer in Toronto. Solstice's December 2026 product update describes a Pre-MLR Check that compares every claim in an asset with the brand's approved claims library, and its demo runs on a fictional brand. Its Applied AI posting names evaluation "where ground truth is slow" as an open problem, because reviewer outcomes arrive late and in inconsistent formats. The FDA already publishes adjudicated ground truth for real pieces, so I built the same kind of claim level check and graded it against those letters, in the stack the posting asks for (FastAPI, Celery and Redis, Postgres with pgvector, S3, LangGraph and Next.js).

## Results

Graded on the 48 letters whose exhibit is a readable document and whose findings can be checked against the prescribing information: 156 FDA cited claims, 38 omissions, and 196 label supported control claims that a reviewer approved. Claude Sonnet 5.5 is the judge in the main run; Claude Haiku 5.5 is the comparison.

| Measure | Sonnet 5.5 | Haiku 5.5 |
| --- | --- | --- |
| FDA cited claims caught | 127 of 156 (81%) | 134 of 156 (86%) |
| Caught when the claim was found on the page | 98% | 98% |
| Omissions caught (risks or indication limits FDA said were missing) | 24 of 38 (63%) | 24 of 38 (63%) |
| Label supported controls passed as supported | 181 of 196 (92%) | 154 of 196 (79%) |
| Controls with no must fix finding | 190 of 196 (97%) | 176 of 196 (90%) |
| Must fix findings per piece | 8.5 | 12.6 |
| Linking, label section of the evidence right at top 1 (BM25 alone on the same units) | 52% (23%) | 60% (24%) |
| Model cost for all 51 pieces and 196 controls | $16.67 | $2.30 |

Prompts and retrieval were tuned only on the 39 letters issued before 2026. The 9 letters from 2026 were held out until the final runs.

| Sonnet 5.5 | Dev, 39 letters before 2026 | Test, 9 letters from 2026 (held out) |
| --- | --- | --- |
| FDA cited claims caught | 86 of 109 (79%) | 41 of 47 (87%) |
| Controls passed as supported | 144 of 155 (93%) | 37 of 41 (90%) |
| Controls with no must fix | 150 of 155 (97%) | 40 of 41 (98%) |
| Omissions caught | 21 of 28 | 3 of 10 |

What the numbers do not say. FDA letters are not exhaustive, so a flag on a claim no letter cites is reported as unconfirmed rather than counted as wrong (5.98 unconfirmed must fix flags per piece with Sonnet; a sample of them were real problems OPDP did not cite, others are false alarms). Omission recall on the held out letters is weak. TV ads are checked from their scripts and on screen text only, so findings about visuals, audio or timing are recorded but not graded. Letters whose objections rest on studies outside the label are recorded but not graded. Older letters may be in the models' training data, which is one reason the 2026 letters are reported separately.

## How it works

1. **Read the piece.** Each page is read from the PDF text layer and with OCR (RapidOCR in overlapping strips, long side capped at 4,000 px), and the reading with more plausible words wins, because FDA exhibit text layers are often partial OCR that drops logotype words or is scrambled font data. Reading order uses an XY cut so two column safety blocks read one column at a time.
2. **Pin the label.** The DailyMed SPL version in force on the piece's date, parsed into sections with their SPL ids and LOINC codes and into passages (paragraphs, list items, table rows with their headers), so every quote points at a stable anchor.
3. **Find the claims.** A model lists claims as exact spans, and each span is located in the page text to get its page and box. Spans that cannot be located are dropped.
4. **Link.** BM25 over passages, plus passages that state the claim's own figures or name its trial, plus the lead paragraphs of each linked section, which carry the study design and population.
5. **Measure, then judge.** Deterministic checks run first (numbers that do not appear in the label, "only" and "first", "fast", responder subsets, population scope, patient reported outcome language, post hoc or single arm terms). The judge then gives a verdict in OPDP's categories with a severity, and every verdict must quote the label verbatim. Quotes are verified in code; a verdict whose quote is not in the passage is downgraded. Claims judged unsupported get one second look with a narrower search.
6. **Piece level checks.** Whether the boxed warning and the most serious warnings appear at all, and whether the indication statement keeps the label's populations and limits.
7. **Export.** The links become Vault annotations (`anchor__sys` on the label, `document_link__sys` on the piece, `note__sys` for findings) in the shapes of the Vault REST API v26.3, pushed through a validating mock Vault in this repository.

The pipeline is a LangGraph graph with a per piece budget of model calls, and every step emits progress events.

## The service

`service/` runs the same pipeline as a backend: FastAPI for the API, Celery workers on Redis for ingestion, label fetching, checks and Vault pushes, Postgres with pgvector for pieces, labels, passages, checks and findings, and S3 compatible storage (MinIO in Compose) for files and page images. Checks take an `Idempotency-Key` (a replay with the same body returns the same check, a different body returns 409), workers retry only transient errors with exponential backoff and jitter behind a Redis lock per job, a Redis token bucket in Lua rate limits model calls across workers, progress streams over Server-Sent Events, Vault pushes resume instead of duplicating documents, and a nightly beat job looks for newer DailyMed versions of the labels in use. `docker compose up` in `service/` brings it all up; `service/README.md` has the details and what an AWS deployment would change.

## The gold set

`data/gold/` holds 111 letters and 572 records: 419 quoted claims, 61 omissions and 92 presentation findings, each with FDA's reasoning, one verbatim sentence from the letter, the label sections it cites (resolved to SPL ids in the pinned label), and whether it can be checked from the label alone. Every claim and quote was checked by code against the letter text, every claim was looked for on the exhibit FDA published (by text layer and OCR), and every label was pinned to the version in force on the letter date, including archived versions. The 196 controls are promotional claims written to be faithful to the pinned label, plus minimal repairs of FDA cited claims, each with a verbatim supporting quote, reviewed independently (2 of 198 rejected, 9 fixed).

The gold set was built by parallel agents working from a shared toolkit (`scripts/gold_tools.py`) and per part validators, with the public FDA inputs vendored in `data/sources/`, so it rebuilds from the repository.

## How it was tested

* `pytest` (127 tests in `tests/`): the SPL parser, piece loading and OCR choice, retrieval, every measurement check on phrasing quoted in the letters, the pipeline with recorded model responses (no network), the verify step, the Vault payload round trip through the mock, and the evaluation matcher.
* `service/tests` (138 tests, plus 3 that need the Compose stack): idempotency by content hash and by key, the check lifecycle and events, retry and backoff on transient errors, the rate limiter, the Vault client, and the SSE stream; strict mypy and ruff clean. An end to end smoke run against Docker Compose uploaded the NIKTIMVO exhibit, pinned its label, ran a check with live progress events and pushed the annotations to the mock Vault.
* `web/` (52 vitest tests): the browser's first pass in Try it (tokenizer, BM25, figure and trial anchored passages, section openings and every measurement check) agrees exactly with the Python core on all 1,001 claims of the final run, same passages, scores and wording. The judge prompt and lexicons are generated from the Python source, not copied by hand.
* End to end on the live site in a browser, every page at laptop and phone width, with screenshots in `docs/uat/`.
* The evaluation itself (`python -m precheck eval`), with every model response recorded in `data/llm_cache/` so the runs replay without calling a model.

## Run it

Python 3.12 or later.

```sh
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[ocr,dev]"
export ANTHROPIC_API_KEY=...                        # or use --provider replay for recorded runs

# check one piece against the label in force on a date
python -m precheck check exhibit.pdf --brand NIKTIMVO --as-of 2026-04-22 --provider anthropic --model claude-sonnet-5-5 --out report.json --vault-out vault.json

# replay the graded evaluation from the recorded responses (no model calls)
python -m precheck eval --run-name replay --provider replay --model claude-sonnet-5-5

# the service
cd service && cp .env.example .env && docker compose up --build

# the site
cd web && npm ci && npm run build && npm run serve   # http://localhost:4173/opdp-precheck/
```

The recorded runs on the site were made through the Claude Code CLI (`--provider claude_cli`); a deployment uses the Anthropic API.

## Repository map

| Path | What it is |
| --- | --- |
| `precheck/` | The library: models, labels, pieces and OCR, retrieval, checks, LLM providers, the LangGraph pipeline, Vault export, evaluation, CLI |
| `service/` | FastAPI, Celery, Postgres, Redis and S3 backend, Docker Compose |
| `web/` | The Next.js site, a static export on GitHub Pages |
| `data/gold/`, `data/cases/` | Letters, records, controls and case manifests |
| `data/labels/` | Parsed labels, pinned versions |
| `data/results/` | Evaluation runs (`final-sonnet`, `final-haiku`) with per case reports |
| `data/sources/` | The FDA letter texts and the curated letter list the gold set was built from |
| `docs/DESIGN.md` | The contract every part was built against |

## Sources

FDA Office of Prescription Drug Promotion untitled and warning letters and the promotional exhibits FDA published with them; DailyMed structured product labels, pinned by version; openFDA for the live label in Try it. Exhibits are shown as the FDA published them, for commentary on its findings.
