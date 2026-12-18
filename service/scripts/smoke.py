"""End to end smoke test against a running stack (docker compose).

Uploads the NIKTIMVO exhibit FDA attached to its April 2026 untitled letter, pins the NIKTIMVO label in
force on 2026-04-22, runs a rules mode check while following its Server-Sent Events, reads the report,
replays the request with the same Idempotency-Key, fetches a page image through its presigned URL, and
pushes the result to the mock Vault.

    python service/scripts/smoke.py [--base-url http://localhost:28080] [--piece path/to/exhibit.pdf]

Exits non zero on the first failed step.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx

REPO = Path(__file__).resolve().parents[2]
DEFAULT_PIECE = REPO / "data" / "cases" / "2026-04-22_NIKTIMVO_192125" / "exhibit-1.pdf"


class SmokeFailure(RuntimeError):
    pass


def step(title: str) -> None:
    print(f"\n== {title}", flush=True)


def wait_for(
    what: str, probe: Callable[[], dict[str, Any] | None], *, timeout: float, every: float = 2.0
) -> dict[str, Any]:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = probe()
        if result is not None:
            return result
        time.sleep(every)
    raise SmokeFailure(f"timed out after {timeout:.0f}s waiting for {what}")


def expect(response: httpx.Response, *statuses: int) -> dict[str, Any]:
    if response.status_code not in statuses:
        raise SmokeFailure(
            f"{response.request.method} {response.request.url} answered {response.status_code}: {response.text}"
        )
    body: dict[str, Any] = response.json() if response.content else {}
    return body


def follow_events(client: httpx.Client, check_id: str, timeout: float) -> list[dict[str, Any]]:
    """Read the check's SSE stream until it ends, printing each event."""
    events: list[dict[str, Any]] = []
    fields: dict[str, str] = {}
    with client.stream("GET", f"/v1/checks/{check_id}/events", timeout=httpx.Timeout(10.0, read=timeout)) as response:
        if response.status_code != 200:
            raise SmokeFailure(f"event stream answered {response.status_code}")
        for line in response.iter_lines():
            if line.startswith(":"):
                continue
            if line:
                name, _, value = line.partition(": ")
                fields[name] = value
                continue
            if "data" in fields:
                event = json.loads(fields["data"])
                events.append(event)
                node, status, detail = event["node"] or "", event["status"] or "", event["detail"] or ""
                print(f"  [{event['seq']:>3}] {event['type']:<6} {node:<14} {status:<10} {detail}"[:160])
            fields = {}
    return events


