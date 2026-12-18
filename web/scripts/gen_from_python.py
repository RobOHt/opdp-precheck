"""Generate web/src/lib/precheck/generated/python.ts from the Python core.

The browser runs a TypeScript port of the tokenizer, BM25, label search, measurement checks, rules mode
extraction and the judge prompt. Everything that is data rather than logic (stopwords, token pattern,
lexicons, number patterns, prompt text, batch sizes) is copied here from the Python modules, so the two
can not drift by hand editing. A golden judge prompt rendered by precheck.agent.judge.build_batch is
included so a test can check the TypeScript prompt builder against Python byte for byte.

Run from the repository root (export_data.py runs it too):
  .venv\\Scripts\\python.exe -I -X utf8 web/scripts/gen_from_python.py
"""
from __future__ import annotations

import hashlib
import inspect
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # import the core without writing __pycache__ outside web/
WEB = Path(__file__).resolve().parents[1]
ROOT = WEB.parent
OUT = WEB / "src" / "lib" / "precheck" / "generated" / "python.ts"
sys.path.insert(0, str(ROOT))

from importlib import import_module  # noqa: E402

# import_module, because packages re-export functions with the same names as their submodules
extract_mod = import_module("precheck.agent.extract")
judge_mod = import_module("precheck.agent.judge")
graph_mod = import_module("precheck.agent.graph")
prompts = import_module("precheck.agent.prompts")
verify_mod = import_module("precheck.agent.verify")
lx = import_module("precheck.checks.lexicons")
anchors_mod = import_module("precheck.checks.anchors")
measures = import_module("precheck.checks.measures")
numbers = import_module("precheck.checks.numbers")
spl = import_module("precheck.labels.spl")
llm_base = import_module("precheck.llm.base")
bm25_mod = import_module("precheck.retrieve.bm25")
fusion = import_module("precheck.retrieve.fusion")
index_mod = import_module("precheck.retrieve.index")
tokenize_mod = import_module("precheck.retrieve.tokenize")

SOURCES = [
    "precheck/retrieve/tokenize.py", "precheck/retrieve/bm25.py", "precheck/retrieve/index.py",
    "precheck/retrieve/fusion.py", "precheck/checks/lexicons.py", "precheck/checks/numbers.py",
    "precheck/checks/measures.py", "precheck/checks/anchors.py", "precheck/agent/prompts.py", "precheck/agent/judge.py",
    "precheck/agent/graph.py",
    "precheck/agent/verify.py", "precheck/agent/extract.py", "precheck/llm/base.py", "precheck/labels/spl.py",
]

_FLAGS = {re.IGNORECASE: "i", re.DOTALL: "s", re.MULTILINE: "m"}


class Unportable(ValueError):
    pass


def js_source(pattern: str) -> str:
    """A Python regular expression as JavaScript RegExp source (refuses what JS cannot express)."""
    out = pattern.replace("(?P<", "(?<")
    out = re.sub(r"\(\?P=(\w+)\)", r"\\k<\1>", out)
    for bad, why in ((r"\Z", "\\Z anchor"), (r"\A", "\\A anchor"), ("(?#", "comment group"), ("(?x", "verbose flag"),
                     ("(?i", "inline flag"), ("(?s", "inline flag"), ("(?m", "inline flag"), ("(?>", "atomic group")):
        if bad in out:
            raise Unportable(f"{why} in pattern {pattern!r}")
    if re.search(r"\{,\d+\}", out):
        raise Unportable(f"{{,n}} quantifier in pattern {pattern!r}")
    return out


def rx(p: re.Pattern[str] | str, flags: str = "i") -> dict:
    if isinstance(p, re.Pattern):
        f = "".join(v for k, v in _FLAGS.items() if p.flags & k)
        return {"source": js_source(p.pattern), "flags": f}
    return {"source": js_source(p), "flags": flags}


def lexicons() -> dict:
    out: dict[str, object] = {}
    for name in dir(lx):
        if not name.isupper():
            continue
        value = getattr(lx, name)
        if isinstance(value, list) and all(isinstance(v, str) for v in value):
            out[name] = [js_source(v) for v in value]  # compiled case-insensitively by compile_all
        elif isinstance(value, re.Pattern):
            out[name] = rx(value)
        elif isinstance(value, dict) and all(isinstance(v, str) for v in value.values()):
            out[name] = {k: js_source(v) for k, v in value.items()}  # used with re.IGNORECASE
        elif isinstance(value, (set, frozenset)):
            out[name] = sorted(value)
    return out


