"""Model providers (Claude CLI, Anthropic API, replay cache, null) and shared JSON handling."""
from __future__ import annotations

import os
from pathlib import Path

from ..paths import data_dir
from .anthropic_api import AnthropicProvider
from .base import (
    Budget,
    BudgetExhausted,
    LLMCallError,
    LLMError,
    LLMProvider,
    LLMRefusal,
    LLMResponseError,
    LLMUnavailable,
    ReplayMiss,
    TextProvider,
    Usage,
    call_validated,
    parse_json_text,
)
from .claude_cli import ClaudeCLIProvider
from .null import NullProvider
from .replay import ReplayProvider, replay_key

PROVIDERS = ("claude_cli", "anthropic", "replay", "null")
DEFAULT_MODEL = "claude-haiku-5-5"
FALLBACK_MODEL = "claude-sonnet-5-5"   # asked once when the main model's safety classifier declines


def make_provider(name: str, *, model: str = DEFAULT_MODEL, record: bool = True,
                  cache_dir: Path | None = None) -> TextProvider:
    """A provider by name.

    `claude_cli` and `anthropic` are wrapped in a recording ReplayProvider when `record` is true, so a live
    run also fills the replay cache. `replay` answers from the cache only and never calls a model.
    """
    cache = cache_dir or data_dir() / "llm_cache"
    if name == "null":
        return NullProvider()
    if name == "replay":
        return ReplayProvider(None, cache, strict=True, model=model)
    fallback = os.environ.get("PRECHECK_FALLBACK_MODEL", FALLBACK_MODEL) or None
    if name == "claude_cli":
        live: TextProvider = ClaudeCLIProvider(model, fallback_model=fallback)
    elif name == "anthropic":
        live = AnthropicProvider(model, fallback_model=fallback)
    else:
        raise ValueError(f"unknown provider {name!r}; choose one of {', '.join(PROVIDERS)}")
    return ReplayProvider(live, cache) if record else live


def default_provider(model: str = DEFAULT_MODEL) -> TextProvider:
    """The provider named by PRECHECK_PROVIDER, else the Anthropic API when ANTHROPIC_API_KEY is set, else
    the Claude CLI; model from PRECHECK_MODEL when set. Live providers record into the replay cache."""
    name = os.environ.get("PRECHECK_PROVIDER") or ("anthropic" if os.environ.get("ANTHROPIC_API_KEY") else "claude_cli")
    return make_provider(name, model=os.environ.get("PRECHECK_MODEL") or model)


__all__ = [
    "DEFAULT_MODEL",
    "FALLBACK_MODEL",
    "PROVIDERS",
    "AnthropicProvider",
    "Budget",
    "BudgetExhausted",
    "ClaudeCLIProvider",
    "LLMCallError",
    "LLMError",
    "LLMProvider",
    "LLMRefusal",
    "LLMResponseError",
    "LLMUnavailable",
    "NullProvider",
    "ReplayMiss",
    "ReplayProvider",
    "TextProvider",
    "Usage",
    "call_validated",
    "default_provider",
    "make_provider",
    "parse_json_text",
    "replay_key",
]
