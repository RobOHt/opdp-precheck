"""Claude through the Anthropic API (what a deployment uses; needs ANTHROPIC_API_KEY or an `ant` profile)."""
from __future__ import annotations

import time
from typing import Any

from .base import LLMCallError, LLMRefusal, LLMResponseError, LLMUnavailable, TextProvider, Usage

DEFAULT_MODEL = "claude-haiku-5-5"
# USD per million tokens (input, output), first party list prices. Haiku 5.5 prompts over 100K tokens cost
# more; the pipeline's prompts stay far below that.
PRICES_PER_MTOK: dict[str, tuple[float, float]] = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float | None:
    prices = PRICES_PER_MTOK.get(model)
    if prices is None:
        return None
    return round((input_tokens * prices[0] + output_tokens * prices[1]) / 1_000_000, 6)


class AnthropicProvider(TextProvider):
    name = "anthropic"

    def __init__(self, model: str = DEFAULT_MODEL, *, api_key: str | None = None, timeout_s: float = 120.0,
                 max_retries: int = 3, client: Any = None, fallback_model: str | None = None) -> None:
        self.model = model
        self.fallback_model = fallback_model
        if client is not None:
            self._client = client
            return
        try:
            import anthropic
        except ImportError as exc:  # pragma: no cover - anthropic is a core dependency
            raise LLMUnavailable("the anthropic package is not installed") from exc
        try:
            self._client = anthropic.Anthropic(api_key=api_key, timeout=timeout_s, max_retries=max_retries)
        except anthropic.AnthropicError as exc:
            raise LLMUnavailable(f"Anthropic client could not start: {exc}") from exc

    def complete_text(self, system: str, prompt: str, *, max_tokens: int) -> tuple[str, Usage]:
        try:
            return self._create(system, prompt, max_tokens, self.model)
        except LLMRefusal:
            # Haiku has no server-side refusal fallback, so a declined request gets one try on another model.
            if not self.fallback_model or self.fallback_model == self.model:
                raise
            return self._create(system, prompt, max_tokens, self.fallback_model)

    def _create(self, system: str, prompt: str, max_tokens: int, model: str) -> tuple[str, Usage]:
        import anthropic

        started = time.monotonic()
        try:
            message = self._client.messages.create(
                model=model, max_tokens=max_tokens, system=system,
                messages=[{"role": "user", "content": prompt}],
            )
        except (anthropic.RateLimitError, anthropic.APITimeoutError, anthropic.APIConnectionError,
                anthropic.InternalServerError) as exc:
            raise LLMCallError(f"Anthropic API unavailable after retries: {exc}", transient=True) from exc
        except anthropic.AuthenticationError as exc:
            raise LLMUnavailable(f"Anthropic API rejected the credentials: {exc}") from exc
        except anthropic.APIStatusError as exc:
            raise LLMCallError(f"Anthropic API error {exc.status_code}: {exc.message}") from exc
        if message.stop_reason == "refusal":
            raise LLMRefusal(f"{model} declined the request")
        if message.stop_reason == "max_tokens":
            raise LLMResponseError(f"the reply was cut off at max_tokens={max_tokens}")
        text = "".join(block.text for block in message.content if block.type == "text")
        u = message.usage
        input_tokens = (u.input_tokens + (getattr(u, "cache_creation_input_tokens", 0) or 0)
                        + (getattr(u, "cache_read_input_tokens", 0) or 0))
        return text, Usage(provider=self.name, model=model, input_tokens=input_tokens,
                           output_tokens=u.output_tokens,
                           cost_usd=estimate_cost(model, input_tokens, u.output_tokens),
                           duration_ms=int((time.monotonic() - started) * 1000))
