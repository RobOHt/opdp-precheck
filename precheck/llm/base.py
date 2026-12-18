"""Provider protocol, usage accounting, errors and tolerant JSON handling (docs/DESIGN.md section 5)."""
from __future__ import annotations

import json
import re
import threading
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

from pydantic import ValidationError


class LLMError(RuntimeError):
    """Base class for model call failures."""


class LLMUnavailable(LLMError):
    """The provider cannot run here (CLI not installed, no credentials, rules mode)."""


class LLMCallError(LLMError):
    """The call failed. `transient` errors (rate limits, timeouts, overload) are worth retrying."""

    def __init__(self, message: str, *, transient: bool = False) -> None:
        super().__init__(message)
        self.transient = transient


class LLMRefusal(LLMCallError):
    """A safety classifier declined the request (for example promotional text about a botulinum toxin)."""


class LLMResponseError(LLMError):
    """The model answered, but not with usable JSON (or it declined, or was cut off)."""


class ReplayMiss(LLMError):
    """Strict replay found no recorded response for this exact request."""


class BudgetExhausted(LLMError):
    """The run has used its allowed number of model calls."""


@dataclass(frozen=True)
class Usage:
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float | None
    duration_ms: int
    cached: bool = False   # served from the replay cache, no call made

    def to_json(self) -> dict[str, Any]:
        return {"provider": self.provider, "model": self.model, "input_tokens": self.input_tokens,
                "output_tokens": self.output_tokens, "cost_usd": self.cost_usd, "duration_ms": self.duration_ms}


class LLMProvider(Protocol):
    name: str
    model: str

    def complete_json(self, system: str, prompt: str, *, schema_hint: str,
                      max_tokens: int = 4000) -> tuple[dict | list, Usage]: ...


def compose_prompt(prompt: str, schema_hint: str) -> str:
    return (f"{prompt}\n\nReturn only JSON in exactly this shape, with no prose or code fences around it:\n"
            f"{schema_hint}")


_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL)


def parse_json_text(text: str) -> dict | list:
    """The first JSON object or array in a model reply (code fences and surrounding prose ignored)."""
    candidates = [m.group(1) for m in _FENCE.finditer(text)] + [text]
    decoder = json.JSONDecoder()
    for candidate in candidates:
        for start, ch in enumerate(candidate):
            if ch not in "[{":
                continue
            try:
                value, _ = decoder.raw_decode(candidate, start)
            except json.JSONDecodeError:
                continue
            if isinstance(value, (dict, list)):
                return value
    snippet = " ".join(text.split())[:200]
    raise LLMResponseError(f"no JSON object or array in the reply: {snippet!r}")


class TextProvider(ABC):
    """A provider that returns text; JSON handling is shared."""

    name: str
    model: str
    family: str = "anthropic"   # replay keys are shared within a family (claude_cli and anthropic)

    @abstractmethod
    def complete_text(self, system: str, prompt: str, *, max_tokens: int) -> tuple[str, Usage]: ...

    def complete_json(self, system: str, prompt: str, *, schema_hint: str,
                      max_tokens: int = 4000) -> tuple[dict | list, Usage]:
        text, usage = self.complete_text(system, compose_prompt(prompt, schema_hint), max_tokens=max_tokens)
        return parse_json_text(text), usage


@dataclass
class Budget:
    """Counts model calls against a cap and adds up their usage. Safe to share between threads."""

    max_calls: int
    calls: int = 0
    usages: list[Usage] = field(default_factory=list)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def take(self) -> None:
        with self._lock:
            if self.calls >= self.max_calls:
                raise BudgetExhausted(f"model call budget of {self.max_calls} is used up")
            self.calls += 1

    def remaining(self) -> int:
        with self._lock:
            return self.max_calls - self.calls

    def record(self, usage: Usage) -> None:
        with self._lock:
            self.usages.append(usage)

    @property
    def cost_usd(self) -> float | None:
        costs = [u.cost_usd for u in self.usages if u.cost_usd is not None]
        return round(sum(costs), 6) if costs else None

    @property
    def all_cached(self) -> bool:
        return bool(self.usages) and all(u.cached for u in self.usages)


def call_validated[T](provider: LLMProvider, system: str, prompt: str, *, schema_hint: str,
                   validate: Callable[[Any], T], budget: Budget, max_tokens: int = 4000) -> T:
    """One JSON call, validated; on a parse or validation error, one more call with the error appended.

    Both calls count against `budget`. Raises the last error when the retry fails too.
    """
    attempt_prompt = prompt
    for attempt in range(2):
        budget.take()
        try:
            data, usage = provider.complete_json(system, attempt_prompt, schema_hint=schema_hint,
                                                 max_tokens=max_tokens)
        except LLMResponseError as exc:
            error = str(exc)
        else:
            budget.record(usage)
            try:
                return validate(data)
            except (ValidationError, ValueError, TypeError) as exc:
                error = str(exc)
        if attempt == 1:
            raise LLMResponseError(f"invalid model output after one retry: {error[:500]}")
        attempt_prompt = (f"{prompt}\n\nYour previous reply could not be used: {error[:800]}\n"
                          "Answer again with valid JSON in the required shape.")
    raise AssertionError("unreachable")
