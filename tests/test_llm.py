import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest
from pydantic import BaseModel

from precheck.llm import (
    Budget,
    BudgetExhausted,
    ClaudeCLIProvider,
    LLMCallError,
    LLMRefusal,
    LLMResponseError,
    NullProvider,
    ReplayMiss,
    ReplayProvider,
    TextProvider,
    Usage,
    call_validated,
    parse_json_text,
)
from precheck.llm.anthropic_api import AnthropicProvider, estimate_cost


class Scripted(TextProvider):
    """Returns the queued replies in order and records the prompts it was sent."""

    name = "scripted"
    model = "test-model"

    def __init__(self, replies):
        self.replies = list(replies)
        self.prompts = []

    def complete_text(self, system, prompt, *, max_tokens):
        self.prompts.append(prompt)
        return self.replies.pop(0), Usage(self.name, self.model, 10, 5, 0.001, 3)


class City(BaseModel):
    city: str


def test_parse_json_text_tolerates_fences_and_prose():
    assert parse_json_text('Here you go:\n```json\n{"a": [1, 2]}\n```') == {"a": [1, 2]}
    assert parse_json_text('The answer is [{"x": 1}] as requested.') == [{"x": 1}]
    assert parse_json_text('{"broken": } then {"ok": true}') == {"ok": True}
    with pytest.raises(LLMResponseError):
        parse_json_text("no json here")


def test_call_validated_retries_once_with_the_error_appended():
    provider = Scripted(['{"town": "Paris"}', '{"city": "Paris"}'])
    budget = Budget(5)
    result = call_validated(provider, "sys", "Where?", schema_hint="{}", validate=City.model_validate, budget=budget)
    assert result.city == "Paris" and budget.calls == 2
    assert "could not be used" in provider.prompts[1] and "city" in provider.prompts[1]


def test_call_validated_gives_up_after_the_retry():
    provider = Scripted(["nothing", "still nothing"])
    with pytest.raises(LLMResponseError, match="after one retry"):
        call_validated(provider, "sys", "p", schema_hint="{}", validate=City.model_validate, budget=Budget(5))


def test_budget_caps_calls_and_sums_cost():
    budget = Budget(1)
    call_validated(Scripted(['{"city": "Oslo"}']), "s", "p", schema_hint="{}", validate=City.model_validate,
                   budget=budget)
    with pytest.raises(BudgetExhausted):
        budget.take()
    assert budget.cost_usd == 0.001 and not budget.all_cached


def test_replay_records_then_replays_and_strict_misses(tmp_path):
    live = Scripted(['{"city": "Rome"}'])
    recorder = ReplayProvider(live, tmp_path)
    data, usage = recorder.complete_json("sys", "prompt", schema_hint="{}")
    assert data == {"city": "Rome"} and not usage.cached
    replay = ReplayProvider(None, tmp_path, model="test-model", family="anthropic")
    data, usage = replay.complete_json("sys", "prompt", schema_hint="{}")
    assert data == {"city": "Rome"} and usage.cached and usage.cost_usd == 0.001
    with pytest.raises(ReplayMiss):
        replay.complete_json("sys", "another prompt", schema_hint="{}")
    record = json.loads(next(tmp_path.rglob("*.json")).read_text(encoding="utf-8"))
    assert "prompt" not in record and record["prompt_chars"] > 0


def test_null_provider_refuses():
    with pytest.raises(Exception, match="rules mode"):
        NullProvider().complete_json("s", "p", schema_hint="{}")


def _completed(stdout: dict | str, returncode: int = 0) -> subprocess.CompletedProcess:
    text = stdout if isinstance(stdout, str) else json.dumps(stdout)
    return subprocess.CompletedProcess(args=[], returncode=returncode, stdout=text.encode("utf-8"), stderr=b"")


