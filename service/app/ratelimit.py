"""Token bucket rate limiting shared by every process through Redis.

The bucket state (tokens left, last refill time) lives in one Redis hash and is read,
refilled and spent by a single Lua script, so concurrent workers can never spend the
same token twice. The script reads the clock from Redis ``TIME``, so workers with
skewed clocks still agree.

Two buckets use it: model calls (shared by all workers, so a burst of checks cannot
exceed the provider's rate limit) and write requests per client on the API.
"""

from __future__ import annotations

import math
import time
from collections.abc import Callable
from dataclasses import dataclass

from redis import Redis

from service.app.errors import TransientError

_TOKEN_BUCKET = """
local capacity = tonumber(ARGV[1])
local refill_per_ms = tonumber(ARGV[2])
local requested = tonumber(ARGV[3])
local clock = redis.call('TIME')
local now = tonumber(clock[1]) * 1000 + math.floor(tonumber(clock[2]) / 1000)
local state = redis.call('HMGET', KEYS[1], 'tokens', 'updated_ms')
local tokens = tonumber(state[1])
local updated = tonumber(state[2])
if tokens == nil or updated == nil then
  tokens = capacity
  updated = now
end
if now > updated then
  tokens = math.min(capacity, tokens + (now - updated) * refill_per_ms)
  updated = now
end
local allowed = 0
local wait_ms = 0
if tokens >= requested then
  tokens = tokens - requested
  allowed = 1
else
  wait_ms = math.ceil((requested - tokens) / refill_per_ms)
end
redis.call('HSET', KEYS[1], 'tokens', tostring(tokens), 'updated_ms', tostring(updated))
redis.call('PEXPIRE', KEYS[1], math.ceil(capacity / refill_per_ms) + 1000)
return {allowed, wait_ms}
"""


class RateLimitExceeded(TransientError):
    """No token became available within the allowed wait."""

    def __init__(self, key: str, retry_after: float) -> None:
        super().__init__(f"rate limit {key} exhausted; retry in {retry_after:.1f}s")
        self.retry_after = retry_after


@dataclass(frozen=True)
class Decision:
    allowed: bool
    retry_after: float  # seconds until enough tokens exist; 0 when allowed


class TokenBucket:
    def __init__(self, redis: Redis, key: str, *, capacity: int, refill_per_second: float) -> None:
        if capacity < 1 or refill_per_second <= 0:
            raise ValueError("capacity must be at least 1 and refill_per_second positive")
        self.key = key
        self.capacity = capacity
        self.refill_per_second = refill_per_second
        self._script = redis.register_script(_TOKEN_BUCKET)

    def try_acquire(self, tokens: int = 1) -> Decision:
        if tokens > self.capacity:
            raise ValueError("cannot ask for more tokens than the bucket holds")
        allowed, wait_ms = self._script(
            keys=[self.key], args=[self.capacity, repr(self.refill_per_second / 1000.0), tokens]
        )
        return Decision(allowed=bool(allowed), retry_after=int(wait_ms) / 1000.0)

    def acquire(
        self,
        tokens: int = 1,
        *,
        max_wait: float,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ) -> float:
        """Block until ``tokens`` are spent. Returns the seconds waited.

        Raises RateLimitExceeded (a TransientError) when the wait would pass ``max_wait``,
        so a background job gives its slot back and retries later instead of sleeping.
        """
        started = clock()
        deadline = started + max_wait
        while True:
            decision = self.try_acquire(tokens)
            if decision.allowed:
                return clock() - started
            if clock() + decision.retry_after > deadline:
                raise RateLimitExceeded(self.key, decision.retry_after)
            sleep(decision.retry_after)


def retry_after_header(seconds: float) -> dict[str, str]:
    return {"Retry-After": str(max(1, math.ceil(seconds)))}
