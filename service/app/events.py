"""Check progress events: stored in Postgres, announced on Redis pub/sub, streamed as SSE.

Postgres is the source of truth. Every event gets the next sequence number of its check
(an atomic ``UPDATE ... RETURNING`` on the check row), so events are totally ordered and
a client can resume from the last id it saw. Pub/sub only wakes streams up: a stream
reads from Postgres after every wake up and also polls on a timer, so a lost pub/sub
message, a late subscriber or a Redis outage delays an event by at most one poll
interval and never drops it.
"""

from __future__ import annotations

import json
import logging
import uuid
from collections.abc import AsyncIterator
from dataclasses import dataclass
from datetime import datetime
from typing import Any

import anyio
from redis import Redis
from redis.asyncio import Redis as AsyncRedis
from redis.asyncio.client import PubSub
from redis.exceptions import RedisError
from sqlalchemy import select, update
from sqlalchemy.orm import Session, sessionmaker
from sse_starlette import ServerSentEvent

from service.app.models import Check, CheckEvent, RunStatus

logger = logging.getLogger(__name__)


def channel_for(check_id: uuid.UUID) -> str:
    return f"precheck:checks:{check_id}:events"


@dataclass(frozen=True)
class EventView:
    seq: int
    type: str
    node: str | None
    status: str | None
    detail: str | None
    attempt: int
    at: datetime

    @classmethod
    def of(cls, event: CheckEvent) -> EventView:
        return cls(
            seq=event.seq,
            type=event.type,
            node=event.node,
            status=event.status,
            detail=event.detail,
            attempt=event.attempt,
            at=event.created_at,
        )

    def to_json(self) -> dict[str, Any]:
        return {
            "seq": self.seq,
            "type": self.type,
            "node": self.node,
            "status": self.status,
            "detail": self.detail,
            "attempt": self.attempt,
            "at": self.at.isoformat(),
        }


class EventRecorder:
    """Appends events to a check and announces them."""

    def __init__(self, session_factory: sessionmaker[Session], redis: Redis) -> None:
        self._session_factory = session_factory
        self._redis = redis

    def add(
        self,
        session: Session,
        check_id: uuid.UUID,
        *,
        type: str,
        node: str | None = None,
        status: str | None = None,
        detail: str | None = None,
        attempt: int = 1,
    ) -> CheckEvent:
        """Add an event inside the caller's transaction. Call :meth:`announce` after it commits."""
        seq = session.execute(
            update(Check)
            .where(Check.id == check_id)
            .values(event_seq=Check.event_seq + 1)
            .returning(Check.event_seq)
            .execution_options(synchronize_session=False)
        ).scalar_one()
        event = CheckEvent(
            check_id=check_id, seq=seq, type=type, node=node, status=status, detail=detail, attempt=attempt
        )
        session.add(event)
        session.flush()
        return event

    def record(self, check_id: uuid.UUID, **fields: Any) -> EventView:
        """Add an event in its own transaction and announce it."""
        with self._session_factory.begin() as session:
            view = EventView.of(self.add(session, check_id, **fields))
        self.announce(check_id, view)
        return view

    def announce(self, check_id: uuid.UUID, view: EventView) -> None:
        try:
            self._redis.publish(channel_for(check_id), json.dumps(view.to_json()))
        except RedisError:
            logger.warning("could not publish check event; streams will pick it up by polling", exc_info=True)


def load_events(
    session_factory: sessionmaker[Session], check_id: uuid.UUID, after_seq: int
) -> tuple[RunStatus | None, list[EventView]]:
    """The check's status, then its events after ``after_seq``.

    The status is read first: a terminal status is committed together with the final
    event, so when the status read sees it, the event read that follows sees the event.
    """
    with session_factory() as session:
        status = session.scalar(select(Check.status).where(Check.id == check_id))
        events = session.scalars(
            select(CheckEvent)
            .where(CheckEvent.check_id == check_id, CheckEvent.seq > after_seq)
            .order_by(CheckEvent.seq)
        ).all()
        return status, [EventView.of(event) for event in events]


async def _subscribe(redis: AsyncRedis, channel: str) -> PubSub | None:
    pubsub = redis.pubsub(ignore_subscribe_messages=True)
    try:
        await pubsub.subscribe(channel)
    except RedisError:
        logger.warning("event pub/sub unavailable; streaming by polling only", exc_info=True)
        await pubsub.aclose()
        return None
    return pubsub


async def _wait_for_wakeup(pubsub: PubSub | None, timeout: float) -> None:
    if pubsub is None:
        await anyio.sleep(timeout)
        return
    try:
        await pubsub.get_message(timeout=timeout)
    except RedisError:
        logger.warning("event pub/sub failed; streaming by polling", exc_info=True)
        await anyio.sleep(timeout)


async def stream_check_events(
    check_id: uuid.UUID,
    *,
    after_seq: int,
    session_factory: sessionmaker[Session],
    redis: AsyncRedis,
    poll_seconds: float,
) -> AsyncIterator[ServerSentEvent]:
    """Yield the check's events after ``after_seq`` until it has succeeded or failed."""
    pubsub = await _subscribe(redis, channel_for(check_id))
    last_seq = after_seq
    try:
        while True:
            status, events = await anyio.to_thread.run_sync(load_events, session_factory, check_id, last_seq)
            for event in events:
                yield ServerSentEvent(data=json.dumps(event.to_json()), event=event.type, id=str(event.seq))
                last_seq = event.seq
            if status is None or status.terminal:
                return
            await _wait_for_wakeup(pubsub, poll_seconds)
    finally:
        if pubsub is not None:
            with anyio.CancelScope(shield=True):
                try:
                    await pubsub.unsubscribe()
                    await pubsub.aclose()
                except RedisError:
                    logger.debug("pub/sub cleanup failed", exc_info=True)