def number_constants() -> dict:
    return {
        "WORD_NUMBERS": numbers.WORD_NUMBERS,
        "FRACTIONS": numbers.FRACTIONS,
        "DAYS": numbers.DAYS,
        "POUND_KG": numbers.POUND_KG,
        "PEOPLE": numbers.PEOPLE,
        "NUM": numbers.NUM,
        "APPROXIMATE": rx(numbers._APPROXIMATE),
        "PATTERNS": [[kind, rx(p)] for kind, p in numbers._PATTERNS],
        "PERCENT_HEADING": rx(numbers._PERCENT_HEADING),
        "TIME_HEADING": rx(numbers._TIME_HEADING),
        "CROSS_REFERENCE": rx(numbers._CROSS_REFERENCE),
    }


def core_contexts(piece, label, claims) -> list:
    """The core's own retrieve and measure nodes (precheck.agent.graph) on these claims, so the golden
    prompt and the real data parity cases follow whatever those steps do now (claim parts, anchors)."""
    from types import SimpleNamespace

    from precheck.checks import LabelFacts
    from precheck.llm.base import Budget
    from precheck.retrieve import LabelIndex

    ctx = graph_mod.RunContext(piece=piece, label=label, mode="rules", provider=None, budget=Budget(max_calls=0),
                               index=LabelIndex(label), facts=LabelFacts.from_label(label))
    runtime = SimpleNamespace(context=ctx)
    state: dict = {"claims": claims}
    state.update(graph_mod.retrieve(state, runtime))
    state.update(graph_mod.measure(state, runtime))
    contexts = [state["contexts"][c.id] for c in claims]
    for cc in contexts:
        _INDEX[id(cc)] = ctx.index
    return contexts


def context_json(cc) -> dict:
    """What the TypeScript port must reproduce for one claim: hits, measurements and related passages."""
    return {"claim_id": cc.claim.id, "hits": [[h.passage.id, h.score, h.rank] for h in cc.hits],
            "measurements": [m.model_dump() for m in cc.measurements], "related": list(cc.related),
            "context": list(getattr(cc, "context", [])),
            "clauses": [h.passage.id for h in cc_clause_search(cc)]}


def cc_clause_search(cc) -> list:
    """The second look's search for this claim (LabelIndex.search_clauses), excluding what the judge was shown,
    so the port of the clause search is checked too."""
    index = _INDEX.get(id(cc))
    if index is None:
        return []
    shown = [h.passage.id for h in cc.hits] + cc.related[:judge_mod.MAX_RELATED] + list(getattr(cc, "context", []))
    return index.search_clauses(cc.claim.text, exclude=shown)


_INDEX: dict[int, object] = {}


def golden_judge_prompt() -> dict:
    """build_batch on a small fixed case, so the TypeScript prompt builder can be checked byte for byte."""
    from precheck.parity import fixture_label
    from precheck.pieces.loader import piece_from_text

    label = fixture_label()
    text = ("DRUGX may offer fast and lasting responses\n75% of people (59 out of 79) experienced a response\n"
            "Of the people who responded to treatment, half saw their first response in 6 weeks or less\n"
            "In the pivotal study of adults and children weighing at least 40 kg, DRUGX delivered responses that "
            "lasted; the median duration of response was 1.9 months. Infusion-related reactions occurred in 18% "
            "of patients who received DRUGX.")
    piece = piece_from_text(text, filename="golden.txt")
    claims = extract_mod.claims_from_offsets(piece, extract_mod.extract_rules(piece))
    contexts = core_contexts(piece, label, claims)
    passages = {p.id: p for p in label.passages}
    titles = {s.id: s.title for s in label.sections}
    batch = judge_mod.build_batch(label, piece, contexts, passages, titles)
    return {
        "piece_text": text,
        "claims": [c.model_dump() for c in claims],
        "contexts": [context_json(c) for c in contexts],
        "handles": batch.handles,
        "prompt": batch.prompt,
        "composed": llm_base.compose_prompt(batch.prompt, prompts.JUDGE_SCHEMA),
    }


