"""Evaluation against FDA enforcement letters: gold loader, claim matcher, metrics and runner."""
from .gold import GoldError, GoldSet, load_gold
from .match import in_order_share, match_record, normalize_tokens, omission_matches, token_f1
from .metrics import CaseResult, ExhibitResult, grade_case, summarize
from .runner import run_eval

__all__ = [
    "CaseResult", "ExhibitResult", "GoldError", "GoldSet", "grade_case", "in_order_share", "load_gold",
    "match_record", "normalize_tokens", "omission_matches", "run_eval", "summarize", "token_f1",
]
