"""Shared fixtures. Tests never touch the network or a live model; replay fixtures are committed."""
from __future__ import annotations

import shutil
from pathlib import Path

import pymupdf
import pytest

from precheck.labels.spl import parse_spl
from precheck.models import Label

FIXTURES = Path(__file__).parent / "fixtures"
SETID = "bb6dba23-e7a6-4765-a1e6-b9e277ce0381"
VERSION = 5

# A two page promotional piece in the style of the NIKTIMVO website, with its text layer.
PIECE_PAGES = [
    [
        (72, 60, 18, "A CHANCE TO STAY ONE STEP AHEAD WITH NIKTIMVO"),
        (72, 100, 11, "Niktimvo may offer fast and lasting responses"),
        (72, 140, 11, "75% of people (59 out of 79) experienced a response"),
        (72, 180, 11, "Niktimvo is the FIRST and ONLY treatment that takes a different approach."),
    ],
    [
        (72, 60, 11, "Of the people who responded to treatment, half saw their first"),
        (72, 76, 11, "response in 6 weeks or less"),
        (72, 120, 11, "IMPORTANT SAFETY INFORMATION"),
        (72, 140, 9, "Infusion-related reactions are common with Niktimvo and can be serious."),
        (72, 156, 9, "Niktimvo may harm your unborn baby."),
    ],
]


def make_pdf(pages: list[list[tuple[float, float, float, str]]], path: Path | None = None) -> bytes:
    doc = pymupdf.open()
    for lines in pages:
        page = doc.new_page(width=612, height=792)
        for x, y, size, text in lines:
            page.insert_text((x, y), text, fontsize=size, fontname="helv")
    data = doc.tobytes()
    doc.close()
    if path is not None:
        path.write_bytes(data)
    return data


@pytest.fixture(scope="session")
def label() -> Label:
    return parse_spl(FIXTURES / "spl_trimmed.xml", source_url="fixture://spl_trimmed.xml",
                     published_date="2025-11-18")


@pytest.fixture()
def piece_pdf(tmp_path: Path) -> Path:
    path = tmp_path / "piece.pdf"
    make_pdf(PIECE_PAGES, path)
    return path


@pytest.fixture()
def data_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """An empty data directory with the fixture label's raw XML in place, used as PRECHECK_DATA_DIR."""
    root = tmp_path / "data"
    raw = root / "raw" / "labels" / SETID
    raw.mkdir(parents=True)
    shutil.copy(FIXTURES / "spl_trimmed.xml", raw / f"v{VERSION}.xml")
    monkeypatch.setenv("PRECHECK_DATA_DIR", str(root))
    monkeypatch.setenv("PRECHECK_OFFLINE", "1")
    return root
