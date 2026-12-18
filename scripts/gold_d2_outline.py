"""Compact outline of a pinned SPL label, for resolving label_section_ids by hand (part d2).

  python scripts/gold_d2_outline.py <xml_path> [--max-level N] [--grep TEXT] [--text ID]

Prints one line per titled section: indent by level, SPL id, title. --text ID prints the plain
text of one section (whitespace collapsed, first 3000 chars) so a cited passage can be checked.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gold_tools as g  # noqa: E402
from lxml import etree  # noqa: E402


def section_text(xml_path: str, sid: str, limit: int = 3000) -> str:
    root = etree.parse(xml_path).getroot()
    for sec in root.iter("{urn:hl7-org:v3}section"):
        if sec.get("ID") == sid:
            return " ".join("".join(sec.itertext()).split())[:limit]
    return ""


def find_text(xml_path: str, needle: str) -> list[str]:
    """Deepest sections whose text contains the needle (normalized), with a short context."""
    root = etree.parse(xml_path).getroot()
    hits = []
    n = g.norm(needle)
    for sec in root.iter("{urn:hl7-org:v3}section"):
        text = g.norm(" ".join("".join(sec.itertext()).split()))
        if n not in text:
            continue
        child_hit = any(n in g.norm(" ".join("".join(c.itertext()).split()))
                        for c in sec.iterfind("{urn:hl7-org:v3}component/{urn:hl7-org:v3}section"))
        if child_hit:
            continue
        title_el = sec.find("{urn:hl7-org:v3}title")
        title = " ".join("".join(title_el.itertext()).split()) if title_el is not None else ""
        code_el = sec.find("{urn:hl7-org:v3}code")
        i = text.find(n)
        hits.append(f"{sec.get('ID') or '(no ID)'} | {title[:60] or '[' + (code_el.get('displayName') if code_el is not None else '') + ']'} | ...{text[max(0, i - 80):i + len(n) + 80]}...")
    return hits


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("xml_path")
    ap.add_argument("--max-level", type=int, default=2)
    ap.add_argument("--grep")
    ap.add_argument("--text")
    ap.add_argument("--find", action="append", default=[])
    a = ap.parse_args()
    if a.text:
        print(section_text(a.xml_path, a.text))
        return
    if a.find:
        for f in a.find:
            hits = find_text(a.xml_path, f)
            print(f"## {f!r}: {len(hits)} hit(s)")
            for h in hits[:4]:
                print("   " + h)
        return
    for s in g.iter_sections(a.xml_path):
        if s["level"] > a.max_level:
            continue
        title = s["title"] or f"[untitled: {s['code_name']}]"
        if not s["title"] and s["level"] > 1:
            continue
        if a.grep and a.grep.lower() not in title.lower():
            continue
        print(f"{'  ' * (s['level'] - 1)}{s['id']} | {title[:90]}")


if __name__ == "__main__":
    main()
