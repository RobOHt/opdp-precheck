"""Parse FDA Structured Product Labeling (SPL) XML into a `Label`.

What becomes a passage:

* `<paragraph>`: one passage per paragraph; a blank line inside a paragraph (two `<br/>` in a row)
  starts a new passage, because SPL authors use it as a paragraph break.
* `<list>`: one passage per `<item>`; nested lists give their own items.
* `<table>`: one `table_row` passage per body row, carrying its context as
  `caption | row group | row label | column header: value | ...`. A row whose cells are stacked with
  `<br/>` (a common SPL shortcut, for example an efficacy table whose single row lists
  ORR / CR / PR on separate lines) is split into one passage per line when every filled cell has the
  same number of lines. Small tables (at most `MAX_TABLE_ROWS` rows) also get one `table` passage with
  every row, so a reader sees the whole table at once.
* `<excerpt><highlight>`: the Highlights of Prescribing Information, kind `highlights`.
* Footnotes are lifted out of the running text and emitted as passages after the block that holds them.

Sections that are not prescribing content are skipped (listing data, package labels, the recent major
changes log), but they still count toward the synthesized `sec-<n>` ids so the ids match
`scripts/gold_tools.py sections`, which the gold set uses.
"""
from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from lxml import etree

from ..models import Label, Passage, Section
from ..text import normalize_ws

NS = "urn:hl7-org:v3"

SKIP_SECTION_CODES = frozenset({
    "48780-1",  # SPL listing data elements (product data)
    "51945-4",  # package label, principal display panel
    "43683-2",  # recent major changes (a change log, not label content)
})
FALLBACK_TITLES = {
    "34066-1": "BOXED WARNING",
    "42231-1": "MEDICATION GUIDE",
    "42230-3": "PATIENT INFORMATION",
    "59845-8": "INSTRUCTIONS FOR USE",
}
BOXED_WARNING_CODE = "34066-1"
INDICATIONS_CODE = "34067-9"
WARNINGS_PRECAUTIONS_CODE = "43685-7"
CLINICAL_STUDIES_CODE = "34092-7"
UNCLASSIFIED_CODE = "42229-5"
MAX_TABLE_ROWS = 15

_NUMBER = re.compile(r"^\s*(\d+(?:\s?\.\s?\d+)*)\.?\s+\S")
# Private use characters mark structure while text is gathered: a <br/>, and a block boundary (paragraph,
# list item, table row). Raw newlines in the XML are only source formatting and become spaces.
BR = chr(0xE000)
BLOCK = chr(0xE001)
_PARA_BREAK = re.compile(BR + r"\s*" + BR)          # two <br/> in a row: a new paragraph
_LINE_BREAK = re.compile(f"[{BR}{BLOCK}]")
_FOOTNOTE_MARK = re.compile(r"^[*\u2020\u2021\u00a7\u00b6#a-zA-Z0-9,]{1,3}$")
_UNIT_BEFORE = re.compile(r"(?:^|[^A-Za-z])(?:m|cm|mm|km|dm|in|ft)$")   # "1.73 m", "mg/m", "cm" before a power
_HIGHLIGHTS_BOILERPLATE = re.compile(
    r"These highlights do not include all the information needed to use .*? safely and effectively\.\s*"
    r"(?:See full prescribing information for .*?\.)?", re.IGNORECASE)
LAYOUT_GROUP_CHARS = 100   # a lone full width cell longer than this is content, not a row group heading


class SPLParseError(ValueError):
    """The document is not a usable SPL prescription drug label."""


def _q(tag: str) -> str:
    return f"{{{NS}}}{tag}"


def _local(el: etree._Element) -> str:
    tag = el.tag
    return tag.split("}", 1)[1] if isinstance(tag, str) and "}" in tag else str(tag)


def _clean(text: str) -> str:
    return normalize_ws(_LINE_BREAK.sub(" ", text))


def _flat(text: str) -> str:
    """Raw XML text with its source line breaks turned into spaces."""
    return text.replace("\r", " ").replace("\n", " ")


def _itertext(el: etree._Element | None) -> str:
    return normalize_ws("".join(el.itertext())) if el is not None else ""


