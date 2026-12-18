"""The FastAPI application.

Run with ``uvicorn service.app.main:create_app --factory``.
"""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from redis.asyncio import Redis as AsyncRedis

from service.app.api import checks, health, labels, pieces
from service.app.errors import BodySizeLimitMiddleware, UnhandledErrorMiddleware, install_error_handlers
from service.app.observability import RequestContextMiddleware, configure_logging
from service.app.runtime import Services, build_services
from service.app.settings import get_settings

logger = logging.getLogger(__name__)

DESCRIPTION = """
A pre-MLR claim check for pharmaceutical promotional pieces.

Upload a piece, pin the FDA label (DailyMed SPL) in force on a date, and start a check.
Workers locate every claim on the page, link it to the label passages that support or
contradict it, and judge it in the terms the FDA Office of Prescription Drug Promotion
uses. Follow progress as Server-Sent Events, read the report, and export the links to
Veeva Vault PromoMats as annotations.

Every error answer has the body `{"error": {"code", "message", "request_id"}}`.
Every response carries `X-Request-ID`; send your own to correlate logs.

Independent demo. Not affiliated with Solstice Health, Veeva or the FDA. Not regulatory advice.
"""

TAGS = [
    {"name": "pieces", "description": "Promotional pieces: upload once by content hash, ingested in the background."},
    {"name": "labels", "description": "FDA labels pinned to the DailyMed version in force on a date."},
    {"name": "checks", "description": "Checks, their progress stream, reports and Vault exports."},
    {"name": "health", "description": "Liveness and readiness probes."},
    {"name": "mock-vault", "description": "A local stand in for the Veeva Vault REST API (v26.3), for demos."},
]

_MOCK_VAULT_MODULES = {"precheck", "precheck.vault", "precheck.vault.mock"}


def _mount_mock_vault(app: FastAPI) -> None:
    """Mount precheck's mock Vault router if the library provides it."""
    try:
        from precheck.vault.mock import create_mock_vault_router
    except ModuleNotFoundError as exc:
        if exc.name not in _MOCK_VAULT_MODULES:
            raise
        logger.warning("precheck.vault.mock is not installed; /mock-vault is not mounted")
        return
    app.include_router(create_mock_vault_router(), prefix="/mock-vault")


def create_app(services: Services | None = None, *, async_redis: AsyncRedis | None = None) -> FastAPI:
    """Build the app. Tests pass their own services; the server builds them from the environment."""
    if services is None:
        settings = get_settings()
        configure_logging(settings.log_level, settings.log_format)
        from service.app.worker import CeleryDispatcher

        services = build_services(settings, dispatcher=CeleryDispatcher())
    settings = services.settings

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.async_redis = async_redis or AsyncRedis.from_url(settings.redis_url)
        try:
            yield
        finally:
            await app.state.async_redis.aclose()

    app = FastAPI(
        title="OPDP Precheck API",
        version=settings.service_version,
        description=DESCRIPTION,
        openapi_tags=TAGS,
        lifespan=lifespan,
    )
    app.state.services = services
    install_error_handlers(app)
    # The last middleware added runs first: request context, then unexpected errors, then the body limit.
    # The limit leaves room for multipart framing around the largest upload; the endpoint checks the file itself.
    app.add_middleware(BodySizeLimitMiddleware, max_body_size=settings.max_upload_bytes + 1024 * 1024)
    app.add_middleware(UnhandledErrorMiddleware)
    app.add_middleware(RequestContextMiddleware)

    app.include_router(health.router)
    app.include_router(pieces.router)
    app.include_router(labels.router)
    app.include_router(checks.router)
    if settings.mount_mock_vault:
        _mount_mock_vault(app)
    return app
