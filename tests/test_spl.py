import importlib.util
from pathlib import Path

import pytest
from conftest import FIXTURES, SETID

from precheck.labels.spl import SPLParseError, boxed_warning_text, descendants, indication_text, parse_spl

REPO = Path(__file__).resolve().parents[1]


def _passages(label, section_id):
    return [p for p in label.passages if p.section_id == section_id]


def test_document_fields(label):
    assert (label.setid, label.version, label.effective_date) == (SETID, 5, "20250116")
    assert label.brand == "NIKTIMVO" and label.generic == "axatilimab-csfr"
    assert label.published_date == "2025-11-18"
    assert label.title == "NIKTIMVO™ (axatilimab-csfr) injection, for intravenous use Initial U.S. Approval: 2024"


def test_skips_listing_package_and_change_log_sections(label):
    codes = {s.code for s in label.sections}
    assert not codes & {"48780-1", "51945-4", "43683-2"}
    assert all("NDC" not in p.text for p in label.passages)


def test_section_tree_numbers_and_synthesized_ids(label):
    by_title = {s.title: s for s in label.sections}
    wp1 = by_title["5.1 Infusion-Related Reactions"]
    assert wp1.number == "5.1" and wp1.parent_id == "LINK_wp" and wp1.level == 2
    # The id-less subsection of section 2 is numbered by document order, counting skipped sections too.
    dm = next(s for s in label.sections if s.title.startswith("2. 2 Dosage"))
    assert dm.id == "sec-5" and dm.number == "2.2"
    assert descendants(label, "LINK_wp") == {"LINK_wp", "LINK_wp1", "LINK_wp2"}


def test_section_ids_match_gold_tools(label):
    """The gold set resolves label_section_ids with scripts/gold_tools.py; both must agree."""
    spec = importlib.util.spec_from_file_location("gold_tools", REPO / "scripts" / "gold_tools.py")
    gold_tools = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gold_tools)
    theirs = {s["id"]: s["title"] for s in gold_tools.iter_sections(str(FIXTURES / "spl_trimmed.xml"))}
    for section in label.sections:
        assert section.id in theirs


def test_untitled_patient_information_gets_a_title(label):
    ppi = next(s for s in label.sections if s.code == "42230-3")
    assert ppi.title == "PATIENT INFORMATION"


def test_paragraph_break_and_exponent(label):
    texts = [p.text for p in _passages(label, "LINK_cs") if p.kind == "paragraph"]
    assert texts[0] == ("The efficacy of NIKTIMVO was evaluated in AGAVE-201, a randomized, open-label, "
                        "multicenter study.")
    assert texts[1] == "Patients with platelet count ≥ 50 × 10^9/L were eligible."


def test_stacked_table_row_splits_into_one_passage_per_line(label):
    rows = [p.text for p in _passages(label, "LINK_cs") if p.kind == "table_row" and "Table 5" in p.text]
    assert "Table 5: Efficacy Results From AGAVE-201 | Complete response, n (%) | " \
           "NIKTIMVO 0.3 mg/kg every 2 weeks (N = 79): 0 (0%)" in rows
    assert len(rows) == 4
    table = next(p.text for p in _passages(label, "LINK_cs") if p.kind == "table" and "Table 5" in p.text)
    assert "Overall response rate, n (%)" in table and table.endswith("CI = confidence interval.")


def test_row_groups_end_at_unindented_rows(label):
    rows = [p.text for p in _passages(label, "LINK_cs") if p.kind == "table_row" and "Table 4" in p.text]
    assert any("| Race, n (%) | White |" in r for r in rows)
    prior = next(r for r in rows if "prior lines" in r)
    assert "Race" not in prior


def test_rowspan_label_carries_into_the_next_row_and_footnotes_are_lifted(label):
    section = next(s for s in label.sections if s.title.startswith("2. 2 Dosage"))
    texts = [p.text for p in _passages(label, section.id)]
    assert any("Infusion-related reactions | Severity: Grade 3 or 4 | Dosage Modification: Permanently discontinue"
               in t for t in texts)
    assert "Graded per NCI CTCAE v5." in texts
    assert all("Graded per" not in t for t in texts if "|" in t)


def test_highlights_and_list_items(label):
    kinds = {p.kind for p in _passages(label, "LINK_iu")}
    assert kinds == {"paragraph", "highlights"}
    item = next(p for p in _passages(label, "LINK_wp2") if p.kind == "list_item")
    assert item.text.startswith("Advise females of reproductive potential")
    assert item.id == "LINK_wp2#p2" and item.ordinal == 2


def test_indication_and_boxed_warning_text(label):
    assert indication_text(label).startswith("NIKTIMVO is indicated for the treatment of chronic graft-versus-host")
    assert boxed_warning_text(label) == ""