def test_claude_cli_provider_parses_result_usage_and_cost(monkeypatch):
    seen = {}

    def fake_run(cmd, *, stdin, capture_output, timeout, cwd, check):
        seen["cmd"], seen["input"] = cmd, stdin.read().decode("utf-8")
        seen["system"] = Path(cmd[cmd.index("--system-prompt-file") + 1]).read_text(encoding="utf-8")
        return _completed({"type": "result", "is_error": False, "result": '{"ok": true}', "total_cost_usd": 0.0004,
                           "usage": {"input_tokens": 3, "cache_creation_input_tokens": 900, "output_tokens": 12}})

    monkeypatch.setattr(subprocess, "run", fake_run)
    provider = ClaudeCLIProvider(executable="claude")
    text, usage = provider.complete_text("Système ≥", "Prompt with ≥ and ™", max_tokens=100)
    assert text == '{"ok": true}' and usage.input_tokens == 903 and usage.cost_usd == 0.0004
    assert seen["system"] == "Système ≥" and seen["input"] == "Prompt with ≥ and ™"
    assert seen["cmd"][seen["cmd"].index("--tools") + 1] == "" and "--safe-mode" in seen["cmd"]


def test_claude_cli_provider_retries_overload_but_not_bad_requests(monkeypatch):
    replies = [_completed({"is_error": True, "api_error_status": 529, "result": "Overloaded"}, 1),
               _completed({"is_error": False, "result": "fine", "usage": {}})]
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: replies.pop(0))
    monkeypatch.setattr("precheck.llm.claude_cli.time.sleep", lambda s: None)
    assert ClaudeCLIProvider(executable="claude").complete_text("s", "p", max_tokens=1)[0] == "fine"

    monkeypatch.setattr(subprocess, "run", lambda *a, **k: _completed(
        {"is_error": True, "api_error_status": 404, "result": "There's an issue with the selected model"}, 1))
    with pytest.raises(LLMCallError) as info:
        ClaudeCLIProvider(executable="claude").complete_text("s", "p", max_tokens=1)
    assert not info.value.transient and "404" in str(info.value)


def test_claude_cli_provider_reports_timeouts(monkeypatch):
    def slow(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="claude", timeout=1)

    monkeypatch.setattr(subprocess, "run", slow)
    monkeypatch.setattr("precheck.llm.claude_cli.time.sleep", lambda s: None)
    with pytest.raises(LLMCallError, match="timed out"):
        ClaudeCLIProvider(executable="claude", attempts=2, timeout_s=1).complete_text("s", "p", max_tokens=1)


def test_anthropic_provider_reads_text_blocks_and_prices_usage():
    message = SimpleNamespace(
        stop_reason="end_turn",
        content=[SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text='{"a": 1}')],
        usage=SimpleNamespace(input_tokens=1000, output_tokens=200, cache_creation_input_tokens=0,
                              cache_read_input_tokens=0))
    client = SimpleNamespace(messages=SimpleNamespace(create=lambda **kwargs: message))
    data, usage = AnthropicProvider("claude-haiku-5-5", client=client).complete_json("s", "p", schema_hint="{}")
    assert data == {"a": 1} and usage.cost_usd == estimate_cost("claude-haiku-5-5", 1000, 200) == 0.0002
    message.stop_reason = "max_tokens"
    with pytest.raises(LLMResponseError, match="cut off"):
        AnthropicProvider("claude-haiku-5-5", client=client).complete_text("s", "p", max_tokens=10)


def test_claude_cli_provider_asks_the_fallback_model_after_a_refusal(monkeypatch):
    models = []

    def fake_run(cmd, **kwargs):
        model = cmd[cmd.index("--model") + 1]
        models.append(model)
        if model == "claude-haiku-5-5":
            return _completed({"is_error": True, "api_error_status": None,
                               "result": "API Error: Haiku 5.5 can't help with this.\n\nLearn more: "
                                         "https://www.anthropic.com/legal/aup"}, 1)
        return _completed({"is_error": False, "result": "answer", "usage": {"output_tokens": 3}})

    monkeypatch.setattr(subprocess, "run", fake_run)
    text, usage = ClaudeCLIProvider(executable="claude", fallback_model="claude-sonnet-5-5").complete_text(
        "s", "p", max_tokens=1)
    assert text == "answer" and usage.model == "claude-sonnet-5-5"
    assert models == ["claude-haiku-5-5", "claude-sonnet-5-5"]  # a refusal is not retried on the same model
    with pytest.raises(LLMRefusal):
        ClaudeCLIProvider(executable="claude").complete_text("s", "p", max_tokens=1)