# ---------------------------------------------------------------- inline text

@dataclass
class _Inline:
    """Text of an element with `<br/>` and block boundaries marked (BR, BLOCK), footnotes set aside."""

    parts: list[str] = field(default_factory=list)
    footnotes: list[str] = field(default_factory=list)

    def text(self) -> str:
        return "".join(self.parts)

    def _last_char(self) -> str:
        for part in reversed(self.parts):
            if part:
                return part[-1]
        return ""

    def add(self, el: etree._Element) -> None:
        tag = _local(el)
        if tag == "footnote":
            note = _Inline()
            note.add_children(el)
            text = _clean(note.text())
            if text:
                self.footnotes.append(text)
            self.footnotes.extend(note.footnotes)
            return
        if tag in ("footnoteRef", "renderMultiMedia", "observationMedia", "caption"):
            return
        if tag == "br":
            self.parts.append(BR)
            return
        if tag == "sup":
            sup = _clean("".join(el.itertext()))
            if not sup:
                return
            if self._last_char().isdigit() and re.fullmatch(r"-?\d+", sup):
                self.parts.append("^" + sup)  # exponent, e.g. 10^9/L
            elif sup.isdigit() and _UNIT_BEFORE.search(self.text().rstrip()):
                self.parts.append(sup)        # unit power, e.g. 1.73 m2, mg/m2
            elif not _FOOTNOTE_MARK.fullmatch(sup):
                self.parts.append(sup)
            return  # anything else is a footnote marker
        block = tag in ("paragraph", "item", "list", "table", "tr")
        if block:
            self.parts.append(BLOCK)
        self.add_children(el)
        if block:
            self.parts.append(BLOCK)
        elif tag in ("td", "th"):
            self.parts.append(" ")

    def add_children(self, el: etree._Element) -> None:
        if el.text:
            self.parts.append(_flat(el.text))
        for child in el:
            if isinstance(child.tag, str):
                self.add(child)
            if child.tail:
                self.parts.append(_flat(child.tail))


def _inline(el: etree._Element) -> _Inline:
    out = _Inline()
    out.add_children(el)
    return out


def _bold_share(el: etree._Element, bold: bool = False) -> tuple[int, int]:
    """(characters of text, characters inside bold styling) below `el`."""
    style = (el.get("styleCode") or "").lower()
    bold = bold or "bold" in style or _local(el) == "th"
    total = bolded = 0
    if el.text and el.text.strip():
        n = len(el.text.strip())
        total += n
        bolded += n if bold else 0
    for child in el:
        if isinstance(child.tag, str) and _local(child) not in ("footnote", "footnoteRef"):
            t, b = _bold_share(child, bold)
            total += t
            bolded += b
        if child.tail and child.tail.strip():
            n = len(child.tail.strip())
            total += n
            bolded += n if bold else 0
    return total, bolded


# ---------------------------------------------------------------- tables

@dataclass
class _Cell:
    lines: list[str]
    colspan: int
    rowspan: int
    bold: bool
    indented: bool  # the cell text starts with literal indentation (a sub-row of a row group)

    @property
    def text(self) -> str:
        return " ".join(self.lines)


def _span(td: etree._Element, attr: str) -> int:
    try:
        return max(1, int(td.get(attr) or 1))
    except ValueError:
        return 1


def _indented(td: etree._Element) -> bool:
    for el in td.iter():
        if not isinstance(el.tag, str) or _local(el) in ("footnote", "footnoteRef"):
            continue
        if el.text and el.text.strip():
            # Three or more spaces, tabs or no-break spaces on the same line as the opening tag
            # (pretty printing always puts a newline first, so its indentation never matches).
            return re.match(r"^[ \t\xa0]{3,}\S", el.text) is not None
    return False


def _cells(tr: etree._Element) -> list[_Cell]:
    cells = []
    for td in tr:
        if not isinstance(td.tag, str) or _local(td) not in ("td", "th"):
            continue
        lines = [_clean(line) for line in _LINE_BREAK.split(_inline(td).text())]
        total, bolded = _bold_share(td)
        cells.append(_Cell(lines=[line for line in lines if line], colspan=_span(td, "colspan"),
                           rowspan=_span(td, "rowspan"), bold=total > 0 and bolded == total,
                           indented=_indented(td)))
    return cells


