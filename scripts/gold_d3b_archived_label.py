"""Pin a label version from DailyMed's archive when the setid is no longer active (part d3b).

The shared label tool (scripts/gold_tools.py label) downloads versions with getFile.cfm, which answers
"SET ID not found" for SPL sets that DailyMed has archived (for example PLUVICTO before Novartis moved it
to a new setid in January 2026). DailyMed still serves those versions as zips from getArchivalFile.cfm.

This helper writes the XML to the same place and prints the same JSON keys as the label tool:

  python scripts/gold_d3b_archived_label.py <archive_id> <expected_setid> <expected_version> <published_date YYYY-MM-DD>

It refuses to write if the XML's setId or versionNumber differ from what was expected.
"""
from __future__ import annotations

import io
import json
import sys
import zipfile
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gold_tools as g  # noqa: E402


def main(archive_id: str, setid: str, version: int, published: str) -> None:
    url = f"{g.DM}/getArchivalFile.cfm?archive_id={archive_id}"
    r = g.get(url)
    if r.content[:2] != b"PK":
        raise SystemExit(json.dumps({"error": "archive download is not a zip", "url": url, "head": r.text[:200]}))
    z = zipfile.ZipFile(io.BytesIO(r.content))
    xml_names = [n for n in z.namelist() if n.lower().endswith(".xml")]
    if not xml_names:
        raise SystemExit(json.dumps({"error": "no xml in zip", "names": z.namelist()}))
    data = z.read(xml_names[0])
    root = etree.fromstring(data)
    got_setid = root.find("v3:setId", g.NS).get("root")
    got_version = int(root.find("v3:versionNumber", g.NS).get("value"))
    if got_setid != setid or got_version != version:
        raise SystemExit(json.dumps({"error": "archive does not match", "setid": got_setid, "version": got_version}))
    dest = g.RAW_LABELS / setid / f"v{version}.xml"
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    eff = root.find("v3:effectiveTime", g.NS)
    title_el = root.find("v3:title", g.NS)
    title = " ".join("".join(title_el.itertext()).split()) if title_el is not None else ""
    print(json.dumps({
        "setid": setid, "version": version, "published_date": published,
        "effective_date": eff.get("value")[:8] if eff is not None else None, "title": title[:300],
        "path": str(dest.relative_to(g.ROOT)).replace("\\", "/"), "source_url": url,
    }, indent=1))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) != 4:
        raise SystemExit(__doc__)
    main(a[0], a[1], int(a[2]), a[3])
