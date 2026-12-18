"""Health probes, request ids, the error body, and the OpenAPI document."""

from __future__ import annotations

import logging

import fakeredis
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from service.app.observability import ContextFilter, JsonFormatter, accept_request_id, request_id_var
from service.app.runtime import Services


def test_liveness_reports_the_version(client: TestClient, services: Services) -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": services.settings.service_version}


def test_readiness_checks_every_dependency(client: TestClient) -> None:
    response = client.get("/readyz")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ready"
    assert set(body["checks"]) == {"postgres", "redis", "s3"}
    assert all(check["ok"] for check in body["checks"].values())


def test_readiness_fails_when_a_dependency_is_down(client: TestClient, redis_server: fakeredis.FakeServer) -> None:
    redis_server.connected = False

    response = client.get("/readyz")

    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "unavailable"
    assert body["checks"]["redis"] == {
        "ok": False,
        "latency_ms": body["checks"]["redis"]["latency_ms"],
        "error": "ConnectionError",
    }
    assert body["checks"]["postgres"]["ok"] and body["checks"]["s3"]["ok"]


def test_every_response_carries_a_request_id(client: TestClient) -> None:
    generated = client.get("/healthz").headers["x-request-id"]
    assert len(generated) == 32

    echoed = client.get("/healthz", headers={"X-Request-ID": "trace-abc.123"}).headers["x-request-id"]
    assert echoed == "trace-abc.123"

    replaced = client.get("/healthz", headers={"X-Request-ID": "bad id with spaces"}).headers["x-request-id"]
    assert replaced != "bad id with spaces" and len(replaced) == 32


def test_request_ids_appear_in_logs(client: TestClient, caplog: pytest.LogCaptureFixture) -> None:
    caplog.handler.addFilter(ContextFilter())
    with caplog.at_level(logging.INFO, logger="precheck.access"):
        client.get("/v1/labels/drift", headers={"X-Request-ID": "req-42"})
    access = [r for r in caplog.records if r.name == "precheck.access"]
    assert access[-1].getMessage().startswith("GET /v1/labels/drift 200")
    rendered = JsonFormatter().format(access[-1])
    assert '"request_id": "req-42"' in rendered
    assert '"path": "/v1/labels/drift"' in rendered and '"status": 200' in rendered


def test_json_log_lines_carry_the_request_id() -> None:
    record = logging.LogRecord("precheck.test", logging.INFO, __file__, 1, "hello %s", ("world",), None)
    token = request_id_var.set("req-7")
    try:
        ContextFilter().filter(record)
    finally:
        request_id_var.reset(token)
    line = JsonFormatter().format(record)
    assert '"request_id": "req-7"' in line and '"message": "hello world"' in line


def test_unknown_routes_use_the_error_body(client: TestClient) -> None:
    response = client.get("/v1/nothing-here")
    assert response.status_code == 404
    error = response.json()["error"]
    assert error["code"] == "not_found"
    assert error["request_id"] == response.headers["x-request-id"]


def test_unexpected_errors_return_a_500_with_the_request_id(app: FastAPI) -> None:
    def explode() -> None:
        raise RuntimeError("boom")

    app.add_api_route("/explode", explode)
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/explode", headers={"X-Request-ID": "req-500"})

    assert response.status_code == 500
    assert response.json() == {
        "error": {
            "code": "internal_error",
            "message": "An unexpected error occurred. Quote the request id.",
            "request_id": "req-500",
        }
    }
    assert response.headers["x-request-id"] == "req-500"


def test_a_database_outage_is_a_503_with_retry_after(app: FastAPI) -> None:
    def database_down() -> None:
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    app.add_api_route("/db-down", database_down)
    with TestClient(app) as client:
        response = client.get("/db-down")

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "database_unavailable"
    assert response.headers["retry-after"] == "5"


def test_openapi_documents_the_v1_api(client: TestClient) -> None:
    spec = client.get("/openapi.json").json()
    assert spec["info"]["title"] == "OPDP Precheck API"
    paths = spec["paths"]
    for path in (
        "/v1/pieces",
        "/v1/labels/resolve",
        "/v1/checks",
        "/v1/checks/{check_id}",
        "/v1/checks/{check_id}/events",
        "/v1/checks/{check_id}/report",
        "/v1/checks/{check_id}/vault-payload",
        "/v1/checks/{check_id}/vault-push",
        "/healthz",
        "/readyz",
    ):
        assert path in paths
    post_check = paths["/v1/checks"]["post"]
    assert {p["name"] for p in post_check["parameters"]} == {"Idempotency-Key"}
    assert {"200", "202", "409", "429"} <= set(post_check["responses"])
    assert post_check["responses"]["409"]["content"]["application/json"]["schema"]["$ref"].endswith("/ErrorResponse")
    assert "text/event-stream" in paths["/v1/checks/{check_id}/events"]["get"]["responses"]["200"]["content"]


@pytest.mark.parametrize("value", [None, "", "x" * 129, "has space", "new\nline"])
def test_unsafe_request_ids_are_replaced(value: str | None) -> None:
    replacement = accept_request_id(value)
    assert replacement != value and len(replacement) == 32
