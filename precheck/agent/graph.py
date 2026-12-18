"""The claim check pipeline as a LangGraph StateGraph (docs/DESIGN.md section 4).

extract -> retrieve -> measure -> judge -> verify -> [judge -> verify, once] -> risk -> assemble

Measurement checks run before any judgment, and a judgment must cite verbatim label text or lose its
standing. Model calls share one budget per piece; a model step that fails (bad output twice, the provider
erroring after retries, or the budget running out) falls back to the rules for that step instead of
failing the run, and says so in the step event. Configuration problems (no provider, a strict replay miss)
are raised.
"""
from __future__ import annotations

import logging
import operator
import os
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime

from ..checks import CATEGORY_HINTS, CheckContext, LabelFacts, run_measurements
from ..checks.anchors import anchor_passages
from ..labels.spl import indication_text
from ..llm import (
    Budget,
    BudgetExhausted,
    LLMCallError,
    LLMProvider,
    LLMResponseError,
    ReplayProvider,
    call_validated,
)
from ..models import Category, Claim, Finding, Label, Measurement, Passage, Piece, Report, RunInfo
from ..paths import data_dir
from ..retrieve import EmbeddingsUnavailable, FastEmbedEmbedder, LabelIndex, embeddings_enabled
from ..retrieve.tokenize import tokenize
from . import prompts
from .extract import build_claims, claims_from_offsets, extract_llm, extract_rules, guess_kind
from .judge import (
    BATCH_SIZE,
    MAX_RELATED,
    ClaimContext,
    Judgment,
    batches,
    build_batch,
    judge_rules,
    make_validator,
)
from .risk import (
    RiskOutput,
    build_prompt,
    in_piece,
    indication_finding,
    indication_statement,
    label_risks,
    mentioned,
    missing_indication_terms,
    risk_findings,
)
from .verify import VerifiedQuote, verify_judgment

log = logging.getLogger(__name__)

PIPELINE_VERSION = "0.1.0"
TOP_K = 5
RETRIEVAL_LINKS = 3        # retrieval only links kept on a finding after the cited ones
REJUDGE_SHARE = 1 / 3      # re-judge a batch once when more than this share of its claims lost a quote
# A claim judged unsupported, or needing a reference outside the label, gets one second look: each of its
# clauses is searched on its own and the claim is judged again with what that finds, so "the label does not
# say this" is not just a retrieval miss.
LOOK_AGAIN = ("needs_other_reference", "unsupported")
Mode = Literal["rules", "llm"]
_RECOVERABLE = (LLMCallError, LLMResponseError, BudgetExhausted)


@dataclass
class RunContext:
    piece: Piece
    label: Label
    mode: Mode
    provider: LLMProvider | None
    budget: Budget
    index: LabelIndex
    facts: LabelFacts
    on_event: Callable[[dict], None] | None = None
    given_claims: list[str] | None = None
    started: float = field(default_factory=time.monotonic)
    started_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat(timespec="seconds"))

    def __post_init__(self) -> None:
        self.passages: dict[str, Passage] = {p.id: p for p in self.label.passages}
        self.titles: dict[str, str] = {s.id: s.title for s in self.label.sections}

    def emit(self, node: str, status: str, detail: str = "") -> None:
        if self.on_event is not None:
            self.on_event({"type": "step", "node": node, "status": status, "detail": detail})


class CheckState(TypedDict, total=False):
    claims: list[Claim]
    dropped: int
    contexts: dict[str, ClaimContext]
    batch_ids: list[list[str]]
    judgments: dict[str, Judgment]
    handles: dict[str, dict[str, str]]
    verified: dict[str, list[VerifiedQuote]]
    failures: dict[int, list[str]]
    rejudge: list[int]
    rejudged: bool
    research: list[str]      # claim ids to look at again in the label
    researched: bool
    piece_checks: bool
    piece_findings: list[Finding]
    report: Report
    steps: Annotated[list[str], operator.add]
    notes: Annotated[list[str], operator.add]


# ---------------------------------------------------------------- nodes

