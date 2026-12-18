"""DailyMed client: find a drug's SPL set, its version history, and the SPL XML of one version.

`resolve_pinned` answers "which label was in force on this date": the latest version whose DailyMed
publication date is on or before `as_of` (the same rule as `scripts/gold_tools.py label`).
"""
from __future__ import annotations

import io
import logging
import re
import zipfile
from dataclasses import dataclass
from datetime import date, datetime
from types import TracebackType

import httpx
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_random_exponential

log = logging.getLogger(__name__)

DAILYMED_URL = "https://dailymed.nlm.nih.gov/dailymed"
USER_AGENT = "opdp-precheck/0.1 (label research client)"
_SETID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
_RETRY_STATUS = frozenset({429, 500, 502, 503, 504})


class DailyMedError(RuntimeError):
    """DailyMed could not answer the question (not found, bad payload, or the service failed)."""


@dataclass(frozen=True)
class SplCandidate:
    setid: str
    title: str
    published_date: str | None
    spl_version: int | None


@dataclass(frozen=True)
class SplVersion:
    version: int
    published_date: date | None


def is_setid(value: str) -> bool:
    return bool(_SETID.match(value.strip()))


def parse_published_date(text: str) -> date | None:
    for fmt in ("%b %d, %Y", "%B %d, %Y", "%Y-%m-%d", "%m/%d/%Y", "%Y%m%d"):
        try:
            return datetime.strptime(text.strip(), fmt).date()
        except ValueError:
            continue
    return None


def zip_url(setid: str, version: int, base_url: str = DAILYMED_URL) -> str:
    return f"{base_url}/getFile.cfm?type=zip&setid={setid}&version={version}"


def _transient(exc: BaseException) -> bool:
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code in _RETRY_STATUS
    return isinstance(exc, httpx.TransportError)


class DailyMedClient:
    """Thin synchronous client over the DailyMed v2 web services, with retries on transient errors."""

    def __init__(self, *, base_url: str = DAILYMED_URL, http: httpx.Client | None = None,
                 timeout: float = 60.0, attempts: int = 4) -> None:
        self.base_url = base_url.rstrip("/")
        self._owns_http = http is None
        self._http = http or httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=timeout,
                                          follow_redirects=True)
        self._get = retry(
            retry=retry_if_exception(_transient),
            wait=wait_random_exponential(multiplier=1, max=20),
            stop=stop_after_attempt(attempts),
            reraise=True,
        )(self._get_once)

    def __enter__(self) -> DailyMedClient:
        return self

    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None,
                 tb: TracebackType | None) -> None:
        self.close()

    def close(self) -> None:
        if self._owns_http:
            self._http.close()

    def _get_once(self, path: str, params: dict | None = None) -> httpx.Response:
        response = self._http.get(f"{self.base_url}{path}", params=params)
        response.raise_for_status()
        return response

    def _json(self, path: str, params: dict | None = None) -> dict:
        try:
            payload = self._get(path, params).json()
        except httpx.HTTPError as exc:
            raise DailyMedError(f"DailyMed request failed: {path}: {exc}") from exc
        except ValueError as exc:
            raise DailyMedError(f"DailyMed returned invalid JSON for {path}") from exc
        if not isinstance(payload, dict):
            raise DailyMedError(f"unexpected DailyMed payload for {path}")
        return payload

    def search(self, drug_name: str) -> list[SplCandidate]:
        """All SPL sets whose drug name matches, across result pages."""
        out: list[SplCandidate] = []
        page = 1
        while True:
            payload = self._json("/services/v2/spls.json",
                                 {"drug_name": drug_name, "pagesize": 100, "page": page})
            rows = payload.get("data") or []
            for row in rows:
                version = row.get("spl_version")
                out.append(SplCandidate(setid=row["setid"], title=row.get("title", ""),
                                        published_date=row.get("published_date"),
                                        spl_version=int(version) if version is not None else None))
            total = int((payload.get("metadata") or {}).get("total_elements") or 0)
            if not rows or len(out) >= total:
                return out
            page += 1

    def history(self, setid: str) -> list[SplVersion]:
        """Every published version of an SPL set with its DailyMed publication date."""
        payload = self._json(f"/services/v2/spls/{setid}/history.json", {"pagesize": 100})
        data = payload.get("data") or {}
        rows = data.get("history", []) if isinstance(data, dict) else data
        versions = []
        for row in rows:
            try:
                versions.append(SplVersion(version=int(row["spl_version"]),
                                           published_date=parse_published_date(row.get("published_date", ""))))
            except (KeyError, TypeError, ValueError):
                log.warning("skipping malformed DailyMed history row for %s: %r", setid, row)
        if not versions:
            raise DailyMedError(f"no version history for setid {setid}")
        return versions

    def download_xml(self, setid: str, version: int) -> bytes:
        """The SPL XML of one version (DailyMed serves it inside a zip with the label images)."""
        try:
            response = self._get("/getFile.cfm", {"type": "zip", "setid": setid, "version": version})
        except httpx.HTTPError as exc:
            raise DailyMedError(f"download failed for {setid} v{version}: {exc}") from exc
        if response.content[:2] != b"PK":
            raise DailyMedError(f"DailyMed did not return a zip for {setid} v{version}")
        with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
            names = [n for n in archive.namelist() if n.lower().endswith(".xml")]
            if not names:
                raise DailyMedError(f"no XML in the DailyMed zip for {setid} v{version}")
            return archive.read(names[0])


def choose_setid(candidates: list[SplCandidate], brand: str, company: str | None = None) -> str:
    """The candidate whose title names the brand (and company), preferring single products to kits."""
    if not candidates:
        raise DailyMedError(f"no DailyMed SPL found for {brand!r}")
    b = brand.lower()
    company_word = company.lower().split(",")[0].split(" ")[0] if company else None

    def score(c: SplCandidate) -> int:
        title = c.title.lower()
        s = 3 if title.startswith(b) or f" {b} " in f" {title} " else 0
        s += 2 if company_word and company_word in title else 0
        s -= 1 if "kit" in title else 0
        return s

    return max(candidates, key=score).setid  # max keeps the first of equal scores, like a stable sort


def pick_version(versions: list[SplVersion], as_of: date) -> SplVersion:
    """The latest version published on or before `as_of`."""
    in_force = [v for v in versions if v.published_date is not None and v.published_date <= as_of]
    if not in_force:
        raise DailyMedError(f"no label version was published on or before {as_of.isoformat()}")
    return max(in_force, key=lambda v: v.version)


def resolve_pinned(brand_or_setid: str, as_of: date, *, company: str | None = None,
                   client: DailyMedClient | None = None) -> tuple[str, int]:
    """(setid, version) of the label in force on `as_of` for a brand name or a known setid."""
    owned = client is None
    client = client or DailyMedClient()
    try:
        setid = brand_or_setid.strip()
        if not is_setid(setid):
            setid = choose_setid(client.search(setid), setid, company)
        return setid, pick_version(client.history(setid), as_of).version
    finally:
        if owned:
            client.close()
