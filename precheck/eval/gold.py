"""Load the gold set: letters, records and controls from data/gold.

Sources, all optional, merged by id: the merged files `data/gold/{letters,records,controls}.jsonl` and the
per contributor parts `data/gold/parts/*.{letters,records,controls}.jsonl`. When the same id appears in
more than one place with different content, the merged file wins (it is the reviewed copy) and the
conflict is reported. Every line is validated against the models in docs/DESIGN.md section 3.4.
"""
from __future__ import annotations

import json
import logging
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import BaseModel, ValidationError

from ..models import Control, GoldLetter, GoldRecord
from ..paths import data_dir

log = logging.getLogger(__name__)


class GoldError(ValueError):
    """The gold files have invalid lines."""


@dataclass
class GoldSet:
    letters: dict[str, GoldLetter]
    records: list[GoldRecord]
    controls: list[Control]
    conflicts: list[str] = field(default_factory=list)

    def records_for(self, letter_id: str) -> list[GoldRecord]:
        return [r for r in self.records if r.letter_id == letter_id]


def _lines(path: Path) -> Iterator[tuple[int, str]]:
    with path.open(encoding="utf-8") as handle:
        for number, line in enumerate(handle, start=1):
            if line.strip():
                yield number, line


def _load_kind[M: BaseModel](gold_dir: Path, kind: str, model: type[M], key: str, errors: list[str],
               conflicts: list[str]) -> dict[str, M]:
    merged = gold_dir / f"{kind}.jsonl"
    parts = sorted((gold_dir / "parts").glob(f"*.{kind}.jsonl")) if (gold_dir / "parts").is_dir() else []
    out: dict[str, M] = {}
    origin: dict[str, Path] = {}
    for path in ([merged] if merged.exists() else []) + parts:
        for number, line in _lines(path):
            try:
                item = model.model_validate(json.loads(line))
            except (json.JSONDecodeError, ValidationError) as exc:
                errors.append(f"{path.name}:{number}: {str(exc).splitlines()[0]}")
                continue
            item_id = getattr(item, key)
            if item_id in out:
                if out[item_id] != item:
                    kept = origin[item_id].name
                    conflicts.append(f"{item_id}: {kept} and {path.name} differ; kept {kept}")
                continue
            out[item_id] = item
            origin[item_id] = path
    return out


def load_gold(root: Path | None = None, *, strict: bool = True) -> GoldSet:
    """The merged gold set. `strict` raises GoldError on invalid lines; otherwise they are logged and skipped."""
    gold_dir = (root or data_dir()) / "gold"
    errors: list[str] = []
    conflicts: list[str] = []
    letters = _load_kind(gold_dir, "letters", GoldLetter, "letter_id", errors, conflicts)
    records = _load_kind(gold_dir, "records", GoldRecord, "record_id", errors, conflicts)
    controls = _load_kind(gold_dir, "controls", Control, "control_id", errors, conflicts)
    orphans = [r for r in records.values() if r.letter_id not in letters]
    if orphans:
        errors.append(f"{len(orphans)} records name letters that are not in the gold set, e.g. {orphans[0].record_id}")
    if errors and strict:
        raise GoldError("invalid gold data:\n" + "\n".join(errors[:20]))
    for message in errors + conflicts:
        log.warning("%s", message)
    return GoldSet(letters=letters, records=[r for r in records.values() if r.letter_id in letters],
                   controls=list(controls.values()), conflicts=conflicts)
