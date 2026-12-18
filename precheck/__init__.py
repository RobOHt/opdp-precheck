"""OPDP Precheck: a pre-MLR claim check for pharma promotional pieces, graded against FDA's own letters.

Public entry points (imported lazily so `import precheck` stays light):

* `run_check(piece, label, *, mode="llm", provider=None, max_llm_calls=None, on_event=None)` -> Report
* `load_label(setid, version)` -> Label, `resolve_pinned(brand_or_setid, as_of)` -> (setid, version)
* `load_piece(path_or_bytes, filename=None, *, ocr="auto")` -> Piece
* `build_payload(report, piece, label, *, piece_doc_version_id, label_doc_version_id)` -> dict
"""
from __future__ import annotations

from typing import Any

__version__ = "0.1.0"

_EXPORTS = {
    "run_check": ("precheck.agent", "run_check"),
    "load_label": ("precheck.labels", "load_label"),
    "resolve_pinned": ("precheck.labels", "resolve_pinned"),
    "load_piece": ("precheck.pieces", "load_piece"),
    "piece_from_text": ("precheck.pieces", "piece_from_text"),
    "build_payload": ("precheck.vault", "build_payload"),
}


def __getattr__(name: str) -> Any:
    if name not in _EXPORTS:
        raise AttributeError(f"module 'precheck' has no attribute {name!r}")
    from importlib import import_module

    module, attr = _EXPORTS[name]
    return getattr(import_module(module), attr)


__all__ = ["__version__", *_EXPORTS]
