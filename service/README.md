# OPDP Precheck service

The service runs the `precheck` library as a production style backend: an HTTP API to upload promotional
pieces, pin FDA labels and start checks; background workers that ingest, fetch, check and export; and the
storage behind them. It is the part of the demo that shows the backend: FastAPI, Celery on Redis, Postgres
with pgvector, S3 compatible storage and a Veeva Vault integration.

Independent demo by Robin Zhong. Not affiliated with Solstice Health, Veeva or the FDA. Not regulatory advice.

## Architecture

```
                 HTTP (JSON), Server-Sent Events
  client  <------------------------------------------>  api: FastAPI on uvicorn
                                                         |  /v1/...   /healthz   /readyz
                                                         |  /mock-vault (precheck's mock Vault router)
                                                         |
          +----------------------+-----------------------+----------------------+
          | SQL                  | enqueue, locks,       | put, presign         |
          v                      | rate limits, pub/sub  v                      |
  Postgres 16 + pgvector         v                  MinIO locally, S3 in AWS   |
  (pieces, pages, labels,   Redis 7                 pieces/<sha256>            |
   passages + embeddings,   (Celery broker,         page-images/<sha256>.jpg   |
   checks, events, claims,   idempotency locks,          ^                     |
   findings, vault pushes,   token buckets,              |                     |
   label drift)              event pub/sub,              |                     |
          ^                  label pin cache)            |                     |
          |                      |                       |                     |
          |                      v                       |                     |
          +------------  worker: Celery  ----------------+                     |
                         queues ingest, labels, checks, vault, maintenance     |
                         runs precheck (LangGraph pipeline) per check          |
                         pushes to Vault (the mock by default) ----------------+
                                 ^
                                 |
                         beat: Celery beat
                         nightly label drift check, stalled work sweeper (every 5 minutes)
```

Code map (`service/app`):

| Module | What it does |
|---|---|
| `main.py` | App factory, middleware, routers, the mock Vault mount |
| `api/` | Routes: `pieces`, `labels`, `checks` (with SSE and Vault), `health` |
| `schemas.py` | Request and response models, including the v1 wire shape of the report |
| `pipeline.py` | The only module that touches precheck: a `Pipeline` protocol and the adapter that imports precheck lazily |
| `catalog.py`, `checks.py` | Pieces and labels (upload by content hash, pin cache); checks (`Idempotency-Key`, views, saving reports) |
| `jobs.py`, `exports.py` | Background jobs as plain functions (ingest, label fetch, check, Vault push, drift, sweeper) |
| `worker.py` | Celery app, task wrappers, retry policy, beat schedule, request id propagation |
| `runtime.py`, `settings.py` | The shared clients (one `Services` object per process) and `PRECHECK_*` settings |
| `models.py`, `db.py`, `migrations/` | SQLAlchemy 2.0 models, engine and sessions, and the Alembic migration |
| `bootstrap.py` | One-off deploy step: migrations, then the bucket |
| `storage.py` | S3 client: content addressed keys, checksums, bucket bootstrap, presigned URLs |
| `vault.py` | Vault REST client: session auth, documents, renditions, annotation batches, retries |
| `ratelimit.py`, `locks.py`, `events.py` | Redis token bucket (Lua), idempotency locks, progress events and SSE |
| `errors.py`, `observability.py` | One error body, transient versus permanent errors, JSON logs with request ids |

## Run it

You need Docker. From the repository root:

```
docker compose -f service/docker-compose.yml up -d --build
python service/scripts/smoke.py
docker compose -f service/docker-compose.yml down        # add -v to delete the data volumes
```

The stack is project `opdp-precheck`. Every port binds to 127.0.0.1, on numbers chosen not to clash with
other local services (change them in `service/.env`, see `.env.example`):

| Service | URL |
|---|---|
| API and OpenAPI docs | http://localhost:28080/docs |
| MinIO console | http://localhost:29001 |
| Postgres | localhost:25432, database and user `precheck` |
| Redis | localhost:26379 |

Start order is enforced by healthchecks: Postgres, Redis and MinIO become healthy, the one-off `bootstrap`
container applies the migrations and creates the bucket, and only after it exits successfully do the API,
the worker and beat start. MinIO no longer publishes community images on Docker Hub, so the stack uses
Chainguard's build of it (`cgr.dev/chainguard/minio`).

