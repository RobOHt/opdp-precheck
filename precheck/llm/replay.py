"""Record and replay model responses so tests, CI and the published demo run without model calls.

The key is sha256 of (provider family, model, system prompt, full prompt): any change to a prompt, a
label passage or a claim is a new key. A hit returns the stored text with its original usage (marked
`cached`). A miss calls the wrapped provider and stores the answer, or raises `ReplayMiss` in strict mode.
Records are small JSON files under `data/llm_cache/<key[:2]>/<key>.json`, committed with the repository.
"""
from __future__ import annotations

import hashlib
import json
import threading
from datetime import UTC, datetime
from pathlib import Path

from .base import ReplayMiss, TextProvider, Usage


def replay_key(family: str, model: str, system: str, prompt: str) -> str:
    payload = json.dumps([family, model, system, prompt], ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class ReplayProvider(TextProvider):
    name = "replay"

    def __init__(self, inner: TextProvider | None, cache_dir: Path, *, strict: bool = False,
                 model: str | None = None, family: str | None = None) -> None:
        if inner is None and model is None:
            raise ValueError("ReplayProvider needs an inner provider or an explicit model")
        self.inner = inner
        self.cache_dir = Path(cache_dir)
        self.strict = strict or inner is None
        self.model = model or inner.model  # type: ignore[union-attr]
        self.family = family or (inner.family if inner is not None else "anthropic")
        self._write_lock = threading.Lock()

    def path_for(self, key: str) -> Path:
        return self.cache_dir / key[:2] / f"{key}.json"

    def complete_text(self, system: str, prompt: str, *, max_tokens: int) -> tuple[str, Usage]:
        key = replay_key(self.family, self.model, system, prompt)
        path = self.path_for(key)
        if path.exists():
            record = json.loads(path.read_text(encoding="utf-8"))
            u = record["usage"]
            return record["text"], Usage(provider=u["provider"], model=u["model"], input_tokens=u["input_tokens"],
                                         output_tokens=u["output_tokens"], cost_usd=u["cost_usd"],
                                         duration_ms=u["duration_ms"], cached=True)
        if self.strict or self.inner is None:
            raise ReplayMiss(f"no recorded response {key[:16]} for model {self.model} in {self.cache_dir}")
        text, usage = self.inner.complete_text(system, prompt, max_tokens=max_tokens)
        record = {
            "key": key, "family": self.family, "model": self.model,
            "recorded_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "system_sha256": hashlib.sha256(system.encode("utf-8")).hexdigest(),
            "prompt_chars": len(prompt), "text": text, "usage": usage.to_json(),
        }
        with self._write_lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
            tmp.replace(path)
        return text, usage