def run(base_url: str, piece_path: Path, timeout: float) -> dict[str, Any]:
    summary: dict[str, Any] = {"base_url": base_url}
    with httpx.Client(base_url=base_url, timeout=60.0) as client:
        step("readiness")

        def is_ready() -> dict[str, Any] | None:
            try:
                response = client.get("/readyz")
            except httpx.TransportError:
                return None
            body: dict[str, Any] = response.json()
            return body if response.status_code == 200 else None

        print(json.dumps(wait_for("/readyz", is_ready, timeout=120)["checks"]))

        step(f"upload {piece_path.relative_to(REPO) if piece_path.is_relative_to(REPO) else piece_path}")
        data = piece_path.read_bytes()
        uploaded = client.post("/v1/pieces", files={"file": (piece_path.name, data, "application/pdf")})
        piece = expect(uploaded, 200, 201)
        print(f"  {uploaded.status_code} piece {piece['piece_id']} ({piece['size_bytes']} bytes), {piece['status']}")
        again = client.post("/v1/pieces", files={"file": (piece_path.name, data, "application/pdf")})
        expect(again, 200)
        same_piece = again.json()["piece_id"] == piece["piece_id"]
        print(f"  re-upload of the same bytes: {again.status_code}, same piece: {same_piece}")

        def piece_ready() -> dict[str, Any] | None:
            current = expect(client.get(f"/v1/pieces/{piece['piece_id']}"), 200)
            if current["status"] == "failed":
                raise SmokeFailure(f"ingestion failed: {current['error']}")
            return current if current["status"] == "ready" else None

        started = time.monotonic()
        piece = wait_for("ingestion", piece_ready, timeout=timeout)
        print(f"  ingested in {time.monotonic() - started:.1f}s: {piece['pages']} pages")
        summary["piece"] = {"piece_id": piece["piece_id"], "pages": piece["pages"]}

        step("page images (presigned GET)")
        pages = expect(client.get(f"/v1/pieces/{piece['piece_id']}/pages"), 200)
        first = pages["pages"][0]
        image = httpx.get(first["image_url"], timeout=30.0)
        if image.status_code != 200 or not image.content.startswith(b"\xff\xd8\xff"):
            raise SmokeFailure(f"presigned page image fetch answered {image.status_code}")
        size = f"{first['width']}x{first['height']} pt"
        print(f"  page 0 source {first['source']}, {size}, image {len(image.content)} bytes")

        step("pin the label: NIKTIMVO as of 2026-04-22")
        resolved = client.post("/v1/labels/resolve", json={"brand": "NIKTIMVO", "as_of": "2026-04-22"})
        label = expect(resolved, 200, 202)
        print(f"  {resolved.status_code} {label['setid']} v{label['version']} ({label['status']})")

        def label_ready() -> dict[str, Any] | None:
            current = expect(client.get(f"/v1/labels/{label['setid']}/versions/{label['version']}"), 200)
            if current["status"] == "failed":
                raise SmokeFailure(f"label fetch failed: {current['error']}")
            return current if current["status"] == "ready" else None

        label = wait_for("the label fetch", label_ready, timeout=timeout)
        print(f"  {label['title']}: {label['passages']} passages, effective {label['effective_date']}")
        summary["label"] = {"setid": label["setid"], "version": label["version"], "passages": label["passages"]}

        step("check (rules mode), following Server-Sent Events")
        key = f"smoke-{uuid.uuid4().hex}"
        body = {
            "piece_id": piece["piece_id"],
            "label": {"setid": label["setid"], "version": label["version"]},
            "mode": "rules",
        }
        accepted = client.post("/v1/checks", json=body, headers={"Idempotency-Key": key})
        check_id = expect(accepted, 202)["check_id"]
        print(f"  202 check {check_id}")
        events = follow_events(client, check_id, timeout)
        check = expect(client.get(f"/v1/checks/{check_id}"), 200)
        if check["status"] != "succeeded":
            raise SmokeFailure(f"check {check['status']}: {check['error']}")
        print(f"  {check['status']} after {check['attempts']} attempt(s); timings {json.dumps(check['timings'])}")

        replay = client.post("/v1/checks", json=body, headers={"Idempotency-Key": key})
        conflict = client.post("/v1/checks", json={**body, "mode": "llm"}, headers={"Idempotency-Key": key})
        same_check = replay.json()["check_id"] == check_id
        print(f"  same Idempotency-Key and body: {replay.status_code}, same check: {same_check}")
        print(f"  same key, different body: {conflict.status_code} {conflict.json()['error']['code']}")
        if replay.status_code != 200 or conflict.status_code != 409:
            raise SmokeFailure("Idempotency-Key semantics did not hold")

        step("report")
        report = expect(client.get(f"/v1/checks/{check_id}/report"), 200)
        print(f"  {len(report['claims'])} claims, summary {json.dumps(report['summary'])}")
        for finding in [f for f in report["findings"] if f["severity"] != "pass"][:5]:
            print(f"  - {finding['severity']:<8} {finding['verdict']:<22} {finding['message']}"[:160])
        summary["check"] = {
            "check_id": check_id,
            "events": len(events),
            "claims": len(report["claims"]),
            "summary": report["summary"],
            "pipeline_ms": check["timings"]["pipeline_ms"],
        }

        step("Vault export to the mock Vault")
        preview = expect(client.get(f"/v1/checks/{check_id}/vault-payload"), 200)
        sizes = [len(batch["annotations"]) for batch in preview["payload"].get("batches", [])]
        print(f"  preview: batches of {sizes} annotations (placeholders: {preview['placeholders']})")
        pushed = client.post(f"/v1/checks/{check_id}/vault-push")
        expect(pushed, 200, 202)

        def push_done() -> dict[str, Any] | None:
            current = expect(client.get(f"/v1/checks/{check_id}/vault-push"), 200)
            if current["status"] == "failed":
                raise SmokeFailure(f"vault push failed: {current['error']}")
            return current if current["status"] == "succeeded" else None

        push = wait_for("the Vault push", push_done, timeout=timeout)
        documents = f"piece {push['piece_document_version_id']}, label {push['label_document_version_id']}"
        print(
            f"  {push['status']}: {documents}, "
            f"{push['anchors_created']} anchors, {push['annotations_created']} piece annotations"
        )
        print(f"  annotation ids: {push['annotation_ids'][:10]}")
        summary["vault"] = {
            key: push[key]
            for key in (
                "piece_document_version_id",
                "label_document_version_id",
                "anchors_created",
                "annotations_created",
            )
        }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url", default="http://localhost:28080")
    parser.add_argument("--piece", type=Path, default=DEFAULT_PIECE)
    parser.add_argument("--timeout", type=float, default=600.0, help="seconds to wait for each background step")
    args = parser.parse_args()
    if not args.piece.exists():
        print(f"piece not found: {args.piece}", file=sys.stderr)
        return 2
    try:
        summary = run(args.base_url, args.piece.resolve(), args.timeout)
    except (SmokeFailure, httpx.HTTPError) as exc:
        print(f"\nSMOKE FAILED: {exc}", file=sys.stderr)
        return 1
    print("\nSMOKE PASSED")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