def extract(state: CheckState, runtime: Runtime[RunContext]) -> dict:
    ctx = runtime.context
    ctx.emit("extract", "start")
    notes: list[str] = []
    dropped = 0
    if ctx.given_claims is not None:
        claims, dropped = build_claims(ctx.piece, [(text, guess_kind(text)) for text in ctx.given_claims])
    elif ctx.mode == "llm":
        assert ctx.provider is not None
        try:
            claims, dropped = build_claims(ctx.piece, extract_llm(ctx.piece, ctx.label, ctx.provider, ctx.budget))
        except _RECOVERABLE as exc:
            notes.append(f"extract: model step failed ({exc}); used sentence rules")
            claims = claims_from_offsets(ctx.piece, extract_rules(ctx.piece))
    else:
        claims = claims_from_offsets(ctx.piece, extract_rules(ctx.piece))
    ctx.emit("extract", "done", f"{len(claims)} claims located, {dropped} spans not found in the piece"
             + (f"; {notes[0]}" if notes else ""))
    return {"claims": claims, "dropped": dropped, "steps": ["extract"], "notes": notes}


def retrieve(state: CheckState, runtime: Runtime[RunContext]) -> dict:
    ctx = runtime.context
    ctx.emit("retrieve", "start")
    contexts = {c.id: ClaimContext(claim=c, hits=ctx.index.search_claim(c.text, TOP_K)) for c in state["claims"]}
    ctx.emit("retrieve", "done", f"top {TOP_K} label passages for {len(contexts)} claims")
    return {"contexts": contexts, "steps": ["retrieve"]}


def measure(state: CheckState, runtime: Runtime[RunContext]) -> dict:
    ctx = runtime.context
    ctx.emit("measure", "start")
    flags = 0
    anchored = 0
    for cc in state["contexts"].values():
        retrieved = [h.passage.id for h in cc.hits]
        # Passages that state the claim's own figures or name its trial join the linked passages, so a
        # figure the label does state is never judged as missing because the search ranked it lower.
        anchors = anchor_passages(cc.claim.text, ctx.facts, exclude=retrieved)
        anchored += len(anchors)
        linked = retrieved + anchors
        check_ctx = CheckContext(passages=[ctx.passages[pid].text for pid in linked], passage_ids=linked,
                                 label=ctx.facts)
        cc.measurements = run_measurements(cc.claim.text, check_ctx)
        cc.related = list(dict.fromkeys(anchors + [pid for pid in check_ctx.related if pid not in retrieved]))
        # What a table row or sentence is about (the trial, its population, the safety population) is often
        # said once at the top of its section: those lead paragraphs come along.
        cc.context = ctx.index.lead_passages(list(dict.fromkeys(retrieved + cc.related)))
        flags += sum(m.status == "flag" for m in cc.measurements)
    ctx.emit("measure", "done", f"{flags} measurement flags, {anchored} passages anchored by figures or trial name")
    return {"contexts": state["contexts"], "steps": ["measure"]}


def judge(state: CheckState, runtime: Runtime[RunContext]) -> dict:
    ctx = runtime.context
    claims = state["claims"]
    groups = state.get("batch_ids") or [[cc.claim.id for cc in group]
                                         for group in batches([state["contexts"][c.id] for c in claims])]
    later = bool(state.get("judgments"))   # a re-judge or a second look, not the first pass
    redo = list(state.get("rejudge") or [])
    group_notes = {i: prompts.REJUDGE_NOTE.format(failures="; ".join(state["failures"][i])) for i in redo}
    research = state.get("research") or []
    if research:
        again = [state["contexts"][cid] for cid in research]
        for group in batches(again):   # the claims looked at again are judged in batches of their own
            group_notes[len(groups)] = prompts.LOOK_AGAIN_NOTE
            redo.append(len(groups))
            groups = [*groups, [cc.claim.id for cc in group]]
        ctx.emit("judge", "retry", f"second look in the label for {len(again)} claims judged unsupported or "
                                   f"needing another reference, {sum(len(cc.more) for cc in again)} passages added")
    elif redo:
        ctx.emit("judge", "retry", f"re-judging batch {', '.join(str(i + 1) for i in redo)}")
    else:
        ctx.emit("judge", "start", f"{len(groups)} batches")
    judgments = dict(state.get("judgments") or {})
    handles = dict(state.get("handles") or {})
    notes: list[str] = []
    for i in (redo if later else range(len(groups))):
        group = [state["contexts"][cid] for cid in groups[i]]
        if ctx.mode == "llm":
            assert ctx.provider is not None
            batch = build_batch(ctx.label, ctx.piece, group, ctx.passages, ctx.titles, group_notes.get(i, ""))
            try:
                judged = call_validated(ctx.provider, prompts.JUDGE_SYSTEM, batch.prompt,
                                        schema_hint=prompts.JUDGE_SCHEMA, validate=make_validator(batch),
                                        budget=ctx.budget, max_tokens=12000)
            except _RECOVERABLE as exc:
                notes.append(f"judge batch {i + 1}: {exc}")
                if later:
                    continue  # keep the first judgment; verify already downgraded what it could not confirm
            else:
                judgments.update(judged)
                handles.update({cid: batch.handles for cid in groups[i]})
                continue
        for cc in group:
            judgments[cc.claim.id] = judge_rules(cc)
            handles[cc.claim.id] = {}
    ctx.emit("judge", "done", "; ".join(notes) if notes else f"{len(judgments)} claims judged")
    return {"judgments": judgments, "handles": handles, "batch_ids": groups, "rejudge": [], "research": [],
            "rejudged": bool(redo) or bool(state.get("rejudged")),
            "researched": bool(research) or bool(state.get("researched")), "steps": ["judge"], "notes": notes}


