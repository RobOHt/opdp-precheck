"""Request dependencies: shared clients, database sessions and the write rate limit."""

from __future__ import annotations

import logging
from collections.abc import Iterator
from typing import Annotated, Any, cast

from fastapi import Depends, Request
from redis.asyncio import Redis as AsyncRedis
from redis.exceptions import RedisError
from sqlalchemy.orm import Session

from service.app.errors import ErrorResponse, RateLimited
from service.app.ratelimit import TokenBucket, retry_after_header
from service.app.runtime import Services

logger = logging.getLogger(__name__)

_DESCRIPTIONS = {
    400: "The request is malformed.",
    404: "Not found.",
    409: "Conflict with the current state of the resource.",
    413: "The upload is larger than the limit.",
    415: "The file type is not supported.",
    422: "The request body or parameters are not valid.",
    429: "Too many requests; see Retry-After.",
    503: "A dependency is unavailable; see Retry-After.",
}


def error_responses(*status_codes: int) -> dict[int | str, dict[str, Any]]:
    """OpenAPI entries for error answers, all with the standard error body."""
    return {code: {"model": ErrorResponse, "description": _DESCRIPTIONS[code]} for code in status_codes}


def get_services(request: Request) -> Services:
    return cast(Services, request.app.state.services)


ServicesDep = Annotated[Services, Depends(get_services)]


def get_session(services: ServicesDep) -> Iterator[Session]:
    with services.session_factory() as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


def get_async_redis(request: Request) -> AsyncRedis:
    return cast(AsyncRedis, request.app.state.async_redis)


AsyncRedisDep = Annotated[AsyncRedis, Depends(get_async_redis)]


def limit_writes(request: Request, services: ServicesDep) -> None:
    """Token bucket per client address on write endpoints. Fails open if Redis is down."""
    settings = services.settings
    client = request.client.host if request.client else "unknown"
    bucket = TokenBucket(
        services.redis,
        f"precheck:ratelimit:api:{client}",
        capacity=settings.api_write_burst,
        refill_per_second=settings.api_writes_per_minute / 60.0,
    )
    try:
        decision = bucket.try_acquire()
    except RedisError:
        logger.warning("rate limiter unavailable; allowing the request", exc_info=True)
        return
    if not decision.allowed:
        raise RateLimited(
            "Too many write requests from this client. Retry after the delay in Retry-After.",
            headers=retry_after_header(decision.retry_after),
        )


WriteRateLimit = Depends(limit_writes)
