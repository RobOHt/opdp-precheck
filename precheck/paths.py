"""Where the library reads and writes data.

Everything lives under one data directory: the repository's `data/` by default, or the directory named
by the `PRECHECK_DATA_DIR` environment variable (the service points it at a volume).
"""
from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def data_dir() -> Path:
    override = os.environ.get("PRECHECK_DATA_DIR")
    return Path(override) if override else REPO_ROOT / "data"


def relative_to_repo(path: Path) -> str:
    """Repository relative POSIX path when `path` is inside the repository, else the absolute path."""
    resolved = path.resolve()
    try:
        return resolved.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return resolved.as_posix()