def verify(state: CheckState, runtime: Runtime[RunContext]) -> dict:
    ctx = runtime.context
    ctx.emit("verify", "start")
    verified: dict[str, list[VerifiedQuote]] = {}
    failures: dict[int, list[str]] = {}
    failed_claims: dict[int, int] = {}
    for i, group in enumerate(state["batch_ids"]):
        for cid in group:
            kept, failed = verify_judgment(state["judgments"][cid], state["handles"].get(cid, {}), ctx.passages)
            verified[cid] = kept
            if failed:
                failures.setdefault(i, []).extend(failed)
                failed_claims[i] = failed_claims.get(i, 0) + 1
    # Calls left for re-judging, keeping one for the piece level risk step that comes after.
    room = ctx.budget.remaining() - (1 if state.get("piece_checks", True) else 0)
    rejudge: list[int] = []
    if ctx.mode == "llm" and not state.get("rejudged"):
        rejudge = [i for i, group in enumerate(state["batch_ids"])
                   if failed_claims.get(i, 0) / len(group) > REJUDGE_SHARE][:max(0, room)]
    research: list[str] = []
    if ctx.mode == "llm" and not rejudge and not state.get("researched") and room > 0:
        for cid in dict.fromkeys(cid for group in state["batch_ids"] for cid in group):
            if state["judgments"][cid].verdict not in LOOK_AGAIN:
                continue
            cc = state["contexts"][cid]
            shown = [h.passage.id for h in cc.hits] + cc.related[:MAX_RELATED] + cc.context
            cc.more = [h.passage.id for h in ctx.index.search_clauses(cc.claim.text, exclude=shown)]
            if cc.more:   # a second look only when searching the claim's parts finds something new
                research.append(cid)
        research = research[:room * BATCH_SIZE]
    lost = sum(len(v) for v in failures.values())
    ctx.emit("verify", "done", f"{lost} quotes not verbatim and dropped"
             + (f"; re-judging {len(rejudge)} batch(es)" if rejudge else "")
             + (f"; looking again for {len(research)} claim(s)" if research else ""))
    return {"verified": verified, "failures": failures, "rejudge": rejudge, "research": research,
            "contexts": state["contexts"], "steps": ["verify"]}


def after_verify(state: CheckState) -> str:
    if state.get("rejudge") or state.get("research"):
        return "judge"
    return "risk" if state.get("piece_checks", True) else "assemble"