def _footnotes_in(el: etree._Element) -> list[str]:
    notes: list[str] = []
    for fn in el.iter(_q("footnote")):
        text = _clean(_inline(fn).text())
        if text and text not in notes:
            notes.append(text)
    return notes


@dataclass
class _Slot:
    col: int
    cell: _Cell
    carried: bool  # filled by a rowspan cell from an earlier row


def _grid(rows: list[list[_Cell]]) -> list[list[_Slot]]:
    """Place cells on column positions, honoring colspan and carrying rowspan cells downward."""
    carry: dict[int, tuple[_Cell, int]] = {}
    out: list[list[_Slot]] = []
    for cells in rows:
        pending = list(cells)
        slots: list[_Slot] = []
        col = 0
        while True:
            if col in carry:
                cell, remaining = carry.pop(col)
                if remaining > 1:
                    carry[col] = (cell, remaining - 1)
                slots.append(_Slot(col, cell, carried=True))
                col += cell.colspan
            elif pending:
                cell = pending.pop(0)
                slots.append(_Slot(col, cell, carried=False))
                if cell.rowspan > 1:
                    carry[col] = (cell, cell.rowspan - 1)
                col += cell.colspan
            elif later := [c for c in carry if c > col]:
                col = min(later)
            else:
                break
        out.append(slots)
    return out


def _table_blocks(table: etree._Element) -> tuple[list[tuple[str, str]], list[str]]:
    """Passages (kind, text) for a table, plus its footnotes."""
    caption_el = table.find(_q("caption"))
    caption = _clean(_inline(caption_el).text()) if caption_el is not None else ""
    head = [tr for thead in table.iterchildren(_q("thead")) for tr in thead.iterchildren(_q("tr"))]
    body = [tr for tbody in table.iterchildren(_q("tbody")) for tr in tbody.iterchildren(_q("tr"))]
    body += list(table.iterchildren(_q("tr")))
    foot = [tr for tfoot in table.iterchildren(_q("tfoot")) for tr in tfoot.iterchildren(_q("tr"))]

    grid = _grid([_cells(tr) for tr in head + body])
    n_head = len(head)
    rows = [slots for slots in grid[n_head:] if any(s.cell.lines and not s.carried for s in slots)]
    header_rows = grid[:n_head]
    if not header_rows:  # leading rows set in bold (not a lone group heading) are the header
        while len(rows) > 1:
            fresh = [s for s in rows[0] if s.cell.lines and not s.carried]
            if fresh and all(s.cell.bold for s in fresh) and (len(fresh) >= 2 or fresh[0].col > 0):
                header_rows.append(rows.pop(0))
            else:
                break
    ncols = max((s.col + s.cell.colspan for slots in header_rows + rows for s in slots), default=0)

    headers = [""] * ncols
    for slots in header_rows:
        for s in slots:
            if s.carried:
                continue
            for col in range(s.col, min(s.col + s.cell.colspan, ncols)):
                headers[col] = _clean(f"{headers[col]} {s.cell.text}")

    uses_indent = any(s.cell.indented for slots in rows for s in slots if s.col == 0 and not s.carried)
    out_rows: list[str] = []
    group = ""
    for slots in rows:
        fresh = [s for s in slots if s.cell.lines and not s.carried]
        if ncols > 1 and len(fresh) == 1 and not any(s.carried for s in slots) and (
                fresh[0].col == 0 or fresh[0].cell.colspan >= ncols) and len(fresh[0].cell.text) <= LAYOUT_GROUP_CHARS:
            group = fresh[0].cell.text  # a row group heading such as "Race, n (%)" or "Hematology"
            continue
        first = next((s for s in slots if s.col == 0), None)
        if uses_indent and first is not None and not first.carried and not first.cell.indented:
            group = ""  # an unindented row ends the group in tables that indent their sub-rows
        counts = {len(s.cell.lines) for s in fresh}
        stacked = len(fresh) >= 2 and len(counts) == 1 and min(counts) > 1
        for k in range(len(fresh[0].cell.lines)) if stacked else [None]:
            parts = [group] if group else []
            for s in slots:
                if not s.cell.lines:
                    continue
                value = s.cell.lines[k] if k is not None and not s.carried else s.cell.text
                header = headers[s.col] if s.col < ncols else ""
                parts.append(f"{header}: {value}" if s.col > 0 and header else value)
            out_rows.append(" | ".join(parts))

    footer = [_clean(" ".join(s.cell.text for s in slots)) for slots in _grid([_cells(tr) for tr in foot])]
    footer = [f for f in footer if f]
    blocks: list[tuple[str, str]] = []
    if out_rows and len(out_rows) <= MAX_TABLE_ROWS:
        blocks.append(("table", " || ".join(([caption] if caption else []) + out_rows + footer)))
    blocks.extend(("table_row", f"{caption} | {row}" if caption else row) for row in out_rows)
    blocks.extend(("paragraph", f) for f in footer)
    return blocks, _footnotes_in(table)