def build() -> dict:
    composed = llm_base.compose_prompt("{prompt}", "{schema}")
    before, after = composed.split("{prompt}")
    between, tail = after.split("{schema}")
    return {
        "TOKENIZER": {"STOPWORDS": sorted(tokenize_mod.STOPWORDS), "TOKEN_PATTERN": js_source(tokenize_mod.TOKEN_PATTERN)},
        "BM25": {name: inspect.signature(bm25_mod.BM25.__init__).parameters[name].default for name in ("k1", "b")},
        "RETRIEVAL": {"DEFAULT_KINDS": list(index_mod.DEFAULT_KINDS), "CANDIDATES": index_mod.CANDIDATES, "TOP_K": graph_mod.TOP_K,
                      "RRF_K": fusion.RRF_K, "LONG_CLAIM_WORDS": index_mod.LONG_CLAIM_WORDS, "PART_K": index_mod.PART_K,
                      "CLAIM_LIMIT": index_mod.CLAIM_LIMIT, "PART_BREAK": rx(index_mod._PART_BREAK),
                      "LEAD_PER_SECTION": index_mod.LEAD_PER_SECTION, "LEAD_LIMIT": index_mod.LEAD_LIMIT,
                      "CLAUSE_K": index_mod.CLAUSE_K, "CLAUSE_LIMIT": index_mod.CLAUSE_LIMIT,
                      "CLAUSE_BREAK": rx(index_mod._CLAUSE_BREAK), "WORD": rx(index_mod._WORD)},
        "ANCHORS": {"COMMON": anchors_mod.COMMON, "CAP": anchors_mod.CAP, "MAX_ANCHORS": anchors_mod.MAX_ANCHORS,
                    "STRONG": sorted(anchors_mod.STRONG), "TRIAL": rx(anchors_mod._TRIAL)},
        "SPL": {"INDICATIONS_CODE": spl.INDICATIONS_CODE, "BOXED_WARNING_CODE": spl.BOXED_WARNING_CODE,
                "WARNINGS_PRECAUTIONS_CODE": spl.WARNINGS_PRECAUTIONS_CODE,
                "CLINICAL_STUDIES_CODE": spl.CLINICAL_STUDIES_CODE},
        "LEXICONS": lexicons(),
        "NUMBERS": number_constants(),
        "MEASURES": {"MAX_DETAIL": measures.MAX_DETAIL, "SENTENCE": rx(measures._SENTENCE),
                     "CHECK_ORDER": [c.__name__ for c in measures.CHECKS], "CATEGORY_HINTS": measures.CATEGORY_HINTS},
        "PROMPTS": {"JUDGE_SYSTEM": prompts.JUDGE_SYSTEM, "JUDGE_PROMPT": prompts.JUDGE_PROMPT,
                    "JUDGE_SCHEMA": prompts.JUDGE_SCHEMA, "REJUDGE_NOTE": prompts.REJUDGE_NOTE,
                    "LOOK_AGAIN_NOTE": prompts.LOOK_AGAIN_NOTE,
                    "COMPOSE": {"before": before, "between": between, "after": tail}},
        "JUDGE": {"BATCH_SIZE": judge_mod.BATCH_SIZE, "MAX_RELATED": judge_mod.MAX_RELATED,
                  "PASSAGE_DISPLAY_CHARS": judge_mod.PASSAGE_DISPLAY_CHARS, "CONTEXT_CHARS": judge_mod.CONTEXT_CHARS,
                  "MIN_QUOTE_CHARS": verify_mod.MIN_QUOTE_CHARS, "RETRIEVAL_LINKS": graph_mod.RETRIEVAL_LINKS,
                  "REJUDGE_SHARE": graph_mod.REJUDGE_SHARE, "LOOK_AGAIN": list(graph_mod.LOOK_AGAIN)},
        "EXTRACT": {"BOILERPLATE": rx(extract_mod._BOILERPLATE), "ISI_HEADING": rx(extract_mod._ISI_HEADING),
                    "CUES": rx(extract_mod._CUES), "OPEN_ENDING": rx(extract_mod._OPEN_ENDING)},
        "GOLDEN_JUDGE_PROMPT": golden_judge_prompt(),
    }


def main() -> int:
    data = build()
    hashes = {src: hashlib.sha256((ROOT / src).read_bytes()).hexdigest()[:12] for src in SOURCES}
    lines = [
        "// GENERATED by web/scripts/gen_from_python.py from the Python core. Do not edit by hand:",
        "// change the Python module and run the script (web/scripts/export_data.py runs it too).",
        "/* eslint-disable */",
        "",
        f"export const SOURCES = {json.dumps(hashes, indent=2)} as const;",
        "",
    ]
    for name, value in data.items():
        lines.append(f"export const {name} = {json.dumps(value, indent=2, ensure_ascii=False)} as const;")
        lines.append("")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(lines)
    if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
        OUT.write_text(text, encoding="utf-8")
        print(f"wrote {OUT.relative_to(ROOT)}")
    else:
        print(f"{OUT.relative_to(ROOT)} is up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