def risk(state: CheckState, runtime: Runtime[RunContext]) -> dict:
    ctx = runtime.context
    ctx.emit("risk", "start")
    notes: list[str] = []
    risks = label_risks(ctx.label)
    piece_tokens = set(tokenize(ctx.piece.text))
    present = {r.key: mentioned(r, piece_tokens) for r in risks}
    label_indication = indication_text(ctx.label)
    missing = missing_indication_terms(label_indication, indication_statement(ctx.piece))
    message = ""
    prominence = None
    judged_by_model = False
    if ctx.mode == "llm" and (risks or label_indication):
        assert ctx.provider is not None
        try:
            out = call_validated(ctx.provider, prompts.RISK_SYSTEM, build_prompt(ctx.label, ctx.piece, risks),
                                 schema_hint=prompts.RISK_SCHEMA, validate=RiskOutput.model_validate,
                                 budget=ctx.budget, max_tokens=6000)
        except _RECOVERABLE as exc:
            notes.append(f"risk: {exc}; used keyword matching")
        else:
            judged_by_model = True
            for item in out.risks:
                key = item.risk.strip().rstrip(".").upper()
                if key not in present:
                    continue
                if not item.present:
                    present[key] = False
                elif in_piece(ctx.piece, item.piece_quote):
                    present[key] = True
            prominence = out.prominence
            missing = [m.strip() for m in out.indication.missing if m.strip()]
            message = out.indication.message.strip()
    measurements = [Measurement(check="risk_presented", status="pass" if present[r.key] else "flag",
                                detail=f"{r.title}: {'communicated' if present[r.key] else 'not found'} in the piece")
                    for r in risks]
    findings = risk_findings(ctx.label, risks, present, measurements, prominence=prominence,
                             judged_by_model=judged_by_model)
    ind = indication_finding(ctx.label, missing, message)
    if ind is not None:
        findings.append(ind)
    omitted = sum(not v for v in present.values())
    ctx.emit("risk", "done", f"{len(risks)} label risks, {omitted} not communicated"
             + (f"; indication missing {len(missing)} element(s)" if missing else "")
             + (f"; {notes[0]}" if notes else ""))
    return {"piece_findings": findings, "steps": ["risk"], "notes": notes}


def _verdict_and_severity(judgment: Judgment, has_evidence: bool) -> tuple[str, str, str]:
    """Apply the severity rubric within the evidence rules: (verdict, severity, message).

    A supported claim is pass, and becomes unsupported for review when none of its quotes is verbatim
    label text. An overstated or unsupported claim takes the judge's severity (must_fix or review; must_fix
    when the judge gave none, as in rules mode), but never must_fix without verified evidence. Anything
    else is review.
    """
    if judgment.verdict == "supported":
        if has_evidence:
            return "supported", "pass", judgment.message
        return ("unsupported", "review", "Judged supported, but no cited label text could be verified verbatim; "
                                         "treat as unsupported until a reviewer confirms the support.")
    if judgment.verdict in ("overstated", "unsupported"):
        severity = "review" if judgment.severity in ("review", "pass") else "must_fix"
        return judgment.verdict, (severity if has_evidence else "review"), judgment.message
    return judgment.verdict, "review", judgment.message


def _provider_label(ctx: RunContext) -> tuple[str | None, str | None]:
    if ctx.mode == "rules" or ctx.provider is None:
        return None, None
    provider = ctx.provider
    if isinstance(provider, ReplayProvider):
        name = "replay" if ctx.budget.all_cached or provider.inner is None else provider.inner.name
        return name, provider.model
    return provider.name, provider.model