# ---------------------------------------------------------------- block walk

def _group_rows(table: etree._Element, part: str) -> list[etree._Element]:
    """Rows of the table's <thead>, <tbody> or <tfoot> groups."""
    return [tr for group in table.iterchildren(_q(part)) for tr in group.iterchildren(_q("tr"))]


def _body_rows(table: etree._Element) -> list[etree._Element]:
    return _group_rows(table, "thead") + _group_rows(table, "tbody") + list(table.iterchildren(_q("tr")))


def _filled_cells(tr: etree._Element) -> list[etree._Element]:
    return [td for td in tr if isinstance(td.tag, str) and _local(td) in ("td", "th")
            and _clean("".join(td.itertext()))]


def _is_layout_table(table: etree._Element) -> bool:
    """A table used for page layout, as patient leaflets often are: no caption, and at least half of its
    rows are one full width cell (a few rows may set a symptom list in columns). Data tables have a
    caption or rows of several cells."""
    rows = _body_rows(table)
    if not rows or table.find(_q("caption")) is not None:
        return False
    return sum(len(_filled_cells(tr)) <= 1 for tr in rows) / len(rows) >= 0.5


def _layout_blocks(table: etree._Element) -> Iterator[tuple[str, str]]:
    """Read each cell of a layout table as ordinary text (paragraphs and list items), footer last."""
    caption = table.find(_q("caption"))
    if caption is not None and _clean(_inline(caption).text()):
        yield "paragraph", _clean(_inline(caption).text())
    for tr in _body_rows(table) + _group_rows(table, "tfoot"):
        for td in tr:
            if isinstance(td.tag, str) and _local(td) in ("td", "th"):
                yield from _text_blocks(td)

def _list_blocks(lst: etree._Element) -> Iterator[tuple[str, str]]:
    caption = lst.find(_q("caption"))
    if caption is not None and _clean(_inline(caption).text()):
        yield "paragraph", _clean(_inline(caption).text())
    for item in lst.iterchildren(_q("item")):
        own = _Inline()
        if item.text:
            own.parts.append(_flat(item.text))
        nested: list[etree._Element] = []
        for child in item:
            if isinstance(child.tag, str) and _local(child) in ("list", "table"):
                nested.append(child)
            elif isinstance(child.tag, str):
                own.add(child)
            if child.tail:
                own.parts.append(_flat(child.tail))
        text = _clean(own.text())
        if text:
            yield "list_item", text
        yield from (("paragraph", note) for note in own.footnotes)
        for child in nested:
            yield from _element_blocks(child)


def _paragraph_blocks(el: etree._Element) -> Iterator[tuple[str, str]]:
    inline = _inline(el)
    for chunk in _PARA_BREAK.split(inline.text()):
        text = _clean(chunk)
        if text:
            yield "paragraph", text
    yield from (("paragraph", note) for note in inline.footnotes)


def _element_blocks(el: etree._Element) -> Iterator[tuple[str, str]]:
    tag = _local(el)
    if tag == "list":
        yield from _list_blocks(el)
    elif tag == "table" and _is_layout_table(el):
        yield from _layout_blocks(el)
    elif tag == "table":
        blocks, notes = _table_blocks(el)
        yield from blocks
        yield from (("paragraph", note) for note in notes)
    elif tag in ("renderMultiMedia", "br", "caption"):
        return
    else:
        yield from _paragraph_blocks(el)