def test_rejects_documents_that_are_not_spl():
    with pytest.raises(SPLParseError):
        parse_spl(b"<document xmlns='urn:hl7-org:v3'/>", source_url="x")
    with pytest.raises(SPLParseError):
        parse_spl(b"not xml", source_url="x")


def _doc(section_xml: str, title: str = "") -> bytes:
    return (f'<document xmlns="urn:hl7-org:v3"><title>{title}</title><setId root="s"/><versionNumber value="1"/>'
            f"<component><structuredBody><component>{section_xml}</component></structuredBody></component>"
            "</document>").encode()


def test_title_drops_the_highlights_disclaimer():
    title = ("These highlights do not include all the information needed to use DRUGX safely and effectively. "
             "See full prescribing information for DRUGX.<br/>DRUGX (examplumab) injection<br/>Initial U.S. "
             "Approval: 2024")
    label = parse_spl(_doc('<section ID="a"><title>1 X</title></section>', title), source_url="x")
    assert label.title == "DRUGX (examplumab) injection Initial U.S. Approval: 2024"


def test_source_line_breaks_do_not_split_a_paragraph():
    xml = ('<section ID="iu"><title>1 INDICATIONS AND USAGE</title><text><paragraph>indicated for bladder '
           'cancer with carcinoma\n \n  <content styleCode="italics">in situ</content>(CIS), with or without '
           'papillary tumors.\n\n</paragraph></text></section>')
    passages = parse_spl(_doc(xml), source_url="x").passages
    assert [p.text for p in passages] == [
        "indicated for bladder cancer with carcinoma in situ(CIS), with or without papillary tumors."]


def test_superscripts_keep_unit_powers_and_drop_footnote_marks():
    xml = ('<section ID="pk"><title>12.3 Pharmacokinetics</title><text><paragraph>eGFR 30 to 89 mL/min/1.73 '
           'm<sup>2</sup>; 15 mg/m<sup>2</sup>; platelets 10<sup>9</sup>/L; Hyperkalemia<sup>1</sup>; '
           'FILSPARI<sup>&#174;</sup></paragraph></text></section>')
    text = parse_spl(_doc(xml), source_url="x").passages[0].text
    assert text == "eGFR 30 to 89 mL/min/1.73 m2; 15 mg/m2; platelets 10^9/L; Hyperkalemia; FILSPARI®"


def test_layout_tables_read_as_paragraphs_and_lists():
    xml = ('<section ID="mg"><code code="42231-1" codeSystem="2.16.840.1.113883.6.1"/><title/><text><table>'
           '<tfoot><tr><td>This Medication Guide has been approved by the FDA.</td><td>Revised: 12/2024</td></tr>'
           '</tfoot><tbody>'
           '<tr><td colspan="2"><content styleCode="bold">What is DRUGX?</content><br/><list><item>DRUGX is a '
           'prescription medicine used to treat adults.</item><item>It is not known if DRUGX is safe in '
           'children.</item></list></td></tr>'
           '<tr><td colspan="2"><paragraph>Call your doctor if you have these side effects:</paragraph></td></tr>'
           '<tr><td>nausea</td><td>headache</td></tr>'
           '</tbody></table></text></section>')
    passages = parse_spl(_doc(xml), source_url="x").passages
    assert [(p.kind, p.text) for p in passages] == [
        ("paragraph", "What is DRUGX?"),
        ("list_item", "DRUGX is a prescription medicine used to treat adults."),
        ("list_item", "It is not known if DRUGX is safe in children."),
        ("paragraph", "Call your doctor if you have these side effects:"),
        ("paragraph", "nausea"), ("paragraph", "headache"),
        ("paragraph", "This Medication Guide has been approved by the FDA."),
        ("paragraph", "Revised: 12/2024"),
    ]


def test_long_single_cell_rows_in_data_tables_are_content_not_group_headings():
    long_note = "Patients who discontinued for any reason before the visit were counted as nonresponders " * 2
    xml = ('<section ID="cs"><title>14 CLINICAL STUDIES</title><text><table><caption>Table 2: Results</caption>'
           '<tbody><tr><td><content styleCode="bold">Endpoint</content></td><td><content styleCode="bold">'
           'DRUGX</content></td></tr><tr><td>Response</td><td>40%</td></tr>'
           f'<tr><td colspan="2">{long_note}</td></tr></tbody></table></text></section>')
    rows = [p.text for p in parse_spl(_doc(xml), source_url="x").passages if p.kind == "table_row"]
    assert rows[0] == "Table 2: Results | Response | DRUGX: 40%"
    assert rows[1].startswith("Table 2: Results | Patients who discontinued")