def assemble(state: CheckState, runtime: Runtime[RunContext]) -> dict:
    ctx = runtime.context
    ctx.emit("assemble", "start")
    findings: list[Finding] = []
    for claim in state["claims"]:
        cc = state["contexts"][claim.id]
        judgment = state["judgments"][claim.id]
        kept = state["verified"].get(claim.id, [])
        verdict, severity, message = _verdict_and_severity(judgment, bool(kept))
        scores = {h.passage.id: h.score for h in cc.hits}
        evidence = [ctx.index.link(ctx.passages[v.passage_id], rank=i, score=scores.get(v.passage_id, 0.0),
                                   quote=v.quote) for i, v in enumerate(kept, start=1)]
        cited = {v.passage_id for v in kept}
        extra = [h for h in cc.hits if h.passage.id not in cited][:RETRIEVAL_LINKS]
        evidence += [ctx.index.link(h.passage, rank=len(kept) + k, score=h.score) for k, h in enumerate(extra, 1)]
        categories: list[Category] = [] if verdict == "supported" else list(judgment.categories)
        if verdict not in ("supported", "not_assessed") and not categories:
            categories = list(dict.fromkeys(CATEGORY_HINTS[m.check] for m in cc.measurements  # type: ignore[misc]
                                            if m.status == "flag")) or ["OTHER"]
        findings.append(Finding(id="", claim_id=claim.id, verdict=verdict, categories=categories,
                                severity=severity, message=message.strip(), measurements=cc.measurements,
                                evidence=evidence,
                                suggestion=judgment.suggestion if verdict != "supported" else None))
    findings += state.get("piece_findings") or []
    findings = [f.model_copy(update={"id": f"f{i}"}) for i, f in enumerate(findings, start=1)]
    by_category: dict[str, int] = {}
    for f in findings:
        for code in f.categories:
            by_category[code] = by_category.get(code, 0) + 1
    summary = {"must_fix": sum(f.severity == "must_fix" for f in findings),
               "review": sum(f.severity == "review" for f in findings),
               "pass": sum(f.severity == "pass" for f in findings),
               "by_category": dict(sorted(by_category.items()))}
    provider, model = _provider_label(ctx)
    steps = [*state.get("steps", []), "assemble"]
    run = RunInfo(run_id=uuid.uuid4().hex[:12], pipeline_version=PIPELINE_VERSION, mode=ctx.mode,
                  provider=provider, model=model, started_at=ctx.started_at,
                  duration_ms=int((time.monotonic() - ctx.started) * 1000), llm_calls=ctx.budget.calls,
                  cost_usd=ctx.budget.cost_usd, steps=steps)
    report = Report(run=run, piece_id=ctx.piece.id,
                    label={"setid": ctx.label.setid, "version": ctx.label.version,
                           "effective_date": ctx.label.effective_date, "title": ctx.label.title,
                           "brand": ctx.label.brand},
                    claims=state["claims"], findings=findings, summary=summary)
    ctx.emit("assemble", "done", f"{summary['must_fix']} must fix, {summary['review']} review, "
                                 f"{summary['pass']} pass")
    return {"report": report, "steps": ["assemble"]}


# ---------------------------------------------------------------- graph and entry point

def build_graph() -> StateGraph:
    graph = StateGraph(CheckState, context_schema=RunContext)
    for name, node in (("extract", extract), ("retrieve", retrieve), ("measure", measure), ("judge", judge),
                       ("verify", verify), ("risk", risk), ("assemble", assemble)):
        graph.add_node(name, node)
    graph.add_edge(START, "extract")
    graph.add_edge("extract", "retrieve")
    graph.add_edge("retrieve", "measure")
    graph.add_edge("measure", "judge")
    graph.add_edge("judge", "verify")
    graph.add_conditional_edges("verify", after_verify, {"judge": "judge", "risk": "risk", "assemble": "assemble"})
    graph.add_edge("risk", "assemble")
    graph.add_edge("assemble", END)
    return graph


_APP = build_graph().compile()


def _default_max_calls() -> int:
    try:
        return int(os.environ.get("PRECHECK_MAX_LLM_CALLS", "12"))
    except ValueError:
        return 12


def run_check(piece: Piece, label: Label, *, mode: Mode = "llm", provider: LLMProvider | None = None,
              max_llm_calls: int | None = None, on_event: Callable[[dict], None] | None = None,
              claims: list[str] | None = None, piece_checks: bool = True) -> Report:
    """Check every claim in `piece` against `label` and return the Report.

    `claims`: optional claim texts to check instead of extracting them (each must appear in the piece),
    used for single claim controls. `piece_checks=False` skips the piece level risk and indication step
    (a single claim is not a whole piece). `max_llm_calls` defaults to PRECHECK_MAX_LLM_CALLS or 12.
    """
    if mode not in ("rules", "llm"):
        raise ValueError(f"mode must be 'rules' or 'llm', not {mode!r}")
    if mode == "llm" and provider is None:
        from ..llm import default_provider

        provider = default_provider()
    embedder = None
    if embeddings_enabled():
        try:
            embedder = FastEmbedEmbedder(cache_dir=data_dir() / "raw" / "embeddings")
        except EmbeddingsUnavailable as exc:
            log.warning("embeddings requested but unavailable, using BM25 only: %s", exc)
    ctx = RunContext(piece=piece, label=label, mode=mode, provider=provider,
                     budget=Budget(max_llm_calls if max_llm_calls is not None else _default_max_calls()),
                     index=LabelIndex(label, embedder=embedder), facts=LabelFacts.from_label(label),
                     on_event=on_event, given_claims=claims)
    state = _APP.invoke({"steps": [], "notes": [], "piece_checks": piece_checks}, context=ctx)
    for note in state.get("notes", []):
        log.warning("%s", note)
    return state["report"]
