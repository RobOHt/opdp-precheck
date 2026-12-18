"""Liveness and readiness probes."""

from __future__ import annotations

import time
from collections.abc import Callable

import anyio
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text

from service.app.api.deps import ServicesDep
from service.app.schemas import DependencyStatus, HealthOut, ReadyOut

router = APIRouter(tags=["health"])

PROBE_TIMEOUT_SECONDS = 3.0


@router.get("/healthz", summary="Liveness")
def healthz(services: ServicesDep) -> HealthOut:
    """The process is up. Checks no dependencies, so a slow database never restarts healthy pods."""
    return HealthOut(status="ok", version=services.settings.service_version)


async def _probe(check: Callable[[], object]) -> DependencyStatus:
    started = time.perf_counter()
    try:
        with anyio.fail_after(PROBE_TIMEOUT_SECONDS):
            await anyio.to_thread.run_sync(check, abandon_on_cancel=True)
    except Exception as exc:
        return DependencyStatus(
            ok=False, latency_ms=round((time.perf_counter() - started) * 1000, 1), error=type(exc).__name__
        )
    return DependencyStatus(ok=True, latency_ms=round((time.perf_counter() - started) * 1000, 1))


@router.get(
    "/readyz",
    summary="Readiness",
    response_model=ReadyOut,
    responses={503: {"model": ReadyOut, "description": "At least one dependency is unavailable."}},
)
async def readyz(services: ServicesDep) -> JSONResponse:
    """Postgres, Redis and object storage all answer within a few seconds."""

    def postgres() -> None:
        with services.session_factory() as session:
            session.execute(text("SELECT 1"))

    probes: dict[str, Callable[[], object]] = {
        "postgres": postgres,
        "redis": services.redis.ping,
        "s3": services.store.ping,
    }
    results: dict[str, DependencyStatus] = {}

    async def run(name: str, check: Callable[[], object]) -> None:
        results[name] = await _probe(check)

    async with anyio.create_task_group() as group:
        for name, check in probes.items():
            group.start_soon(run, name, check)

    ready = all(result.ok for result in results.values())
    body = ReadyOut(status="ready" if ready else "unavailable", checks=dict(sorted(results.items())))
    return JSONResponse(body.model_dump(mode="json"), status_code=200 if ready else 503)
