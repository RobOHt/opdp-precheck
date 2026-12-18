from precheck.agent.risk import (
    NO_STATEMENT,
    in_piece,
    indication_statement,
    label_risks,
    mentioned,
    missing_indication_terms,
)
from precheck.labels.spl import indication_text
from precheck.pieces import piece_from_text
from precheck.retrieve.tokenize import tokenize


def test_label_risks_are_the_warnings_and_precautions_subsections(label):
    risks = label_risks(label)
    assert [r.title for r in risks] == ["5.1 Infusion-Related Reactions", "5.2 Embryo-Fetal Toxicity"]
    assert risks[1].first_sentence.startswith("Based on its mechanism of action")
    assert not any(r.boxed for r in risks)


def test_mentioned_tolerates_ocr_slips_but_not_lay_language(label):
    infusion, fetal = label_risks(label)
    assert mentioned(infusion, set(tokenize("Infusian-related reactians are common with Niktimvo")))
    assert not mentioned(fetal, set(tokenize("Niktimvo may harm your unborn baby.")))  # the model judges this one


def test_quotes_must_be_on_the_piece():
    piece = piece_from_text("Niktimvo may harm your unborn baby.\nTell your doctor if you are pregnant.")
    assert in_piece(piece, "may harm your unborn baby")
    assert not in_piece(piece, "may cause liver injury")
    assert not in_piece(piece, None)


def test_rules_mode_indication_gaps(label):
    ind = indication_text(label)
    complete = indication_statement(piece_from_text(
        "Niktimvo is a prescription medicine used to treat adults and children who weigh at least 88.2 pounds "
        "(40 kg) with chronic graft-versus-host disease after at least 2 prior treatments (systemic therapy)."))
    assert missing_indication_terms(ind, complete) == []
    partial = indication_statement(piece_from_text("Niktimvo is a prescription medicine used to treat chronic GVHD."))
    assert set(missing_indication_terms(ind, partial)) == {"adults", "children", "at least 2 prior therapies",
                                                            "weight limit 40 kg"}
    assert missing_indication_terms(ind, None) == [NO_STATEMENT]