def _text_blocks(text_el: etree._Element) -> Iterator[tuple[str, str]]:
    """Blocks of a section's <text>, with loose inline content gathered into paragraphs."""
    loose = _Inline()

    def flush() -> Iterator[tuple[str, str]]:
        if loose.parts or loose.footnotes:
            for chunk in _PARA_BREAK.split(loose.text()):
                if _clean(chunk):
                    yield "paragraph", _clean(chunk)
            yield from (("paragraph", note) for note in loose.footnotes)
            loose.parts.clear()
            loose.footnotes.clear()

    if text_el.text:
        loose.parts.append(_flat(text_el.text))
    for child in text_el:
        if isinstance(child.tag, str):
            if _local(child) in ("paragraph", "list", "table"):
                yield from flush()
                yield from _element_blocks(child)
            else:
                loose.add(child)
        if child.tail:
            loose.parts.append(_flat(child.tail))
    yield from flush()


# ---------------------------------------------------------------- document

def _section_title(sec: etree._Element, code: str | None, code_name: str | None, inherited: str) -> str:
    """The printed title; for an untitled section, a standard name for known kinds, the nearest titled
    ancestor's title for an unclassified sub-block (a bold "Adults" paragraph under 2.2), else the code name."""
    title = _itertext(sec.find(_q("title")))
    if title:
        return title
    if code in FALLBACK_TITLES:
        return FALLBACK_TITLES[code]
    if code in (None, UNCLASSIFIED_CODE) and inherited:
        return inherited
    if code_name:
        return normalize_ws(re.sub(r"\b(SPL|SECTION)\b", " ", code_name, flags=re.I)).upper()
    return ""


def _section_number(title: str) -> str | None:
    match = _NUMBER.match(title)
    return re.sub(r"\s", "", match.group(1)) if match else None


def parse_spl(xml: bytes | str | Path, *, source_url: str, published_date: str | None = None) -> Label:
    """Parse SPL XML (bytes, text or a file path) into a Label."""
    try:
        if isinstance(xml, Path):
            root = etree.parse(str(xml)).getroot()
        else:
            data = xml.encode("utf-8") if isinstance(xml, str) else xml
            root = etree.fromstring(data, parser=etree.XMLParser(huge_tree=True, resolve_entities=False))
    except etree.XMLSyntaxError as exc:
        raise SPLParseError(f"not well formed XML: {exc}") from exc

    setid_el = root.find(_q("setId"))
    version_el = root.find(_q("versionNumber"))
    body = root.find(f".//{_q('structuredBody')}")
    if setid_el is None or version_el is None or body is None:
        raise SPLParseError("missing setId, versionNumber or structuredBody")
    try:
        version = int(version_el.get("value", ""))
    except ValueError as exc:
        raise SPLParseError(f"bad versionNumber {version_el.get('value')!r}") from exc
    eff = root.find(_q("effectiveTime"))

    sections: list[Section] = []
    passages: list[Passage] = []
    counter = 0

    def walk(parent: etree._Element, parent_id: str | None, level: int, emit: bool, parent_title: str) -> None:
        nonlocal counter
        for comp in parent.iterchildren(_q("component")):
            for sec in comp.iterchildren(_q("section")):
                counter += 1
                sid = sec.get("ID") or f"sec-{counter}"
                code_el = sec.find(_q("code"))
                code = code_el.get("code") if code_el is not None else None
                code_name = normalize_ws(code_el.get("displayName") or "") or None if code_el is not None else None
                keep = emit and code not in SKIP_SECTION_CODES
                title = parent_title
                if keep:
                    title = _section_title(sec, code, code_name, parent_title)
                    sections.append(Section(
                        id=sid, code=code, code_name=code_name, title=title,
                        number=_section_number(_itertext(sec.find(_q("title")))), parent_id=parent_id,
                        level=level,
                    ))
                    ordinal = 0
                    for child in sec:
                        if not isinstance(child.tag, str):
                            continue
                        if _local(child) == "text":
                            blocks = list(_text_blocks(child))
                        elif _local(child) == "excerpt":
                            blocks = [("highlights", text)
                                      for hl in child.iterchildren(_q("highlight"))
                                      for t in hl.iterchildren(_q("text"))
                                      for _, text in _text_blocks(t)]
                        else:
                            continue
                        for kind, text in blocks:
                            ordinal += 1
                            passages.append(Passage(id=f"{sid}#p{ordinal}", section_id=sid, kind=kind,
                                                    text=text, ordinal=ordinal))
                walk(sec, sid if keep else parent_id, level + 1, keep, title)

    walk(body, None, 1, True, "")
    brand, generic = _product_names(root)
    full_title = _spaced_text(root.find(_q("title")))
    # The document title opens with the Highlights disclaimer; the product line follows it.
    title = normalize_ws(_HIGHLIGHTS_BOILERPLATE.sub(" ", full_title)) or full_title
    return Label(
        setid=setid_el.get("root", ""),
        version=version,
        effective_date=(eff.get("value", "") if eff is not None else "")[:8],
        published_date=published_date,
        title=title,
        brand=brand or _brand_from_title(title),
        generic=generic,
        source_url=source_url,
        sections=sections,
        passages=passages,
    )