The smoke script uploads the exhibit FDA attached to its April 2026 NIKTIMVO letter, pins the NIKTIMVO
label in force on 2026-04-22, runs a rules mode check while printing its progress events, reads the report,
replays the request with the same `Idempotency-Key`, fetches a page image through its presigned URL and
pushes the result to the mock Vault. The exhibit is a scan, so ingestion runs OCR on CPU and takes about
two minutes on a laptop; the check itself takes seconds. The label is fetched from DailyMed, so the stack
needs internet access.

Tests run without Docker. SQLite stands in for Postgres, fakeredis (with Lua) for Redis, moto for S3,
respx for Vault, Celery runs tasks inline, and a fake pipeline stands in for precheck:

```
.venv\Scripts\python.exe -m pytest service/tests
.venv\Scripts\python.exe -m ruff check service
.venv\Scripts\python.exe -m mypy --config-file service/mypy.ini service
```

Tests marked `precheck` run the real library (and push a real report into precheck's mock Vault) and skip
when it is not importable. Tests marked `docker` run against the compose stack (the migration on real
Postgres with pgvector, MinIO checksum enforcement) and skip when it is down. Type checking is mypy in
strict mode.

## API

All routes are under `/v1` and documented in OpenAPI at `/docs`. Every error answer has the same body,
`{"error": {"code", "message", "request_id", "details"}}`, and every response carries `X-Request-ID`.

| Route | What it does |
|---|---|
| `POST /v1/pieces` | Upload a PDF, PNG or JPEG (multipart). 201 for new bytes, 200 for bytes seen before |
| `GET /v1/pieces/{id}` | Status and page count; ingestion runs in the background |
| `GET /v1/pieces/{id}/pages` | Page sizes and presigned image URLs |
| `POST /v1/labels/resolve` | `{"brand" or "setid", "as_of"}` to the DailyMed version in force; queues the fetch |
| `GET /v1/labels/{setid}/versions/{version}` | Fetch status and passage count |
| `GET /v1/labels/drift` | Labels in use that DailyMed has since replaced |
| `POST /v1/checks` | Start a check (`Idempotency-Key` header supported); 202 |
| `GET /v1/checks/{id}` | Status, every progress event, timings, summary, error |
| `GET /v1/checks/{id}/events` | Server-Sent Events until the check finishes |
| `GET /v1/checks/{id}/report` | The report: claims, label evidence, findings |
| `GET /v1/checks/{id}/vault-payload` | The Vault annotation batches a push would send |
| `POST /v1/checks/{id}/vault-push`, `GET` | Push to Vault; status and created annotation ids |
| `GET /healthz`, `GET /readyz` | Liveness (process only) and readiness (Postgres, Redis, S3) |

## How the background work stays correct

### Delivery is at least once

Celery acknowledges a task only after it finishes (`acks_late`) and puts it back if the worker process
dies (`reject_on_worker_lost`). Each worker process holds one message at a time (prefetch 1), so a slow
OCR job never sits on messages other workers could take. Tasks have a soft time limit of 540 seconds and a
hard limit of 600. The Redis visibility timeout (one hour) is longer than the longest retry delay plus the
hard limit, so Redis never hands a task that is still waiting or running to a second worker. Ingestion,
labels, checks, Vault pushes and maintenance have their own queues, so a burst of OCR cannot starve checks.

At least once delivery means a job can run twice, so every job is idempotent.

### Idempotency

* **Uploads, by content.** A piece is stored at `pieces/<sha256>` and the `pieces.sha256` column is
  unique. The same bytes return the existing piece with 200 and are not ingested again; two concurrent
  uploads of the same bytes meet at the unique constraint and both answer with the winner.
* **Checks, by `Idempotency-Key`.** The key is stored with the check (unique) together with the SHA-256 of
  the request body after validation and normalization, so key order or an omitted default do not make two
  identical requests look different. The same key and body return the original check with 200; the same
  key with a different body is a 409 `idempotency_key_reused`; two racing requests meet at the unique
  constraint and the loser answers as a replay.
* **Jobs, by lock and state.** Each job takes a Redis lock named after its row (`SET key token NX EX ttl`)
  and stops if another worker holds it. The TTL is longer than the hard time limit, so a lock never expires
  under a running job, and a crashed worker's lock frees itself. Release is a compare and delete in Lua, so
  a job never releases a lock it no longer owns. After taking the lock the job reads the row's state, so a
  second delivery of finished work does nothing.
* **Vault pushes, by checkpoint.** Each step (piece document, label document, renditions, every annotation
  batch) is saved on the push row as soon as Vault confirms it, so a retry resumes where the last attempt
  stopped instead of creating duplicate documents. One gap remains and is documented in the code: Vault's
  batch API has no idempotency key, so if Vault creates a batch and the answer is lost on the way back,
  the retry creates that batch again.

### Retries

Failures are sorted into two kinds. Transient ones (connection errors, timeouts, HTTP 408, 425, 429 and
5xx, S3 throttling, a database connection dropping, a model provider overloaded, the model call budget
exhausted for now) raise `TransientError`. Everything else is permanent: the job records a stable error
code on the row (`label_not_found`, `piece_unreadable`, `report_contract_mismatch`, and so on) and does not
retry. The library wraps network failures in its own exception types, so the adapter decides by the cause
chain, not by the outer type.

Only `TransientError` is retried (`autoretry_for`), up to five times, with exponential backoff (2, 4, 8, 16
and 32 seconds, capped at 300) and full jitter, so retries from many workers spread out instead of arriving
together. On the last attempt the job records `retries_exhausted` with the last error. Each retry appears in
the check's event stream with the reason. A check waiting for a piece or label that another worker is
still preparing is enqueued again after a short delay instead of retried, so waiting does not use up the
error budget; a check pulls its own inputs when nobody else is preparing them.

The Vault client has its own retries (tenacity) for 429, 5xx, connection errors and `API_LIMIT_EXCEEDED`,
honouring `Retry-After`, and renews an expired session once. Vault reports most errors as HTTP 200 with
`"responseStatus": "FAILURE"`, so the client checks the body, not only the status.

### Rate limiting

A token bucket lives in a Redis hash and one Lua script refills and spends it atomically, reading the clock
from Redis so workers with skewed clocks still agree. Two buckets use it:

* **Model calls, shared by every worker.** The adapter wraps the model provider so each live call first
  takes a token. The wrapper sits under precheck's replay cache, so cached answers never wait. A call waits
  up to 60 seconds for a token; past that the task gives its slot back and retries later with backoff
  instead of holding a worker. The default is 30 calls a minute with a burst of 5.
* **Writes per client.** `POST` routes answer 429 with `Retry-After` when a client goes past its rate. If
  Redis is down this check lets requests through rather than taking the API down with it.

### Progress events and Server-Sent Events

Every progress event is a row with the next sequence number of its check (an atomic `UPDATE ... RETURNING`
on the check), so events are totally ordered. A terminal status is written in the same transaction as its
event. After each commit the event is announced on Redis pub/sub. The SSE route replays stored events after
`Last-Event-ID`, then waits on pub/sub and reads Postgres again on every wake up and on a two second timer.
Pub/sub is only a doorbell: a lost message, a late subscriber or a Redis outage delays an event by at most
one poll and never drops it. A client that has seen every event of a finished check gets 204, which tells
a browser `EventSource` to stop reconnecting.

### Saved before enqueued

Rows are committed before their job is enqueued, so a crash in between can only leave work queued in
Postgres with no message. Beat runs a sweeper every five minutes that enqueues queued work older than 15
minutes again; jobs are idempotent, so enqueueing twice is harmless. If the broker is down when the API
enqueues, the API logs it and still answers, because the row is safe.

### Label drift

A nightly beat task looks up the latest DailyMed version of every label that checks use. A newer version
is recorded once in `label_drift` (unique per set id and version) and listed at `GET /v1/labels/drift`, so
reviewers know which reports were checked against a label that has since changed.

## Data

Postgres tables: `pieces` (unique content hash) and `pages`; `labels` and `label_passages` (document order,
with a nullable 384 dimension pgvector `embedding` and an HNSW cosine index); `checks` (UUID, unique
idempotency key, request hash, status, mode, attempts, timings, error, the report as JSONB) with
`check_events`, `claims` and `findings`; `vault_pushes` (a partial unique index allows one live push per
check and Vault); `label_drift`. The report is kept whole because it is what the API serves; its claims and
findings are also rows so they can be queried across checks. Passage embeddings are stored when precheck's
embeddings are switched on (`PRECHECK_EMBEDDINGS=1` with fastembed installed); otherwise the column stays
empty and retrieval uses BM25.

The models run on SQLite for unit tests (JSON instead of JSONB, JSON instead of `vector`). A Docker test
applies the migration to an empty Postgres database and compares the result with the models, so the two
cannot drift apart.

## Configuration

Everything is read from `PRECHECK_*` environment variables (`service/app/settings.py`). The main ones:

| Variable | Default | Meaning |
|---|---|---|
| `PRECHECK_DATABASE_URL` | local Postgres | SQLAlchemy URL (`postgresql+psycopg://...`) |
| `PRECHECK_REDIS_URL` | `redis://localhost:6379/0` | Broker, locks, buckets, pub/sub, cache |
| `PRECHECK_S3_ENDPOINT_URL` | unset (AWS) | MinIO endpoint locally |
| `PRECHECK_S3_PUBLIC_ENDPOINT_URL` | unset | Host used to sign URLs handed to clients |
| `PRECHECK_S3_BUCKET` | `opdp-precheck` | Bucket for pieces and page images |
| `PRECHECK_LLM_PROVIDER` | `anthropic` | `anthropic`, `claude_cli`, or `replay` (cache only) |
| `PRECHECK_LLM_CALLS_PER_MINUTE`, `PRECHECK_LLM_BURST` | 30, 5 | Model call rate shared by all workers |
| `PRECHECK_MAX_LLM_CALLS` | 12 | Model call budget per check |
| `PRECHECK_TASK_MAX_RETRIES` | 5 | Retries for transient errors |
| `PRECHECK_DAILYMED_TIMEOUT_SECONDS`, `PRECHECK_DAILYMED_ATTEMPTS` | 20, 3 | Bounds DailyMed calls, including the one inside `POST /v1/labels/resolve` |
| `PRECHECK_VAULT_BASE_URL` | the mock | Vault to push to |
| `PRECHECK_VAULT_USERNAME`, `PRECHECK_VAULT_PASSWORD` | `demo`, unset | Vault service account |
| `PRECHECK_LOG_FORMAT` | `json` | `json` or `text` |

Secrets have no working defaults. The model provider key is the standard `ANTHROPIC_API_KEY`.

## Deploying on AWS: what would change

* **Compute.** ECS on Fargate (EKS works the same way): the API as a service behind an Application Load
  Balancer, with `FORWARDED_ALLOW_IPS` set to the load balancer so rate limits see real client addresses;
  one worker service per queue, scaled on queue depth (ingestion is CPU heavy, checks wait on the model);
  exactly one beat task, or EventBridge Scheduler calling the same tasks; the bootstrap command as a one-off
  task in the deploy pipeline, so migrations finish before new code takes traffic.
* **Postgres.** RDS for PostgreSQL 16 with the `vector` extension, Multi-AZ, RDS Proxy in front of the
  workers' connection pools, automated backups and point in time recovery.
* **Redis.** ElastiCache (Redis OSS or Valkey) with Multi-AZ failover. A failover can lose the last writes,
  which the design tolerates (locks expire, events are in Postgres, the sweeper re-enqueues); if losing a
  queued message is not acceptable, move the broker to SQS, which Celery supports, and keep Redis for
  locks, rate limits, pub/sub and cache.
* **S3.** A private bucket with Block Public Access, SSE-KMS, versioning and lifecycle rules (page images
  to Infrequent Access); no endpoint override; task IAM roles instead of access keys; presigned URLs signed
  for the regional endpoint.
* **Secrets.** Secrets Manager for the database password, the Vault service account and the model provider
  key, injected as environment variables by the task definition, with rotation for the database.
* **Observability.** OpenTelemetry instrumentation for FastAPI, Celery, SQLAlchemy, Redis, botocore and
  httpx, exported through the ADOT collector to CloudWatch or to Datadog. The JSON logs already carry the
  request id from the API into the workers; it would join the trace id. Metrics and alarms on queue depth,
  task retries and failures, rate limiter waits, check latency, Vault errors and model spend.
* **Cost controls.** The shared model call rate limit and the per check call budget stay; the replay cache
  keeps repeated runs free; the recorded `cost_usd` per check feeds a daily spend alarm and AWS Budgets.
  Workers on Fargate Spot where interruptions are acceptable (jobs are idempotent and retried), ingestion
  workers scaled to zero when idle, and S3 lifecycle rules on old page images.
* **Security.** Private subnets and VPC endpoints for S3, WAF on the load balancer, authentication on the
  API (the demo has none; OIDC or signed tokens per tenant), and `Idempotency-Key` scoped per tenant.
* **A real Vault.** Point `PRECHECK_VAULT_BASE_URL` at the customer's vault, set the document type fields
  (`PRECHECK_VAULT_PIECE_FIELDS`, `PRECHECK_VAULT_LABEL_FIELDS`) to that vault's configuration, use a
  dedicated integration user, and add a token bucket for Vault's burst limits like the one for model calls.
