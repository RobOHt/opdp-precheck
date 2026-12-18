"""Idempotency locks: one holder per key across every worker, via Redis ``SET NX`` with a TTL.

Celery delivers tasks at least once (``acks_late``), so the same job can arrive twice,
for example after a worker is lost. Each job takes a lock named after the thing it works
on before it starts. A second delivery that finds the lock held stops, and a lock left by
a crashed worker expires after its TTL, which is longer than the task hard time limit.
Release is a compare and delete in Lua, so a holder never releases a lock it no longer owns.
"""

from __future__ import annotations

import logging
import uuid
from collections.abc import Iterator
from contextlib import contextmanager

from redis import Redis
from redis.exceptions import RedisError

logger = logging.getLogger(__name__)

_RELEASE = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
  return redis.call('DEL', KEYS[1])
end
return 0
"""


def lock_key(kind: str, identifier: str) -> str:
    return f"precheck:lock:{kind}:{identifier}"


class RedisLock:
    def __init__(self, redis: Redis, key: str, ttl_seconds: int) -> None:
        self.key = key
        self.ttl_seconds = ttl_seconds
        self._redis = redis
        self._token = uuid.uuid4().hex
        self._release = redis.register_script(_RELEASE)

    def acquire(self) -> bool:
        return bool(self._redis.set(self.key, self._token, nx=True, ex=self.ttl_seconds))

    def release(self) -> bool:
        return bool(self._release(keys=[self.key], args=[self._token]))


@contextmanager
def held_lock(redis: Redis, key: str, ttl_seconds: int) -> Iterator[bool]:
    """Yield True if this process now holds ``key``; release it on exit."""
    lock = RedisLock(redis, key, ttl_seconds)
    acquired = lock.acquire()
    try:
        yield acquired
    finally:
        if acquired:
            try:
                lock.release()
            except RedisError:
                # The TTL frees the key; failing the finished job over this would be worse.
                logger.warning("could not release lock; it will expire", extra={"lock": key}, exc_info=True)
