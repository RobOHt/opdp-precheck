"""Load a pinned label version, parsing and caching it on first use.

Lookup order for `load_label(setid, version)`:

1. `data/labels/<setid>/v<version>.json`, the parsed Label (committed to the repository).
2. `data/raw/labels/<setid>/v<version>.xml`, the SPL XML (downloaded by `scripts/gold_tools.py label`
   or by an earlier call), parsed and written to (1).
3. DailyMed, unless offline: the XML is downloaded to (2), then parsed and cached.

The DailyMed publication date of the version is looked up once when the label is first parsed; when
offline or DailyMed is unreachable it is left empty rather than failing the load.
"""
from __future__ import annotations

import logging
import os
import threading
from pathlib import Path

from ..models import Label
from ..paths import data_dir
from .dailymed import DailyMedClient, DailyMedError, zip_url
from .spl import parse_spl

log = logging.getLogger(__name__)


class LabelNotAvailable(LookupError):
    """The label version is not cached locally and could not be fetched."""


def cached_label_path(setid: str, version: int, root: Path | None = None) -> Path:
    return (root or data_dir()) / "labels" / setid / f"v{version}.json"


def raw_xml_path(setid: str, version: int, root: Path | None = None) -> Path:
    return (root or data_dir()) / "raw" / "labels" / setid / f"v{version}.xml"


def _offline_default() -> bool:
    return os.environ.get("PRECHECK_OFFLINE", "").strip().lower() in ("1", "true", "yes")


def _write_atomic(path: Path, text: str) -> None:
    """Write via a temporary file unique to this process and thread, so parallel loads of one label
    never write the same temporary file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def load_label(setid: str, version: int, *, root: Path | None = None, client: DailyMedClient | None = None,
               offline: bool | None = None, refresh: bool = False) -> Label:
    """The parsed Label for one SPL version. `refresh` re-parses the XML even when a cache exists."""
    offline = _offline_default() if offline is None else offline
    cache = cached_label_path(setid, version, root)
    if cache.exists() and not refresh:
        return Label.model_validate_json(cache.read_text(encoding="utf-8"))

    xml_path = raw_xml_path(setid, version, root)
    owned = client is None and not offline
    client = client if client is not None or offline else DailyMedClient()
    try:
        if xml_path.exists():
            xml = xml_path.read_bytes()
        elif offline or client is None:
            raise LabelNotAvailable(f"{setid} v{version} is not cached and offline mode is on")
        else:
            try:
                xml = client.download_xml(setid, version)
            except DailyMedError as exc:
                raise LabelNotAvailable(
                    f"could not fetch {setid} v{version} from DailyMed ({exc}). Archived SPL sets cannot be "
                    f"downloaded through getFile; place the SPL XML at {xml_path} and retry.") from exc
            xml_path.parent.mkdir(parents=True, exist_ok=True)
            xml_path.write_bytes(xml)
        published = None
        if not offline and client is not None:
            try:
                match = [v for v in client.history(setid) if v.version == version]
                if match and match[0].published_date:
                    published = match[0].published_date.isoformat()
            except DailyMedError as exc:
                log.warning("published date unavailable for %s v%s: %s", setid, version, exc)
    finally:
        if owned and client is not None:
            client.close()

    label = parse_spl(xml, source_url=zip_url(setid, version), published_date=published)
    if label.setid != setid or label.version != version:
        raise LabelNotAvailable(
            f"{xml_path} holds {label.setid} v{label.version}, not the requested {setid} v{version}")
    _write_atomic(cache, label.model_dump_json())
    return label
