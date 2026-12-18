"""Claude through the Claude Code CLI (`claude -p`), how recorded runs are made on the author's machine.

Each call runs `claude -p --model <model> --output-format json --max-turns 1 --tools ""` with the prompt on
stdin (UTF-8) and our system prompt in a file. `--safe-mode` and `--strict-mcp-config` keep the user's
CLAUDE.md files, hooks, plugins and MCP servers out of the call, and the working directory is an empty
temporary folder, so the model sees only what we send. The CLI reports `result`, `total_cost_usd` and
`usage`; `is_error` with `api_error_status` marks a failed call.
"""
from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from .base import LLMCallError, LLMRefusal, LLMResponseError, LLMUnavailable, TextProvider, Usage

log = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-haiku-5-5"
_TRANSIENT_STATUS = frozenset({408, 409, 429, 500, 502, 503, 504, 529})
# How the CLI reports a safety classifier refusal (there is no status code for it).
_REFUSAL = re.compile(r"can't help with this|anthropic\.com/legal/aup", re.IGNORECASE)


def _default_concurrency() -> int:
    try:
        return max(1, int(os.environ.get("PRECHECK_CLI_CONCURRENCY", "4")))
    except ValueError:
        return 4


def _last_json_object(stdout: str) -> dict | None:
    for line in reversed([ln for ln in stdout.splitlines() if ln.strip()]):
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    return None


class ClaudeCLIProvider(TextProvider):
    name = "claude_cli"

    def __init__(self, model: str = DEFAULT_MODEL, *, executable: str | None = None, timeout_s: float = 300.0,
                 max_concurrency: int | None = None, attempts: int = 3, fallback_model: str | None = None) -> None:
        exe = executable or shutil.which("claude")
        if not exe:
            raise LLMUnavailable("the claude CLI is not on PATH")
        self.executable = exe
        self.model = model
        self.timeout_s = timeout_s
        self.attempts = max(1, attempts)
        self.fallback_model = fallback_model
        self._slots = threading.BoundedSemaphore(max_concurrency or _default_concurrency())

    def complete_text(self, system: str, prompt: str, *, max_tokens: int) -> tuple[str, Usage]:
        # The CLI has no max tokens option; the model's own output limit applies.
        with self._slots:
            try:
                return self._with_retries(system, prompt, self.model)
            except LLMRefusal:
                if not self.fallback_model or self.fallback_model == self.model:
                    raise
                log.warning("%s declined the request; asking %s once", self.model, self.fallback_model)
                return self._with_retries(system, prompt, self.fallback_model)

    def _with_retries(self, system: str, prompt: str, model: str) -> tuple[str, Usage]:
        for attempt in range(1, self.attempts + 1):
            try:
                return self._run_once(system, prompt, model)
            except LLMCallError as exc:
                if not exc.transient or attempt == self.attempts:
                    raise
                delay = min(30.0, 2.0 ** attempt)
                log.warning("claude CLI call failed (%s); retry %d in %.0fs", exc, attempt, delay)
                time.sleep(delay)
        raise AssertionError("unreachable")

    def _command(self, system_file: Path, model: str) -> list[str]:
        return [self.executable, "-p", "--model", model, "--output-format", "json", "--max-turns", "1",
                "--tools", "", "--system-prompt-file", str(system_file), "--safe-mode", "--strict-mcp-config",
                "--no-session-persistence"]

    def _run_once(self, system: str, prompt: str, model: str) -> tuple[str, Usage]:
        with tempfile.TemporaryDirectory(prefix="precheck-cli-") as tmp:
            system_file = Path(tmp) / "system.txt"
            system_file.write_text(system, encoding="utf-8")
            # The prompt reaches stdin from a file rather than a pipe: the CLI waits only 3 seconds for piped
            # input, which a heavily loaded machine can miss.
            prompt_file = Path(tmp) / "prompt.txt"
            prompt_file.write_bytes(prompt.encode("utf-8"))
            started = time.monotonic()
            try:
                with prompt_file.open("rb") as stdin:
                    proc = subprocess.run(self._command(system_file, model), stdin=stdin, capture_output=True,
                                          timeout=self.timeout_s, cwd=tmp, check=False)
            except subprocess.TimeoutExpired as exc:
                raise LLMCallError(f"claude CLI timed out after {self.timeout_s:.0f}s", transient=True) from exc
            except OSError as exc:
                raise LLMUnavailable(f"cannot run {self.executable}: {exc}") from exc
        duration_ms = int((time.monotonic() - started) * 1000)
        stdout = proc.stdout.decode("utf-8", errors="replace")
        stderr = proc.stderr.decode("utf-8", errors="replace").strip()
        payload = _last_json_object(stdout)
        if payload is None:
            raise LLMCallError(f"claude CLI exited {proc.returncode} without a JSON result: {stderr[:300]}",
                               transient=proc.returncode != 0)
        if payload.get("is_error") or proc.returncode != 0:
            status = payload.get("api_error_status")
            message = str(payload.get("result") or stderr or "unknown error")
            if _REFUSAL.search(message) or payload.get("stop_reason") == "refusal":
                raise LLMRefusal(f"{model} declined the request: {message.splitlines()[0][:200]}")
            raise LLMCallError(f"claude CLI error (status {status}): {message[:300]}",
                               transient=status in _TRANSIENT_STATUS)
        text = payload.get("result")
        if not isinstance(text, str) or not text.strip():
            raise LLMResponseError("claude CLI returned an empty result")
        usage = payload.get("usage") or {}
        input_tokens = sum(int(usage.get(k) or 0) for k in
                           ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        cost = payload.get("total_cost_usd")
        return text, Usage(provider=self.name, model=model, input_tokens=input_tokens,
                           output_tokens=int(usage.get("output_tokens") or 0),
                           cost_usd=float(cost) if cost is not None else None, duration_ms=duration_ms)
