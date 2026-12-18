import io
import zipfile
from datetime import date

import httpx
import pytest
import respx
from conftest import FIXTURES, SETID, VERSION

from precheck.labels import DailyMedClient, DailyMedError, LabelNotAvailable, load_label, resolve_pinned
from precheck.labels.dailymed import DAILYMED_URL, SplCandidate, SplVersion, choose_setid, pick_version

HISTORY = {"data": {"history": [
    {"spl_version": "9", "published_date": "Sep 28, 2026"},
    {"spl_version": "6", "published_date": "Jul 08, 2026"},
    {"spl_version": "5", "published_date": "Nov 18, 2025"},
    {"spl_version": "1", "published_date": "Aug 14, 2024"},
]}}


def _zip_with(xml: bytes) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("label.xml", xml)
        archive.writestr("image.jpg", b"jpeg")
    return buffer.getvalue()


def test_pick_version_takes_the_latest_published_on_or_before_the_date():
    versions = [SplVersion(9, date(2026, 9, 28)), SplVersion(5, date(2025, 11, 18)), SplVersion(6, date(2026, 7, 8))]
    assert pick_version(versions, date(2026, 4, 22)).version == 5
    assert pick_version(versions, date(2026, 7, 8)).version == 6
    with pytest.raises(DailyMedError):
        pick_version(versions, date(2020, 1, 1))


def test_choose_setid_prefers_the_brand_title_and_penalizes_kits():
    candidates = [SplCandidate("kit", "XCOPRI TITRATION PACK KIT", None, 1),
                  SplCandidate("other", "CENOBAMATE TABLET", None, 1),
                  SplCandidate("main", "XCOPRI (CENOBAMATE) TABLET [SK LIFE SCIENCE]", None, 1)]
    assert choose_setid(candidates, "XCOPRI") == "main"
    with pytest.raises(DailyMedError):
        choose_setid([], "XCOPRI")


@respx.mock
def test_resolve_pinned_by_brand():
    respx.get(f"{DAILYMED_URL}/services/v2/spls.json").mock(return_value=httpx.Response(200, json={
        "data": [{"setid": SETID, "title": "NIKTIMVO (AXATILIMAB-CSFR) INJECTION [INCYTE]", "spl_version": 9}],
        "metadata": {"total_elements": 1}}))
    respx.get(f"{DAILYMED_URL}/services/v2/spls/{SETID}/history.json").mock(
        return_value=httpx.Response(200, json=HISTORY))
    assert resolve_pinned("NIKTIMVO", date(2026, 4, 22)) == (SETID, 5)


@respx.mock
def test_client_retries_transient_errors_then_succeeds():
    route = respx.get(f"{DAILYMED_URL}/services/v2/spls/{SETID}/history.json").mock(
        side_effect=[httpx.Response(503), httpx.Response(200, json=HISTORY)])
    with DailyMedClient(attempts=3) as client:
        client._get.retry.wait = lambda retry_state: 0  # no sleeping in tests
        assert [v.version for v in client.history(SETID)] == [9, 6, 5, 1]
    assert route.call_count == 2


@respx.mock
def test_load_label_downloads_parses_and_caches(data_root):
    xml_path = data_root / "raw" / "labels" / SETID / f"v{VERSION}.xml"
    xml = xml_path.read_bytes()
    xml_path.unlink()
    respx.get(f"{DAILYMED_URL}/getFile.cfm").mock(return_value=httpx.Response(200, content=_zip_with(xml)))
    respx.get(f"{DAILYMED_URL}/services/v2/spls/{SETID}/history.json").mock(
        return_value=httpx.Response(200, json=HISTORY))
    label = load_label(SETID, VERSION, offline=False)
    assert label.published_date == "2025-11-18" and label.source_url.endswith(f"setid={SETID}&version=5")
    assert xml_path.exists() and (data_root / "labels" / SETID / "v5.json").exists()
    respx.reset()  # a second load must come from the cache, with no request at all
    assert load_label(SETID, VERSION, offline=False) == label


def test_load_label_offline_uses_raw_xml_and_reports_missing_versions(data_root):
    label = load_label(SETID, VERSION)
    assert label.published_date is None and len(label.passages) > 10
    with pytest.raises(LabelNotAvailable):
        load_label(SETID, 99)


def test_load_label_rejects_xml_for_a_different_version(data_root):
    (data_root / "raw" / "labels" / SETID / "v7.xml").write_bytes((FIXTURES / "spl_trimmed.xml").read_bytes())
    with pytest.raises(LabelNotAvailable, match="not the requested"):
        load_label(SETID, 7)