def _spaced_text(el: etree._Element | None) -> str:
    return normalize_ws(" ".join(el.itertext())) if el is not None else ""


def _product_names(root: etree._Element) -> tuple[str | None, str | None]:
    """Brand (the shortest listed product name, so a kit such as "XCOPRI Titration Pack" yields
    "XCOPRI") and the generic name of the first listed product."""
    names: list[str] = []
    generic = ""
    for path in (f".//{_q('manufacturedProduct')}/{_q('manufacturedProduct')}",
                 f".//{_q('manufacturedProduct')}/{_q('manufacturedMedicine')}"):
        for product in root.iterfind(path):
            name = _spaced_text(product.find(_q("name")))
            if name:
                names.append(name)
            generic = generic or _spaced_text(
                product.find(f"{_q('asEntityWithGeneric')}/{_q('genericMedicine')}/{_q('name')}"))
    if not names:
        return None, generic or None
    return min(names, key=lambda n: (len(n.split()), len(n))), generic or None


def _brand_from_title(title: str) -> str:
    match = re.search(r"\b([A-Z][A-Z0-9-]{2,})\b", title)
    return match.group(1) if match else title[:40]


# ---------------------------------------------------------------- helpers over a parsed Label

def section_by_id(label: Label) -> dict[str, Section]:
    return {s.id: s for s in label.sections}


def sections_with_code(label: Label, code: str) -> list[Section]:
    return [s for s in label.sections if s.code == code]


def descendants(label: Label, section_id: str) -> set[str]:
    """Ids of the section and every section below it."""
    children: dict[str, list[str]] = {}
    for s in label.sections:
        if s.parent_id:
            children.setdefault(s.parent_id, []).append(s.id)
    out, stack = set(), [section_id]
    while stack:
        sid = stack.pop()
        if sid not in out:
            out.add(sid)
            stack.extend(children.get(sid, []))
    return out


def ancestors(label: Label, section_id: str) -> list[str]:
    """Ids from the section's parent up to its top level section."""
    by_id = section_by_id(label)
    out: list[str] = []
    current = by_id.get(section_id)
    while current is not None and current.parent_id and current.parent_id not in out:
        out.append(current.parent_id)
        current = by_id.get(current.parent_id)
    return out


def section_text(label: Label, section_id: str, *, kinds: tuple[str, ...] = ("paragraph", "list_item", "table")) -> str:
    """Plain text of a section and its subsections (no highlights, no per-row duplicates)."""
    ids = descendants(label, section_id)
    return " ".join(p.text for p in label.passages if p.section_id in ids and p.kind in kinds)


def indication_text(label: Label) -> str:
    return " ".join(section_text(label, s.id) for s in sections_with_code(label, INDICATIONS_CODE))


def boxed_warning_text(label: Label) -> str:
    return " ".join(section_text(label, s.id) for s in sections_with_code(label, BOXED_WARNING_CODE))
