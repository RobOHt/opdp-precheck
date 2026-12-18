"""The provider for rules mode: there is no model, and asking it anything is a programming error."""
from __future__ import annotations

from .base import LLMUnavailable, TextProvider, Usage


class NullProvider(TextProvider):
    name = "null"
    model = "none"
    family = "none"

    def complete_text(self, system: str, prompt: str, *, max_tokens: int) -> tuple[str, Usage]:
        raise LLMUnavailable("rules mode has no model; NullProvider cannot answer")
