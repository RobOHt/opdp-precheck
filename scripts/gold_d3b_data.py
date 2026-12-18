"""Hand-built gold records for part d3b: the 27 OPDP letters dated 2025-09-09 whose brand starts with L to Z.

Read with scripts/gold_d3b_build.py, which verifies every claim and quote against the letter, checks claims
against the exhibit, resolves omitted risk titles from the pinned label XML and writes the part files.

Conventions (same as part d1):
* claim_text is verbatim from the letter; surrounding quotation marks, leading or trailing ellipses and
  footnote markers are dropped. Where FDA joins a headline and a chart title with "[;]", only the claim is kept.
* omitted_risks entries starting with "@" are SPL section ids resolved to their titles in the pinned label;
  "ALL" expands to the boxed warning(s), 4 CONTRAINDICATIONS and every WARNINGS AND PRECAUTIONS subsection.
* label_section_ids use real SPL ids: the most specific section that holds the passage FDA cites (or its nearest
  ancestor with an SPL ID). They are empty when the letter names no PI section.
* Presentation records are never checkable_from_label (they depend on video, audio or layout).
"""
from __future__ import annotations


def C(claim, location, cats, reasoning, quote, cited=(), ids=(), checkable=True, other=False):
    return dict(record_kind="claim", claim_text=claim, location=location, categories=list(cats),
                fda_reasoning=reasoning, fda_quote=quote, label_sections_cited=list(cited),
                label_section_ids=list(ids), omitted_risks=[], checkable_from_label=checkable,
                needs_other_reference=other)


def O(location, cats, reasoning, quote, omitted, cited=(), ids=(), checkable=True, other=False):
    return dict(record_kind="omission", claim_text=None, location=location, categories=list(cats),
                fda_reasoning=reasoning, fda_quote=quote, label_sections_cited=list(cited),
                label_section_ids=list(ids), omitted_risks=list(omitted), checkable_from_label=checkable,
                needs_other_reference=other)


def P(location, cats, reasoning, quote, cited=(), ids=(), other=False):
    return dict(record_kind="presentation", claim_text=None, location=location, categories=list(cats),
                fda_reasoning=reasoning, fda_quote=quote, label_sections_cited=list(cited),
                label_section_ids=list(ids), omitted_risks=[], checkable_from_label=False,
                needs_other_reference=other)


def LBL(setid, version, published, effective):
    return {"setid": setid, "version": version, "published_date": published, "effective_date": effective,
            "path": f"data/raw/labels/{setid}/v{version}.xml"}


LABELS = {
    "LINZESS": LBL("09beda19-56d6-4a56-afdc-9a77b70b2ef3", 34, "2024-07-11", "20230612"),
    "NEFFY": LBL("a1758142-a905-401d-8961-05829f51023a", 3, "2025-03-27", "20250317"),
    "NEMLUVIO": LBL("e9229ef1-ac60-4c24-afb6-009d3c781687", 4, "2025-07-11", "20250626"),
    "OPDIVO": LBL("f570b9c4-6846-4de2-abfa-4d0a4ae4e394", 63, "2025-07-17", "20250630"),
    "OPDIVO QVANTIG": LBL("7f8c38fa-42f4-4387-9e8c-7a1c66855d8b", 5, "2025-06-19", "20250606"),
    "PEMAZYRE": LBL("9e1f2222-1d89-4e63-989c-ccebe2ab1eb4", 14, "2025-08-25", "20250613"),
    "PHOTOFRIN": LBL("5c4841b4-fbc0-4163-8ee1-cb28629cbfbf", 14, "2025-02-21", "20250101"),
    "PLUVICTO": LBL("fb973a8d-7fea-4a7a-963f-2a8e67a46e55", 9, "2025-03-31", "20250328"),
    "QELBREE": LBL("aedf408d-0f84-418d-9416-7c39ddb0d29a", 11, "2025-08-18", "20250815"),
    "QULIPTA": LBL("8c8ab8f4-32bd-497a-befa-70c8a51d8d52", 16, "2025-06-18", "20250610"),
    "RELEXXII": LBL("22d5fa47-b5b9-4fd9-980c-4eb88e95ae5d", 17, "2024-08-09", "20240530"),
    "RYSTIGGO": LBL("3c0eb8c2-c042-4954-b451-3baa77f5e6d1", 8, "2025-07-03", "20250627"),
    "SKYRIZI": LBL("7148c8eb-b39e-e20a-6494-a6df82392858", 166, "2025-09-01", "20250514"),
    "TAZVERIK": LBL("7db07b5f-4e22-467c-9c0a-f830b08dbb1d", 8, "2024-08-20", "20240815"),
    "TRUQAP": LBL("d698c106-2322-401e-b738-cbd83c843ecf", 7, "2025-02-26", "20250213"),
    "TZIELD": LBL("e8a39a5f-139c-4510-9777-71cbb00138fa", 5, "2025-05-08", "20250506"),
    "ULTOMIRIS": LBL("a9a590d9-0217-43c7-908d-e62a71279791", 18, "2024-09-27", "20240924"),
    "VELSIPITY": LBL("65171e4a-d136-4abc-b08c-c40c1b486ff6", 4, "2025-08-21", "20250818"),
    "VOQUEZNA": LBL("0cc52ac5-77ec-4d66-a770-762a1a960914", 3, "2024-07-30", "20240722"),
    "ZEPBOUND": LBL("487cd7e7-434c-4925-99fa-aa80b1cc776b", 23, "2025-07-25", "20250707"),
    "WEGOVY": LBL("ee06186f-2aa3-4990-a760-757579d8f77b", 11, "2025-08-29", "20250801"),
    # secondary labels, named in scope notes only
    "MOUNJARO": LBL("d2d7da5d-ad07-4228-955f-cf7e355c8cc0", 28, "2025-08-28", "20250620"),
    "OZEMPIC": LBL("adec4fd2-6858-4c99-91d4-531f5f2a2d79", 16, "2025-02-10", "20250102"),
    "VICTOZA": LBL("5a9ef4ea-c76a-4d34-a604-27c5b505f5a4", 30, "2025-06-12", "20250501"),
    "YERVOY": LBL("2265ef30-253e-11df-8a39-0800200c9a66", 45, "2025-06-09", "20250528"),
}

MS_TV = "TV ad, major statement"
NO_EXHIBIT_TV = "TV ad with no exhibit attached, so there is no readable piece."

# ------------------------------------------------------------------------------------------------ letters
# Each entry: letter_id, text_file (curated key), brand (clean), label key, material_description,
# exhibits [(url, file or None)], scope_note, records, exhibit_overrides {record_no: (bool, note)}.

LETTERS = []

LETTERS.append(dict(
    letter_id="2025-09-09_LINZESS_188750", text_file="2025-09-09_LINZESS_188750.txt", brand="LINZESS",
    label="LINZESS",
    material_description="Direct-to-consumer broadcast advertisement (TV ad), US-LIN-240235.",
    exhibits=[("https://www.fda.gov/media/188743/download", "exhibit-1.pdf")],
    scope_note="TV ad with only a presentation finding (major statement distraction); the storyboard exhibit was downloaded (text layer) but carries no gradable record.",
    records=[
        P("TV ad, major statement, Frames 10 through 16", ["MS"],
          "While the major statement plays, the ad cuts between a father teasing his daughter with a gift, the daughter dancing and her opening dancing shoes; FDA says the frequent scene changes and attention-grabbing visuals interfere with comprehension of the major statement.",
          "The TV ad is misleading because the frequent scene changes and compelling and attention-grabbing visuals during the presentation of the major statement interfere with comprehension of the major statement."),
    ]))

NEFFY_PI_IDS = ["sec-63"]  # Patient Information (42230-3) has no SPL ID attribute; synthesized by the sections tool
LETTERS.append(dict(
    letter_id="2025-09-09_NEFFY_188705", text_file="2025-09-09_NEFFY_188705.txt", brand="NEFFY", label="NEFFY",
    material_description="Direct-to-consumer broadcast advertisement (TV ad), NEF-US-0507-1.",
    exhibits=[],
    scope_note=NO_EXHIBIT_TV + " The needle claims are judged against the Patient Information in the pinned label (its section has no SPL ID, so the id is the sections tool's synthesized sec-63); the dining out and celebration claims rest on allergen avoidance precautions that the label does not discuss and are marked not checkable.",
    records=[
        C("No needles! Goodbye!", "TV ad, jingle, 0:04 and 0:53", ["EFF"],
          "Suggests patients can avoid injectable treatment for allergic emergencies altogether, which has not been demonstrated; the Patient Information tells patients to get emergency medical help for further treatment after using Neffy, which may mean an injectable product.",
          "These claims are misleading because they suggest that patients will be able to completely avoid using any injectable treatments for emergency treatment of allergic reactions (i.e., say “goodbye” to needles) when this has not been demonstrated.",
          cited=["Patient Information"], ids=NEFFY_PI_IDS),
        C("Goodbye, needle fear.", "TV ad, audio voiceover (VO), 0:25", ["EFF", "QOL"],
          "Suggests Neffy removes patients' fear of needles; FDA knows of no evidence that Neffy affects needle fear or patients' emotional state about needles, and further emergency treatment may still need injections.",
          "FDA is unaware of any evidence to support suggestions that treatment with Neffy has an effect on needle fear or otherwise has a positive impact on a patient’s mental or emotional state regarding needles.",
          cited=["Patient Information"], ids=NEFFY_PI_IDS),
        C("Goodbye needles.", "TV ad, SUPER, 0:58", ["EFF"],
          "Suggests patients can say goodbye to needles entirely, although the Patient Information says to get emergency medical help for further treatment after using Neffy, which may require an injectable product.",
          "These claims are misleading because they suggest that patients will be able to completely avoid using any injectable treatments for emergency treatment of allergic reactions (i.e., say “goodbye” to needles) when this has not been demonstrated.",
          cited=["Patient Information"], ids=NEFFY_PI_IDS),
        C("Hello, dining out. Goodbye, missing out.", "TV ad, VO, 0:18", ["EFF", "QOL"],
          "Suggests that having Neffy alone frees a person with life-threatening allergies from worry and from precautions against allergen exposure; patients must still take precautions to avoid allergens whether or not they have Neffy.",
          "These claims and presentations are misleading because they suggest that Neffy alone can provide assurance that a patient with a history of life-threatening allergic reactions does not need to worry or take precautionary measures to avoid exposure to allergens.",
          checkable=False, other=True),
        C("Hello, celebration. Goodbye, hesitation.", "TV ad, VO, 0:21", ["EFF", "QOL"],
          "The word goodbye suggests Neffy completely removes concerns about attending events, but patients with severe allergies must still weigh their situation and take precautions to avoid allergen exposure.",
          "In addition, the use of “goodbye” in these claims suggests that use of Neffy allows for the complete elimination of concerns about missing out on an event or hesitation around attending events.",
          checkable=False, other=True),
        P("TV ad, images of potential food allergens (e.g., birthday cake)", ["EFF"],
          "Images of foods such as birthday cake suggest a person with food allergies can eat foods with unknown ingredients free from worry about anaphylaxis as long as they have Neffy, which is not the case.",
          "For example, the TV ad misleadingly suggests that a person who has food allergies can eat birthday cake or other food items with unknown ingredients and feel completely free from worry about any potential risk of anaphylaxis, provided they have access to Neffy, when this is not the case.",
          other=True),
    ]))

NEM_IND = "ID_84052422-4354-4dbb-be3d-46397cee47a1"  # 1.2 Atopic Dermatitis (indication)
NEM_CS = "ID_e56093cc-fbf2-4af8-9f41-c94467279802"   # 14.2 Atopic Dermatitis (clinical studies)
NEM_IND_REASON = "Together with the other indication claims, this suggests Nemluvio can be used alone for moderate-to-severe atopic dermatitis; the PI indicates it only in combination with topical corticosteroids and/or calcineurin inhibitors, and 'can be used with certain prescription topicals' does not convey that."
NEM_ITCH_REASON = "Implies itch relief within 48 hours of starting Nemluvio, which has not been demonstrated: the pivotal ARCADIA trials measured itch (PP-NRS improvement of 4 or more) at Week 16, and the daily itch result is a post hoc, descriptive analysis that was not prespecified or controlled for multiplicity."
NEM_ITCH_QUOTE = "Specifically, the claims and presentations above imply that treatment with Nemluvio provides itch relief as soon as 48 hours after treatment initiation, when this has not been demonstrated."
NEM_SKIN_REASON = "Suggests patients will get clear skin and many will keep it through 48 weeks; in the PI only 36% and 38% reached IGA 0 or 1 at Week 16 (12 points more than placebo), and the Week 48 maintenance results come from a subset of Week 16 responders, so they do not support broad claims for 'many' patients."
NEM_SKIN_QUOTE = "However, contrary to the claims and presentations in the TV ad, experiencing clear skin and maintaining it is not a guarantee for any, let alone “many” patients at any timepoint."
LETTERS.append(dict(
    letter_id="2025-09-09_NEMLUVIO_188706", text_file="2025-09-09_NEMLUVIO_188706.txt", brand="NEMLUVIO",
    label="NEMLUVIO",
    material_description="Direct-to-consumer broadcast advertisement \"Scratch Resistance\" (TV ad), US-NAD-2400082 (v0.8).",
    exhibits=[],
    scope_note=NO_EXHIBIT_TV + " The 48 hour itch claims rest on a post hoc daily itch analysis that the PI does not contain and are marked not checkable.",
    records=[
        C("when moderate-to-severe eczema is uncontrolled despite treatment", "TV ad, VO", ["IND"], NEM_IND_REASON,
          "Specifically, the claims and presentations above suggest that Nemluvio can be used alone for the treatment of moderate-to-severe atopic dermatitis, when this is not the case.",
          cited=["INDICATIONS AND USAGE"], ids=[NEM_IND]),
        C("For adults and children 12+ years with moderate-to-severe eczema (atopic dermatitis) that is not well controlled with topical prescriptions. NEMLUVIO can be used with certain prescription topicals.",
          "TV ad, SUPER", ["IND"], NEM_IND_REASON,
          "While the TV ad presents information from the Patient Package Insert (PPI) regarding “What is NEMLUVIO?”, it fails to clearly convey that Nemluvio is indicated in combination with other topical treatments.",
          cited=["INDICATIONS AND USAGE"], ids=[NEM_IND]),
        C("So when eczema is out-of-hand show it who’s boss with Nemluvio, Nemluvio", "TV ad, VO", ["IND"], NEM_IND_REASON,
          "Specifically, the claims and presentations above suggest that Nemluvio can be used alone for the treatment of moderate-to-severe atopic dermatitis, when this is not the case.",
          cited=["INDICATIONS AND USAGE"], ids=[NEM_IND]),
        O("TV ad, benefit claims and data presentations throughout", ["IND"],
          "The ad's many benefit claims and data presentations never reveal that Nemluvio's efficacy was shown with concomitant topical prescription treatment, so they suggest single agent efficacy.",
          "In addition, the numerous benefit claims and data presentations regarding Nemluvio throughout the TV ad fail to reveal that the efficacy of Nemluvio is based on concomitant use with topical prescription treatments.",
          ["@" + NEM_IND, "@" + NEM_CS], cited=["INDICATIONS AND USAGE"], ids=[NEM_IND]),
        C("Get itch relief fast, as soon as 48 hours.", "TV ad, VO", ["EFF", "SEC"], NEM_ITCH_REASON, NEM_ITCH_QUOTE,
          checkable=False, other=True),
        C("ITCH RELIEF as soon as 48 HRS", "TV ad, graphic", ["EFF", "SEC"], NEM_ITCH_REASON, NEM_ITCH_QUOTE,
          checkable=False, other=True),
        C("In a follow-up analysis, results were observed as soon as 48 hours", "TV ad, SUPER", ["EFF", "SEC"],
          NEM_ITCH_REASON, "The claims and presentations that draw benefit conclusions on this data are misleading.",
          checkable=False, other=True),
        C("Get over your itch fast", "TV ad, VO", ["EFF", "SEC"], NEM_ITCH_REASON, NEM_ITCH_QUOTE,
          checkable=False, other=True),
        C("Get over itch fast", "TV ad, graphic", ["EFF", "SEC"], NEM_ITCH_REASON, NEM_ITCH_QUOTE,
          checkable=False, other=True),
        C("and get clear skin that lasts.", "TV ad, VO", ["EFF", "SEC"], NEM_SKIN_REASON,
          "Specifically, the claims and presentations above suggest that patients with moderate-to-severe eczema (atopic dermatitis) will “get” complete clearing of their skin with Nemluvio, and many will maintain results “that last” through 48 weeks.",
          cited=["CLINICAL STUDIES"], ids=[NEM_CS]),
        C("CLEAR SKIN that lasts", "TV ad, graphic", ["EFF", "SEC"], NEM_SKIN_REASON, NEM_SKIN_QUOTE,
          cited=["CLINICAL STUDIES"], ids=[NEM_CS]),
        C("At 16 and 48 weeks, many on NEMLUVIO saw clear or almost clear skin", "TV ad, SUPER", ["EFF", "SEC"],
          NEM_SKIN_REASON,
          "Thus, the interpretability of the 48-week IGA data is only applicable to a limited population and does not support broad efficacy claims for “many” patients.",
          cited=["CLINICAL STUDIES"], ids=[NEM_CS]),
        C("and get skin clearance that lasts.", "TV ad, VO", ["EFF", "SEC"], NEM_SKIN_REASON, NEM_SKIN_QUOTE,
          cited=["CLINICAL STUDIES"], ids=[NEM_CS]),
        C("with skin clearance that lasts", "TV ad, graphic", ["EFF", "SEC"], NEM_SKIN_REASON, NEM_SKIN_QUOTE,
          cited=["CLINICAL STUDIES"], ids=[NEM_CS]),
    ]))

OPD_AR = "ID_9f3b8d66-c413-419e-b7d0-1062275f143d"  # 6.1 ... First-line Treatment of Metastatic NSCLC: In Combination with Ipilimumab
OPD_CITED = ["ADVERSE REACTIONS, Clinical Trials Experience, Metastatic Non-Small Cell Lung Cancer, First-line Treatment of Metastatic NSCLC: In Combination with Ipilimumab"]
OPD_REASON = "With scenes of patients who seem to be in treatment but are really at an amusement park, a picnic or making pizza, the claims suggest every patient on Opdivo plus Yervoy for advanced NSCLC stays active and functional and that treatment improves emotional and social functioning (HRQoL); FDA knows of no data for this, and the PI reports fatigue (44%), decreased appetite (31%), musculoskeletal pain (27%) and serious adverse reactions in 58% of patients."
LETTERS.append(dict(
    letter_id="2025-09-09_OPDIVO_188708", text_file="2025-09-09_OPDIVO_188708.txt", brand="OPDIVO", label="OPDIVO",
    material_description="Direct-to-consumer broadcast advertisement (TV ad) for Opdivo and Yervoy, 1506-US-2400730.",
    exhibits=[],
    scope_note=NO_EXHIBIT_TV + " The ad promotes Opdivo with Yervoy; the adverse reaction data FDA cites are in the Opdivo PI (pinned). The Yervoy label in force on the letter date (setid 2265ef30-253e-11df-8a39-0800200c9a66, version 45) is not needed for any record.",
    records=[
        C("Lung cancer isn’t me. This is me", "TV ad, HERO, 0:00", ["EFF", "QOL"], OPD_REASON,
          "The totality of these representations makes the TV ad misleading by suggesting that all patients receiving Opdivo and Yervoy for advanced non-small cell lung cancer (NSCLC) can expect to engage in these activities and remain functional with little to no diminishment of or restrictions to daily activities, when this may not be the case.",
          cited=OPD_CITED, ids=[OPD_AR]),
        C("Your life comes first", "TV ad, voice over, 0:07", ["EFF", "QOL"], OPD_REASON,
          "FDA is not aware of data to support these suggestions.", cited=OPD_CITED, ids=[OPD_AR]),
        C("This is me", "TV ad, HERO, 1:06", ["EFF", "QOL"], OPD_REASON,
          "FDA is not aware of data to support these suggestions.", cited=OPD_CITED, ids=[OPD_AR]),
        P(MS_TV, ["MS"],
          "Attention-grabbing visuals and frequent scene changes (a grandmother at an amusement park, a man playing frisbee with his dog, a family making pizza) during the major statement interfere with its comprehension.",
          "The TV ad is also misleading because the attention-grabbing visuals and frequent scene changes (i.e. the first “hero” spending time with her grandson at the amusement park, the second “hero” playing frisbee with his dog, the third “hero” spending time with family and making pizza) during the presentation of the major statement interfere with the comprehension of the major statement."),
    ]))

OQ_REASON = "With scenes of patients who seem to be in a clinic but are actually at a café, a movie theater, an arcade or a spa, the claims suggest patients will spend little to no time in a clinical setting, which may not be true for every patient at every session; the lower-third SUPER that clinic time may vary does not correct this. The PI's 3 to 5 minute injection time agrees with the claims, so the problem rests on total clinic time, which the PI does not address."
OQ_QUOTE = "The totality of these representations makes the TV ad misleading by suggesting that patients receiving Opdivo Qvantig will spend little to no time in a clinical setting, but instead, will spend their time engaging in activities that they enjoy (i.e., “This is me”)."
LETTERS.append(dict(
    letter_id="2025-09-09_OPDIVO-QVANTIG_188707", text_file="2025-09-09_OPDIVO-QVANTIG_188707.txt",
    brand="OPDIVO QVANTIG", label="OPDIVO QVANTIG",
    material_description="Direct-to-consumer broadcast advertisement (TV ad), 1992-US-2500295.",
    exhibits=[],
    scope_note=NO_EXHIBIT_TV + " The PI's 3 to 5 minute injection time agrees with the claims; FDA's objection is total clinic time conveyed by the visuals, which the PI does not address, so the claims are marked not checkable.",
    records=[
        C("Cancer isn’t me, it’s something I treat. And the less time I spend treating cancer, the better. This is me.",
          "TV ad, Hero, 0:00", ["ADM"], OQ_REASON, OQ_QUOTE, checkable=False, other=True),
        C("Opdivo Qvantig lets you receive treatment quickly – in as little as 3 minutes", "TV ad, Voice Over, 0:15",
          ["ADM"], OQ_REASON, "However, this may not be the case for every patient during every treatment session.",
          checkable=False, other=True),
        C("INJECTION IN AS LITTLE AS 3 MINUTES", "TV ad, SUPER, 0:18", ["ADM"], OQ_REASON, OQ_QUOTE,
          checkable=False, other=True),
        C("A treatment that’s faster.", "TV ad, Voice Over, 1:08", ["ADM"], OQ_REASON, OQ_QUOTE,
          checkable=False, other=True),
        C("A TREATMENT THAT’S FASTER", "TV ad, SUPER, 1:08", ["ADM"], OQ_REASON, OQ_QUOTE,
          checkable=False, other=True),
        P(MS_TV, ["MS"],
          "Attention-grabbing visuals and frequent scene changes (arcade games, coffee with friends then a spa, a movie theater) during the major statement interfere with its comprehension.",
          "The TV ad is misleading because the attention-grabbing visuals and frequent scene changes (i.e., one “hero” playing arcade games, a second “hero” having coffee with friends then at a spa, a third “hero” at a movie theater) during the presentation of the major statement interfere with the comprehension of the major statement."),
    ]))

PEM_DCR_REASON = "Pemazyre was approved on ORR (CR plus PR) and duration of response from FIGHT-202, a single arm trial; without a comparator the stable disease result cannot be attributed to the drug rather than the natural history of cholangiocarcinoma, so DCR figures that include SD are not supported, and the limitation disclaimers do not correct this."
PEM_TTE_REASON = "PFS and OS are time to event endpoints that a single arm trial such as FIGHT-202 cannot interpret, because without a comparator the effect cannot be separated from the natural history of the disease; disclosing the study's limitations does not make the presentation non-misleading."
PEM_TTE_QUOTE = "These representations in the sales aid misbrand Pemazyre by misleadingly suggesting that FIGHT-202 provided interpretable results regarding the effects of Pemazyre on PFS and OS endpoints, even though the design of the FIGHT-202 study was not capable of establishing improvement on time-to-event efficacy endpoints such as PFS or OS."
LETTERS.append(dict(
    letter_id="2025-09-09_PEMAZYRE_188903", text_file="2025-09-09_PEMAZYRE_188903.txt", brand="PEMAZYRE",
    label="PEMAZYRE",
    material_description="Professional sales aid \"CCA CVA Update Print 8.5x11\" (MAT-PEM-00577-v2).",
    exhibits=[("https://www.fda.gov/media/188911/download", "exhibit-1.pdf")],
    scope_note="Exhibit is a 12 page PDF of two page spreads with a text layer; the letter's page eight and page 10 are sales aid page numbers (PDF pages 5 and 6). The follow-up and data maturity statements quoted beside the Kaplan-Meier graphs, and the limitation disclaimers FDA acknowledges, are context and not separate records; the CR and PR rates in the DCR definitions are not objected to, so only the SD rates are recorded. All eight claims are visible on PDF pages 5 and 6, but on these spreads both the text layer and the OCR interleave the claims with graphic and chart labels, so six of them score below 0.8 and keep claim_in_exhibit false.",
    records=[
        C("82% DCR (95% CI, 74-89)", "sales aid page eight, \"FIGHT-202: ADDITIONAL ENDPOINTS\", circular DCR graphic",
          ["EFF", "SEC", "QNT"], PEM_DCR_REASON,
          "These representations make this promotional communication misleading by suggesting that Pemazyre improves DCR in patients with locally advanced or metastatic CCA based on a composite of complete response (CR), partial response (PR), and stable disease (SD) when the study from which the representations were drawn could not demonstrate this result."),
        C("SD in 46.7% of patients (n=50)", "sales aid page eight, \"DCR was defined as CR+PR+SD\"", ["EFF", "SEC"],
          PEM_DCR_REASON,
          "Because FIGHT-202 was designed as a single-arm trial, the study did not establish if the SD result was attributable to the effect of Pemazyre or if the SD result reflects the natural history of the disease."),
        C("82.4% DCR (95% CI, 74-89)", "sales aid page 10, 4-year follow-up analysis additional endpoints, circular DCR graphic",
          ["EFF", "SEC", "QNT"], PEM_DCR_REASON,
          "Consequently, the DCR calculations, which are based on a composite that includes SD data, are not supported by the data cited."),
        C("SD in 45.4% of patients (n=49)", "sales aid page 10, \"DCR was defined as CR+PR+SD\"", ["EFF", "SEC"],
          PEM_DCR_REASON,
          "Because FIGHT-202 was designed as a single-arm trial, the study did not establish if the SD result was attributable to the effect of Pemazyre or if the SD result reflects the natural history of the disease."),
        C("Median PFS=6.9 months (95% CI, 6.2-9.6)", "sales aid page eight, PFS Kaplan-Meier graph", ["EFF", "SEC"],
          PEM_TTE_REASON, PEM_TTE_QUOTE),
        C("Median OS = 21.1 months (95% CI, 14.8-NE)", "sales aid page eight, OS Kaplan-Meier graph", ["EFF", "SEC"],
          PEM_TTE_REASON, PEM_TTE_QUOTE),
        C("Median PFS = 7.0 months (95% CI, 6.1-10.5)", "sales aid page 10, 4-year follow-up PFS Kaplan-Meier graph",
          ["EFF", "SEC"], PEM_TTE_REASON, PEM_TTE_QUOTE),
        C("Median OS = 17.5 months (95% CI, 14.4-22.9)", "sales aid page 10, 4-year follow-up OS Kaplan-Meier graph",
          ["EFF", "SEC"], PEM_TTE_REASON, PEM_TTE_QUOTE),
    ]))

PHO_REASON = "The panel presents efficacy claims, before and after treatment images and the indication for Photofrin but omits all risk information; the pointer to the full Prescribing Information at photofrin.com does not mitigate the omission."
for lid, name, ex_url, desc in [
        ("2025-09-09_PHOTOFRIN_188904", "NSCLC", "https://www.fda.gov/media/188895/download",
         "Exhibit booth panel \"Tradeshow Booth Backdrop - NSCLC\" (US/PHO/PM/0072)."),
        ("2025-09-09_PHOTOFRIN_188905", "Esophageal", "https://www.fda.gov/media/188912/download",
         "Exhibit booth panel \"Tradeshow Booth Backdrop_Esophageal\" (US/PHO/PM/0086).")]:
    LETTERS.append(dict(
        letter_id=lid, text_file=lid + ".txt", brand="PHOTOFRIN", label="PHOTOFRIN", material_description=desc,
        exhibits=[(ex_url, "exhibit-1.pdf")],
        scope_note="Exhibit is a 2 page image PDF (OCR only). The efficacy claims, treatment images and indication statement FDA quotes are examples of the benefit presentation, not objections in themselves, so the only record is the omission of all risk information.",
        records=[
            O("exhibit panel", ["RISK"], PHO_REASON, "The exhibit panel, however, entirely omits all risk information.",
              ["ALL"]),
        ]))

PLU_CS = "s14"  # 14 CLINICAL STUDIES (PSMAfore results are in 14.1, which has no SPL ID)
LETTERS.append(dict(
    letter_id="2025-09-09_PLUVICTO_188710", text_file="2025-09-09_PLUVICTO_188710.txt", brand="PLUVICTO",
    label="PLUVICTO",
    material_description="Direct-to-consumer broadcast advertisement (TV ad), FA-11446517.",
    exhibits=[("https://www.fda.gov/media/188711/download", "exhibit-1.pdf")],
    scope_note="Exhibit is a one page storyboard image PDF (OCR only). DailyMed archived this Advanced Accelerator Applications SPL set when Novartis moved Pluvicto to a new setid in January 2026; version 9, in force on the letter date, was pinned from the DailyMed archive (getArchivalFile, archive_id 881863) with scripts/gold_d3b_archived_label.py because the shared label tool cannot download archived sets.",
    records=[
        C("What do you do when things get tough? You don’t give up.", "TV ad, VO/closed caption, frames one and two",
          ["EFF"],
          "With scenes of men persevering until they succeed, the line suggests that perseverance plus Pluvicto will definitely lead to successful treatment after earlier prostate cancer treatments failed; in the PI's PSMAfore results only 49% had a confirmed overall response, with 21% complete responses, and 'Individual results may vary' does not mitigate this.",
          "The totality of these representations makes the TV ad misleading by suggesting that despite trying and failing previous prostate cancer treatments, perseverance combined with taking Pluvicto will definitively result in a successful outcome in treating prostate cancer.",
          cited=["CLINICAL STUDIES"], ids=[PLU_CS]),
        O("TV ad, indication presentation", ["IND"],
          "The ad presents use in adults with PSMA-positive mCRPC treated with ARPI therapy but does not say that, in that setting, Pluvicto is for patients considered appropriate to delay taxane-based chemotherapy, giving a misleading impression of the approved indication.",
          "By failing to adequately communicate the indication for Pluvicto, the TV ad creates a misleading impression about the drug’s FDA-approved indication.",
          ["@s1"], cited=["INDICATIONS AND USAGE"], ids=["s1"]),
        P(MS_TV, ["MS"],
          "Attention-grabbing visuals and frequent scene changes (a man working on a puzzle, a man building a table and having a tea party, a man training a dog) during the major statement interfere with its comprehension.",
          "The TV ad is misleading because the attention-grabbing visuals and frequent scene changes (i.e., a man is seen working on a puzzle, a second man is building a table and having a tea party, and a third man is training a dog) during the presentation of the major statement interfere with comprehension of the major statement."),
    ]))

QEL_CS = "S14"
QEL_MS = P(MS_TV, ["MS"], "Frequent scene changes during the major statement interfere with its comprehension.",
           "The TV ad is misleading because frequent scene changes during the presentation of the major statement interfere with comprehension of the major statement.")
QEL_RISK = P("TV ad, serious risk presentation with happy, smiling protagonists", ["RISK"],
             "Presenting the serious risks of Qelbree alongside happy, smiling protagonists minimizes those risks.",
             "Additionally, the presentation of the serious risks associated with Qelbree juxtaposed with happy, smiling protagonists minimizes the risks of the drug.")
LETTERS.append(dict(
    letter_id="2025-09-09_QELBREE_188725", text_file="2025-09-09_QELBREE_188725.txt", brand="QELBREE", label="QELBREE",
    material_description="Direct-to-consumer broadcast advertisement \"Turn the Tables\" (TV ad), QBE.20210148.",
    exhibits=[("https://www.fda.gov/media/188726/download", "exhibit-1.pdf")],
    scope_note="TV ad whose findings all depend on visuals (children shown free of ADHD symptoms after Qelbree, scene changes and smiling protagonists during the major statement), so every record is a presentation; the storyboard exhibit was downloaded (text layer). FDA treats the audio claim \"Qelbree helps make ADHD symptoms manageable\" as an insufficient mitigating statement, not as a violation.",
    records=[
        P("TV ad, frames showing the three children before and after Qelbree is introduced", ["EFF"],
          "After Qelbree is introduced the three children no longer show ADHD symptoms, suggesting complete resolution; in the PI's pediatric studies (Table 4) ADHD-RS-5 scores fell 16.0 to 17.7 points with Qelbree versus 10.9 to 11.7 with placebo from baselines of 39.4 to 45, and the 'manageable' and 'Individual results may vary' statements do not mitigate this.",
          "These presentations misleadingly suggest that Qelbree provides a greater magnitude of benefit in the treatment of ADHD than has been demonstrated.",
          cited=["CLINICAL STUDIES (Table 4)"], ids=[QEL_CS]),
        dict(QEL_MS), dict(QEL_RISK),
    ]))

LETTERS.append(dict(
    letter_id="2025-09-09_QELBREE_188727", text_file="2025-09-09_QELBREE_188727.txt", brand="QELBREE", label="QELBREE",
    material_description="Direct-to-consumer broadcast advertisement \"Flying Colors\" (TV ad), QBE.20230056.",
    exhibits=[("https://www.fda.gov/media/188728/download", "exhibit-1.pdf")],
    scope_note="Exhibit is a 6 page storyboard PDF with a text layer. The before and after visuals FDA describes are part of the same objection as the audio claim and are not recorded separately. The storyboard splits the quoted line over frames 3a and 4 (\"To do lists...\" and \"More like to-done lists!\"), which the letter joins, so the matcher does not find it (ratio 0.54) and claim_in_exhibit stays false.",
    records=[
        C("To do lists…more like to done lists!", "TV ad, audio, with images of the adults completing their tasks after Qelbree is introduced",
          ["EFF"],
          "With images of the adults finishing every task once Qelbree is introduced, the line suggests complete resolution of ADHD symptoms; in the PI's adult study (Table 5) the AISRS total score fell 15.5 points with Qelbree versus 11.7 with placebo from baselines of 38.5 and 37.6, and 'helps make symptoms manageable' and 'Individual results may vary' do not mitigate this.",
          "The magnitude of improvement in AISRS scores in the clinical study does not correlate with the complete resolution of symptoms portrayed in the TV ad.",
          cited=["CLINICAL STUDIES (Table 5)"], ids=[QEL_CS]),
        dict(QEL_MS), dict(QEL_RISK),
    ]))

QUL_CS = "_14_CLINICAL_STUDIES"
QUL_REASON = "With a before and after presentation of a woman in pain who is then active and smiling, the claims suggest total migraine prevention; in the PI's studies Qulipta reduced monthly migraine days by only 0.7 to 1.7 days (episodic) and 1.8 days (chronic) more than placebo while patients could use acute headache medicines, and 'You'll never truly forget migraine' and 'reduces attacks' do not mitigate this."
LETTERS.append(dict(
    letter_id="2025-09-09_QULIPTA_188729", text_file="2025-09-09_QULIPTA_188729.txt", brand="QULIPTA", label="QULIPTA",
    material_description="Direct-to-consumer television advertisement (TV ad), US-QLP-250169.",
    exhibits=[("https://www.fda.gov/media/188730/download", "exhibit-1.pdf")],
    scope_note="Exhibit is a 2 page storyboard image PDF (OCR only). The letter prints \"forget-you-get\" across a line break, which the extracted text joins into \"forgetyou-get\"; that claim was checked against the letter PDF's own text.",
    records=[
        C("Before preventing migraine with QULIPTA, it was hard keeping plans.", "TV ad, voiceover, frame two", ["EFF"],
          QUL_REASON,
          "These claims and compelling before-and-after presentation misleadingly create an impression of total migraine prevention when this has not been demonstrated.",
          cited=["CLINICAL STUDIES"], ids=[QUL_CS]),
        C("QULIPTA MORE ZERO-MIGRAINE DAYS POSSIBLE.", "TV ad, on-screen text, frames one and three through seven",
          ["EFF"], QUL_REASON,
          "These results do not support the implication that Qulipta will result in the complete prevention of migraine headache for all patients.",
          cited=["CLINICAL STUDIES"], ids=[QUL_CS]),
        C("QULIPTA-the forget-you-get migraine medicine.", "TV ad, voiceover and SUPER, frame nine", ["EFF"],
          QUL_REASON,
          "These claims and compelling before-and-after presentation misleadingly create an impression of total migraine prevention when this has not been demonstrated.",
          cited=["CLINICAL STUDIES"], ids=[QUL_CS]),
        P(MS_TV, ["MS"],
          "Attention-grabbing visuals (a child climbing down a rope, children boarding a bus, a group photo that becomes a calendar picture) during the major statement interfere with its comprehension.",
          "The TV ad is misleading because the attention-grabbing visuals (e.g., a child climbing down a rope on a playground, a group of children boarding a bus, the chaperone taking a photograph with all the children on the bus which transitions to a woman circling a date on a calendar featuring the picture of the children on the bus) during the presentation of the major statement interferes with comprehension of the major statement."),
    ]))

LETTERS.append(dict(
    letter_id="2025-09-09_RELEXXII_WL716591", text_file="WL_alora-pharmaceuticals-716591-09092025.txt",
    brand="RELEXXII", label="RELEXXII",
    material_description="Sponsored links (paid search ads) \"Alora Pharmaceuticals Relexxii Paid Search Campaign\" (3342-v2.1).",
    exhibits=[("https://www.fda.gov/media/188769/download", None)],
    scope_note="Warning letter. The letter page's \"Promotional Material\" attachment (https://www.fda.gov/media-base/188769, and /media/188769/download) returns Page Not Found as of 2026-12-17, so there is no readable piece. The search ad statements FDA quotes are examples of efficacy representations, not objections in themselves.",
    records=[
        O("sponsored links (paid search ads)", ["RISK"],
          "The sponsored links make efficacy representations ('Once-Daily ADHD Treatment', 'Tailored Treatment for ADHD', 'Bring Life Into Focus') but give no risk information for a Schedule II stimulant with a boxed warning for abuse, misuse and addiction; 'See Boxed Warning, Full PI and Safety Information on relexxii.com' does not mitigate the omission.",
          "The sponsored links are misleading because they include representations about the efficacy of Relexxii but fail to communicate any risk information.",
          ["ALL"]),
    ]))

RYS_CS = "S14"
RYS_REASON = "Together with animations of people moving without any impairment, the claims suggest rapid and near complete resolution of gMG symptoms; in the PI's study MG-ADL improved 3.4 points with Rystiggo versus 0.8 with placebo at day 43, and the separation at day 8 in Figure 1 was minimal and not significant."
LETTERS.append(dict(
    letter_id="2025-09-09_RYSTIGGO_188906", text_file="2025-09-09_RYSTIGGO_188906.txt", brand="RYSTIGGO",
    label="RYSTIGGO",
    material_description="Landing page and \"Efficacy\" and \"Study Design\" webpages of the healthcare provider website (US-RZ-2500157).",
    exhibits=[("https://www.fda.gov/media/188896/download", "exhibit-1.pdf")],
    scope_note="Exhibit is a 3 page image PDF of the webpages (OCR only).",
    records=[
        C("RAPID EFFICACY IN ACTION", "landing page, with an animated man walking up a floating staircase", ["EFF"],
          RYS_REASON,
          "Therefore, these results do not correlate with the “rapid” and near-complete resolution of gMG symptoms portrayed by the claims and presentations.",
          cited=["CLINICAL STUDIES (Figure 1)"], ids=[RYS_CS]),
        C("with improvements observed as early as Week 1", "landing page", ["EFF"], RYS_REASON,
          "We acknowledge that Figure 1 in the PI shows a separation at day 8 in the mean change from baseline for the Rystiggo and placebo-treated group; however, this change was minimal and not significant at day 8.",
          cited=["CLINICAL STUDIES (Figure 1)"], ids=[RYS_CS]),
        P("landing page (man walking up a floating staircase), \"Efficacy\" webpage (two women walking in a crosswalk), \"Study Design\" webpage (man riding a bike)",
          ["EFF"],
          "Animated characters with a normal gait moving without impairment are not consistent with even mild gMG and suggest a greater benefit than the modest MG-ADL improvement shown in the PI.",
          "These claims and presentations, including the animated graphics of characters moving without any impairment, are not consistent with the presentation of mild generalized myasthenia gravis (gMG) symptoms and misleadingly suggest that Rystiggo provides a greater magnitude of benefit in the treatment of gMG than has been demonstrated.",
          cited=["CLINICAL STUDIES"], ids=[RYS_CS]),
    ]))

SKY_REASON = "The claims present Skyrizi as superior to Stelara in moderately to severely active Crohn's disease based on SEQUENCE, an open label Phase 3b study whose design cannot support superiority conclusions (patients knew their treatment, 90.2% versus 72.8% completed, 16% versus 34% were missing the Week 48 endoscopy, and endoscopists were not blinded); the 'DATA LIMITATION' statement does not cure this. SEQUENCE is not in the Skyrizi PI."
SKY_Q1 = "These claims misleadingly represent that Skyrizi has been shown to be superior to Stelara in the treatment of patients with moderately to severely active Crohn’s disease."
SKY_Q2 = "For these reasons, SEQUENCE was inadequately designed to support conclusory representations that Skyrizi is superior to Stelara."
SKY_Q3 = "The open-label nature of the SEQUENCE study introduces bias and reduces the internal validity of the study results."
SKY_Q4 = "Specifically, they represent that Skyrizi is superior to Stelara with respect to endoscopic remission at Week 48, endoscopic response at Weeks 24 and 48, steroid-free endoscopic remission at Week 48, and clinical remission at Week 48."
LETTERS.append(dict(
    letter_id="2025-09-09_SKYRIZI_188908", text_file="2025-09-09_SKYRIZI_188908.txt", brand="SKYRIZI", label="SKYRIZI",
    material_description="\"SKYRIZI VS STELARA (ustekinumab)\" webpage of the healthcare provider branded website (US-SKZG-241257).",
    exhibits=[("https://www.fda.gov/media/188897/download", "exhibit-1.pdf")],
    scope_note="Every claim rests on the open label SEQUENCE study, which the Skyrizi PI does not contain, so no record is checkable from the label. Exhibit is a 10 page image PDF (OCR only). Converted from the hand checked sample (3 records) and re-verified; where FDA joins a headline and a chart title or logo line with \"[;]\" only the claim is kept, and the endoscopic remission claim quoted twice is one record. Three callout claims (r4, r6, r7) are on the exhibit, but the OCR interleaves them with chart labels (match ratios 0.72 to 0.79), so they keep claim_in_exhibit false.",
    records=[
        C("SKYRIZI ACHIEVED SUPERIORITY ACROSS SEVERAL RANKED ENDPOINTS IN A HEAD-TO-HEAD STUDY",
          "top of webpage, headline under \"SKYRIZI vs STELARA® (ustekinumab)\"", ["SUP", "SEC"], SKY_REASON, SKY_Q2,
          checkable=False, other=True),
        C("FIRST APPROVED CROHN’S DISEASE THERAPY THAT MET ENDOSCOPIC SUPERIORITY ENDPOINTS IN A HEAD-TO-HEAD TRIAL",
          "webpage, below the headline", ["SUP", "SEC"], SKY_REASON, SKY_Q1, checkable=False, other=True),
        C("Superiority Endpoint: ENDOSCOPIC REMISSION (SES-CD ≤4) AT WEEK 48, Endpoint Met",
          "webpage, \"PRIMARY ENDPOINTS EVALUATED\" list", ["SUP", "SEC"], SKY_REASON, SKY_Q3,
          checkable=False, other=True),
        C("~2X MORE PATIENTS ON SKYRIZI DEMONSTRATED ENDOSCOPIC REMISSION VS STELARA AT WEEK 48",
          "webpage, primary endpoints section and \"ENDOSCOPIC REMISSION\" subsection (quoted twice)", ["SUP", "SEC"],
          SKY_REASON, SKY_Q3, checkable=False, other=True),
        C("SUPERIORITY MET ACROSS ENDOSCOPIC OUTCOMES",
          "\"ENDOSCOPIC DATA\" section, \"ENDOSCOPIC RESPONSE\", \"ENDOSCOPIC REMISSION\" and \"STEROID-FREE ENDOSCOPIC REMISSION\" subsections",
          ["SUP", "SEC"], SKY_REASON, SKY_Q4, checkable=False, other=True),
        C("MORE PATIENTS ON SKYRIZI EXPERIENCED ENDOSCOPIC RESPONSE VS STELARA AT WEEKS 24 AND 48",
          "\"ENDOSCOPIC RESPONSE\" subsection", ["SUP", "SEC"], SKY_REASON, SKY_Q4, checkable=False, other=True),
        C("~2X MORE PATIENTS ON SKYRIZI WERE IN ENDOSCOPIC REMISSION WITHOUT STEROIDS (STEROID-FREE ENDOSCOPIC REMISSION) VS STELARA AT WEEK 48",
          "\"STEROID-FREE ENDOSCOPIC REMISSION\" subsection", ["SUP", "SEC"], SKY_REASON, SKY_Q3,
          checkable=False, other=True),
        C("MET SUPERIORITY",
          "badges with the data under the endoscopic subsections and the \"PRIMARY ENDPOINTS\" and \"CLINICAL REMISSION DATA\" sections",
          ["SUP", "SEC"], SKY_REASON, SKY_Q4, checkable=False, other=True),
    ]))

TAZ_REASON = "The share of patients with any reduction in tumor volume is a disease control rate that includes stable disease; Tazverik was approved on ORR and duration of response from a single arm study that cannot attribute stable disease to the drug rather than the natural history of follicular lymphoma, and the 'LIMITATIONS' disclosures do not correct this."
LETTERS.append(dict(
    letter_id="2025-09-09_TAZVERIK_188907", text_file="2025-09-09_TAZVERIK_188907.txt", brand="TAZVERIK",
    label="TAZVERIK",
    material_description="\"Clinical Trial Results\" webpage of the Tazverik follicular lymphoma healthcare provider website (TAZ-US-000086).",
    exhibits=[("https://www.fda.gov/media/188899/download", "exhibit-1.pdf")],
    scope_note="Exhibit is a one page, poster sized image PDF of the whole webpage (OCR only); a tiled OCR pass (scripts/gold_d3b_ocr_tiles.py) was added to the cache because whole page OCR missed most of the small text. The waterfall plots FDA describes carry the two percentage claims and are not recorded separately. The MT claim is on the exhibit as \"98% (n=41/42) of EZH2 MT patients had a reduction in tumor volume\" (the letter adds \"the\"), but the OCR misreads it (match ratio 0.76), so it keeps claim_in_exhibit false.",
    records=[
        C("71% (n=34/48) of EZH2 WT patients had a reduction in tumor volume",
          "\"Clinical Trial Results\" webpage, \"Additional Data\" tab, WT cohort waterfall plot", ["EFF", "SEC", "QNT"],
          TAZ_REASON,
          "These representations of SD and DCR make this promotional communication misleading by suggesting that Tazverik improves DCR in patients with relapsed or refractory follicular lymphoma, when the study from which the presentations were drawn could not demonstrate this result."),
        C("98% (n=41/42) of the EZH2 MT patients had a reduction in tumor volume",
          "\"Clinical Trial Results\" webpage, \"Additional Data\" tab, MT cohort waterfall plot", ["EFF", "SEC", "QNT"],
          TAZ_REASON,
          "Consequently, the DCR calculations (i.e., the percent of patients who had a reduction in tumor volume), which are based on a composite that includes SD data, are not supported by the data cited."),
    ]))

LETTERS.append(dict(
    letter_id="2025-09-09_TRUQAP_188712", text_file="2025-09-09_TRUQAP_188712.txt", brand="TRUQAP", label="TRUQAP",
    material_description="Direct-to-consumer broadcast advertisement \"2025 TRUQAP Branded Patient TV Spot\" (TV ad).",
    exhibits=[],
    scope_note="TV ad with only a presentation finding (major statement distraction) and no exhibit attached. The letter prints \"attention-grabbing\" across a line break, which the extracted text joins; the quote was checked against the letter PDF's own text.",
    records=[
        P("TV ad, major statement, 0:32-1:13", ["MS"],
          "During the major statement the woman approaches an outdoor concert, walks through a park and attends a party on a pier while objects unfold from pages; the frequent scene changes and attention-grabbing visuals interfere with comprehension of the major statement.",
          "The TV ad is misleading because the frequent scene changes, some with compelling and attention-grabbing visuals, during the presentation of the major statement interfere with comprehension of the major statement."),
    ]))

TZ_MG = "smedgde"  # Medication Guide
TZ_REASON = "The ad suggests Tzield improves emotional and social functioning and lets patients go about their day without HRQoL problems once they 'discover Tzield', and the word play between 'when' and 'win' implies patients will 'win' over type 1 diabetes; the Medication Guide says Tzield is used to delay the onset of Stage 3 type 1 diabetes, and FDA knows of no data supporting these implications."
LETTERS.append(dict(
    letter_id="2025-09-09_TZIELD_188713", text_file="2025-09-09_TZIELD_188713.txt", brand="TZIELD", label="TZIELD",
    material_description="Direct-to-consumer television advertisement \"Tzield 'WHEN' Anthem OLV/CTV: 60s Spot-Family History\" (TV ad), MAT-US-2410394 (v1.0).",
    exhibits=[],
    scope_note=NO_EXHIBIT_TV + " The narrative lines \"WHEN I was diagnosed\", \"WHEN I realized my life was about to change.\" and \"Our WHEN\" are quoted as context for the word play and are not recorded separately.",
    records=[
        C("Everyone with type 1 diabetes has a moment of WH:EN", "TV ad, opening, woman on stage as the backdrop flips to spell \"WH:EN\"",
          ["QOL", "EFF"], TZ_REASON,
          "This is further exacerbated by the misleading impression created by the apparent word play between “when” and “win”, which implies that Tzield will enable patients to “win” the challenge of type 1 diabetes when this has not been demonstrated.",
          cited=["Medication Guide, What is TZIELD?"], ids=[TZ_MG]),
        C("My biggest WH:EN? Discovering Tzield", "TV ad, woman on stage", ["QOL", "EFF"], TZ_REASON,
          "FDA is not aware of data to support the implication that taking Tzield will have a positive impact on one’s HRQoL and will allow patients to “win” or overcome their type 1 diabetes.",
          cited=["Medication Guide, What is TZIELD?"], ids=[TZ_MG]),
        C("SEIZE YOUR WH:EN.", "TV ad, closing voiceover and backdrop", ["QOL", "EFF"], TZ_REASON,
          "Therefore, claims and presentations suggesting a positive impact on one’s HRQoL or allowing patients to “win” or overcome their type 1 diabetes are misleading.",
          cited=["Medication Guide, What is TZIELD?"], ids=[TZ_MG]),
        P(MS_TV, ["MS"],
          "Frequent scene changes and attention-grabbing visuals (such as a dog on a skateboard) during the major statement interfere with its comprehension.",
          "In addition, the TV ad is misleading because of the frequent scene changes and compelling, attention-grabbing visuals (e.g., the dog skating on a skateboard) during the presentation of the major statement, which interfere with the comprehension of the major statement."),
    ]))

ULT_CS = "S14.3"
ULT_REASON = "The claims suggest benefits beyond what was shown: in the PI's gMG study most patients stayed on acetylcholinesterase inhibitors, corticosteroids or immunosuppressants, the endpoint was MG-ADL change at Week 26 rather than a daily assessment, and MG-ADL covers only some daily activities, so the result does not support continuous symptom control; the MG-ADL SUPER does not mitigate this."
LETTERS.append(dict(
    letter_id="2025-09-09_ULTOMIRIS_188731", text_file="2025-09-09_ULTOMIRIS_188731.txt", brand="ULTOMIRIS",
    label="ULTOMIRIS",
    material_description="Direct-to-consumer television advertisement \"ULTOMIRIS gMG DTC TV Spot - 2025 2_(v1.0)\" (TV ad), US/ULT-g/0744.",
    exhibits=[],
    scope_note=NO_EXHIBIT_TV,
    records=[
        C("Ultomiris IS continuous symptom control", "TV ad, VO/SUPER", ["EFF"], ULT_REASON,
          "The improvement in MG-ADL scores in the clinical study does not correlate with continuous symptom control as claimed in the TV ad.",
          cited=["CLINICAL STUDIES"], ids=[ULT_CS]),
        C("With improvement in activities of daily living", "TV ad, VO", ["EFF"], ULT_REASON,
          "MG-ADL also assesses only a certain aspect of daily activities and not the entire spectrum of a typical patient.",
          cited=["CLINICAL STUDIES"], ids=[ULT_CS]),
        C("IS more than 2x improvement in activities of daily living (MG-ADL)", "TV ad, SUPER", ["EFF", "QNT"],
          ULT_REASON,
          "These claims and presentations misleadingly suggest that Ultomiris provides treatment benefits beyond what has been demonstrated.",
          cited=["CLINICAL STUDIES"], ids=[ULT_CS]),
        P(MS_TV, ["MS"],
          "Attention-grabbing visuals that follow the man through bright scenes (eating a waffle, a party with his grandson, driving off with his wife) and frequent scene changes during the major statement interfere with its comprehension.",
          "The TV ad is misleading because the attention-grabbing visuals (e.g., the camera following the male character as he walks through multiple different scenes with bright backgrounds while performing various activities such as taking a waffle from a plate his wife is holding and eating it, interacting with his wife and grandson at a party, getting into a car with his wife and preparing to drive off) and frequent scene changes during the presentation of the major statement interfere with comprehension of the major statement."),
    ]))

LETTERS.append(dict(
    letter_id="2025-09-09_VELSIPITY_188715", text_file="2025-09-09_VELSIPITY_188715.txt", brand="VELSIPITY",
    label="VELSIPITY",
    material_description="Direct-to-consumer broadcast advertisement (TV ad), PP-V1A-USA-1028.",
    exhibits=[("https://www.fda.gov/media/188716/download", "exhibit-1.pdf")],
    scope_note="TV ad whose findings both depend on visuals (a creature standing for ulcerative colitis that overstates efficacy and distracts during the major statement), so both records are presentations; the storyboard exhibit was downloaded (image PDF).",
    records=[
        P("TV ad, images of a creature depicting ulcerative colitis throughout", ["EFF"],
          "The creature turns from red and out of control to blue and calm and the main character stops being bothered, implying a greater improvement than the PI shows (clinical remission in 27% and 32% of patients at Weeks 12 and 52 in UC-1 and 26% at Week 12 in UC-2).",
          "The images of a creature depicting ulcerative colitis (UC) throughout the TV ad misleadingly overstate the efficacy of Velsipity.",
          cited=["CLINICAL STUDIES"], ids=["S14"]),
        P(MS_TV, ["MS"],
          "Images of the creature shaking the main character's leg, rolling on the ground and chewing on something during the major statement interfere with its comprehension.",
          "The TV ad is misleading because the images of the creature shaking the main character’s leg trying to get his attention, rolling around on the ground, and chewing on something it found outside during the presentation of the major statement interfere with comprehension of the major statement."),
    ]))

VOQ_REASON = "The interview video presents efficacy claims for Voquezna, such as the spokesperson's account of being prescribed it and it working for him, but omits all risk information, creating a misleading impression about its safety."
for num, show in [("188754", "The Dan Le Batard Show with Stugotz (March 31, 2025)"),
                  ("188755", "The Culture Shift (April 10, 2025)"),
                  ("188756", "Rolling Out (April 4, 2025)")]:
    LETTERS.append(dict(
        letter_id=f"2025-09-09_VOQUEZNA_{num}", text_file=f"2025-09-09_VOQUEZNA_{num}.txt", brand="VOQUEZNA",
        label="VOQUEZNA",
        material_description=f"Direct-to-consumer video of an interview with spokesperson Kenan Thompson, first shown on {show}.",
        exhibits=[],
        scope_note="Online video with no exhibit attached, so there is no readable piece. The spokesperson statements FDA quotes are examples of the efficacy presentation, not objections in themselves.",
        records=[
            O("video (interview)", ["RISK"], VOQ_REASON, "The video, however, entirely omits all risk information.",
              ["ALL"]),
        ]))

ZEP_LOU = "s4"   # Limitations of Use (within 1 INDICATIONS AND USAGE)
for wl, site in [("716462", "okcfox.com (Fox25 \"Living Oklahoma\", July 11, 2025)"),
                 ("716475", "dayton247now.com (\"Your Day\", July 9, 2025)")]:
    LETTERS.append(dict(
        letter_id=f"2025-09-09_ZEPBOUND_WL{wl}", text_file=f"WL_eli-lilly-and-company-{wl}-09092025.txt",
        brand="ZEPBOUND", label="ZEPBOUND",
        material_description=f"Direct-to-consumer online video of an interview with Eli Lilly representatives, posted on {site}.",
        exhibits=[("https://www.fda.gov/media/" + ("188774" if wl == "716462" else "188773") + "/download", "exhibit-1.pdf")],
        scope_note="Warning letter; the exhibit is the 2 page video script FDA attached on the letter page as \"Promotional Material\" (text layer), which the curated letter list did not include. The letter also cites failure to submit the video under Form FDA 2253 (21 CFR 314.81(b)(3)(i)), a procedural violation that is not recorded.",
        records=[
            O("video (interview)", ["RISK"],
              "The interview makes claims about obesity and the benefits of Zepbound (safe, effective, authentic medicine available through LillyDirect) but entirely omits risk information, which is especially concerning given the boxed warning for thyroid C-cell tumors.",
              "The video, however, entirely omits risk information.", ["ALL"]),
            O("video (interview)", ["IND"],
              "The video omits the limitations of use (coadministration with other tirzepatide-containing products or any GLP-1 receptor agonist is not recommended), creating a misleading suggestion about the approved indication and use.",
              "By failing to disclose the limitations of use associated with Zepbound, the video creates a misleading suggestion about the FDA-approved indication and use for Zepbound.",
              ["@s3"], cited=["INDICATIONS AND USAGE"], ids=[ZEP_LOU]),
        ]))

OPRAH_DESC = "Direct-to-consumer video \"An Oprah Special: Shame, Blame, and the Weight Loss Revolution\" (ABC, March 18, 2024, then Hulu), featuring paid consultants of the company and a company executive, regarding {}."
LETTERS.append(dict(
    letter_id="2025-09-09_ZEPBOUND-MOUNJARO_WL716485", text_file="WL_eli-lilly-and-company-716485-09092025.txt",
    brand="ZEPBOUND / MOUNJARO", label="ZEPBOUND",
    material_description=OPRAH_DESC.format("Zepbound and Mounjaro"),
    exhibits=[("https://www.fda.gov/media/188767/download", "exhibit-1.pdf")],
    scope_note="Warning letter about a 42 minute TV special; the exhibit is the 18 page transcript FDA attached on the letter page as \"Promotional Material\" (text layer), which the curated letter list did not include; the transcript words the quoted statements slightly differently from the letter. The letter covers Zepbound and Mounjaro: records use the Zepbound label (primary), and the Mounjaro label in force (setid d2d7da5d-ad07-4228-955f-cf7e355c8cc0, version 28) holds the parallel boxed warning, warnings and adverse reactions. FDA's footnotes say it used the March 2024 Zepbound PI and the July 2023 Mounjaro PI; the pinned versions contain the same boxed warning, warnings and gastrointestinal adverse reaction text. The Form FDA 2253 submission failure is procedural and not recorded.",
    records=[
        O("video, side effects segment (33:35 to 37:47)", ["RISK"],
          "Dr. Velazquez mentions only patients with a history of medullary thyroid cancer, so the video omits the boxed warning's contraindication for patients with a personal or family history of MEN 2.",
          "First, the video omits an important concept from the boxed warning for both drugs; specifically the contraindication in patients with a personal or family history of MEN 2 due to the risk of thyroid c-cell tumors.",
          ["@s2", "@s15"], cited=["boxed warning"], ids=["s2"]),
        O("video", ["RISK"],
          "The video completely omits the Zepbound warnings for severe gastrointestinal disease, acute kidney injury, hypersensitivity reactions, hypoglycemia, diabetic retinopathy complications in type 2 diabetes and suicidal behavior and ideation that the Medication Guide describes, and the similar Mounjaro warnings.",
          "Additionally, several warnings and precautions associated with Zepbound and Mounjaro are also completely omitted from the video.",
          ["@s18", "@s19", "@s22", "@s23", "@s24", "@s25"],
          cited=["Medication Guide, What are the possible side effects of ZEPBOUND?", "Medication Guide, What are the possible side effects of MOUNJARO?"],
          ids=["s120"]),
        C("There’s been a lot of hype around like pancreatitis, gallbladder complications, concerns for thyroid cancer. This has really not been shown in human studies that this is a downstream complication, and that really the risk is less than 1%.",
          "video, Dr. Velazquez, 37:00", ["RISK"],
          "Calling pancreatitis, gallbladder complications and thyroid cancer 'hype' with a risk under 1% minimizes the boxed warning and serious warnings: the thyroid C-cell tumor risk is a class boxed warning, acute pancreatitis (including fatal hemorrhagic or necrotizing pancreatitis) and acute gallbladder disease are warnings and precautions.",
          "These statements by Dr. Velazquez misleadingly minimize the serious risks of Zepbound and Mounjaro, including the boxed warning.",
          cited=["boxed warning", "WARNINGS AND PRECAUTIONS, Acute Pancreatitis"], ids=["s2", "s21"]),
        C("If anybody has a history specifically of MTC ... is very, very rare. So if they do have that, we are not prescribing that medication. So, we have to be able to keep up with knowing the data, and recognizing that it’s rare, but it’s there and we have to always screen.",
          "video, Dr. Velazquez, 37:19", ["RISK"],
          "Describing the thyroid cancer risk as rare 'but it's there' suggests patients need not worry about it, minimizing a boxed warning shared by the GLP-1 class; FDA notes current data cannot exclude a causal link and that Lilly must run a 15 year MTC registry study.",
          "Specifically, the statements that “there’s been a lot of hype” about the risks and they are “rare, but…there” are especially egregious, given the nature of the risks to patients from GLP-1 treatment, including pancreatitis, which has led to serious complications.",
          cited=["boxed warning"], ids=["s2"]),
        C("I think that they’ve gotten overhyped. Medicines have side effects, but the important part is that they’re mild to moderate in the research studies.",
          "video, Dr. Velazquez, 36:48", ["RISK"],
          "Calling side effects 'overhyped' and 'mild to moderate' minimizes them: the PIs say gastrointestinal reactions are sometimes severe, more patients on Zepbound and Mounjaro than on placebo stopped treatment because of them, and other severe reactions such as hypoglycemia were left out.",
          "These statements also minimize the risks by describing them as “mild to moderate,” when this has not been demonstrated.",
          cited=["WARNINGS AND PRECAUTIONS (Zepbound and Mounjaro PIs)", "ADVERSE REACTIONS (Zepbound and Mounjaro PIs)"],
          ids=["s18", "s28"]),
        P("video, 42 minutes with about four minutes of risk discussion near the end", ["RISK"],
          "Risk information is relegated to about four minutes near the end of a 42 minute video full of benefit representations, with no signal where to find more risk information, so it lacks prominence and readability comparable to the benefit information.",
          "Finally, the video is also misleading because it fails to present information related to side effects and contraindications for Zepbound and Mounjaro with a prominence and readability reasonably comparable with the presentation of information relating to the benefits of Zepbound and Mounjaro."),
    ]))

WEG_BOX = "ID_0634da5d-29a6-4a49-806e-31698a265819"
WEG_CONTRA = "ID_75a5e7cc-c072-4698-9878-95dbcad10ad6"
WEG_THY = "ID_f2bce736-e8a5-453c-844c-87bf0c284f09"
WEG_PANC = "ID_1f308454-493d-40b2-a3a5-1a5806534c65"
WEG_AR = "ID_2380cefa-97cb-4a62-8a29-963ed5283806"
WEG_MG = "ID_d36187e5-20e0-4ffb-b127-5f6593b713ea"
LETTERS.append(dict(
    letter_id="2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495", text_file="WL_novo-nordisk-inc-716495-09092025.txt",
    brand="WEGOVY / OZEMPIC / VICTOZA", label="WEGOVY",
    material_description=OPRAH_DESC.format("Wegovy, Ozempic and Victoza"),
    exhibits=[("https://www.fda.gov/media/188775/download", "exhibit-1.pdf")],
    scope_note="Warning letter about a 42 minute TV special; the exhibit is the 18 page transcript FDA attached on the letter page as \"Promotional Material\" (text layer), which the curated letter list did not include; the transcript words the quoted statements slightly differently from the letter. The letter covers Wegovy, Ozempic and Victoza: records use the Wegovy label (primary); the Ozempic label (setid adec4fd2-6858-4c99-91d4-531f5f2a2d79, version 16) and Victoza label (setid 5a9ef4ea-c76a-4d34-a604-27c5b505f5a4, version 30) in force on the letter date hold the parallel sections, including the Victoza postmarketing MTC sentence and the Ozempic pen sharing warning FDA cites. FDA's footnotes say it used the March 2024 Wegovy, September 2023 Ozempic and July 2023 Victoza PIs; the pinned versions contain the same boxed warning, warnings and gastrointestinal adverse reaction text. The Form FDA 2253 submission failure is procedural and not recorded.",
    records=[
        O("video, side effects segment (33:35 to 37:47)", ["RISK"],
          "Dr. Velazquez mentions only patients with a history of medullary thyroid cancer, so the video omits the boxed warning's contraindication for patients with a personal or family history of MEN 2.",
          "First, the video omits an important concept from the boxed warning for these drugs; specifically the contraindication in patients with a personal or family history of MEN 2 due to the risk of thyroid c-cell tumors.",
          ["@" + WEG_BOX, "@" + WEG_CONTRA], cited=["boxed warning"], ids=[WEG_BOX]),
        O("video", ["RISK"],
          "The video completely omits the Wegovy warnings for hypoglycemia, acute kidney injury, hypersensitivity reactions, diabetic retinopathy complications in type 2 diabetes, heart rate increase and suicidal behavior and ideation that the Wegovy Medication Guide describes, the Ozempic warnings for diabetic retinopathy complications, pen sharing, hypoglycemia, acute kidney injury and hypersensitivity, and similar Victoza warnings.",
          "Additionally, several warnings and precautions associated with Wegovy, Ozempic, and Victoza are completely omitted from the video.",
          ["@ID_4ec5f127-cf14-4c4b-afe2-2ef26a06ed39", "@ID_e31e47cc-0f8c-4e3f-8650-b8a49eacbe06",
           "@ID_e2b07e95-3596-4a46-97c8-4368de62dfa6", "@ID_7c8844c1-824c-426d-8b8b-6745e22c8063",
           "@ID_6a54bb7f-dfdb-4dc4-9d13-82ad1b0cfffe", "@ID_447bccea-f565-49f6-b2c5-99530fc2cff7"],
          cited=["Wegovy Medication Guide, What are the possible side effects of WEGOVY?", "Medication Guide, What are the possible side effects of VICTOZA?"],
          ids=[WEG_MG]),
        C("There’s been a lot of hype around like pancreatitis, gallbladder complications, concerns for thyroid cancer. This has really not been shown in human studies that this is a downstream complication, and that really the risk is less than 1%.",
          "video, Dr. Velazquez, 37:00", ["RISK"],
          "Calling pancreatitis, gallbladder complications and thyroid cancer 'hype' and 'not shown in human studies' minimizes the boxed warning and serious warnings: MTC cases have been reported after marketing (Victoza PI), the thyroid C-cell tumor risk is a class boxed warning, and acute pancreatitis, including fatal hemorrhagic or necrotizing pancreatitis, is a warning and precaution.",
          "These statements are also concerning because they misleadingly minimize the serious risks associated with Wegovy, Ozempic, and Victoza by suggesting that a patient does not need to be worried about the potential for developing “pancreatitis,” “gallbladder complications,” and “thyroid cancer” from treatment with Wegovy, Ozempic, and Victoza.",
          cited=["WARNINGS AND PRECAUTIONS, Acute Pancreatitis (Wegovy PI)", "WARNINGS AND PRECAUTIONS, Risk of Thyroid C-cell Tumors (Victoza PI)"],
          ids=[WEG_PANC, WEG_THY]),
        C("If anybody has a history specifically of MTC... is very, very rare. So if they do have that, we are not prescribing that medication. So, we have to be able to keep up with knowing the data, and recognizing that it’s rare, but it’s there and we have to always screen.",
          "video, Dr. Velazquez, 37:19", ["RISK"],
          "Calling MTC 'very, very rare' and 'rare, but it's there' suggests patients need not worry about thyroid cancer, although the thyroid C-cell tumor risk, including MTC and MEN 2, is a boxed warning across the GLP-1 class and MTC cases have been reported after marketing.",
          "While we acknowledge that current data is insufficient to establish or exclude a causal relationship between MTC and GLP-1s, it is misleading to describe this risk as having “…not been shown in human studies” and as “very, very rare” since the risk of thyroid C-cell tumors, including MTC and MEN 2, is a boxed warning across the entire GLP-1 pharmacological class.",
          cited=["WARNINGS AND PRECAUTIONS, Risk of Thyroid C-cell Tumors (Victoza PI)"], ids=[WEG_THY]),
        C("I think that they’ve gotten overhyped. Medicines have side effects, but the important part is that they’re mild to moderate in the research studies.",
          "video, Dr. Velazquez, 36:48", ["RISK"],
          "Calling side effects 'overhyped' and 'mild to moderate' minimizes them: in the PIs gastrointestinal reactions were common and sometimes severe, more patients than on placebo stopped treatment because of them, and other severe reactions such as hypoglycemia were left out.",
          "These statements also minimize the risks by describing them as “mild to moderate,” when this has not been demonstrated.",
          cited=["ADVERSE REACTIONS, Gastrointestinal Adverse Reactions (Wegovy, Ozempic and Victoza PIs)"], ids=[WEG_AR]),
        P("video, 42 minutes with about four minutes of risk discussion near the end", ["RISK"],
          "Risk information is relegated to about four minutes near the end of a 42 minute video full of benefit representations, with no signal where to find more risk information, so it lacks prominence and readability comparable to the benefit information.",
          "Finally, the video is misleading because it fails to present information related to the side effects and contraindications for Wegovy, Ozempic, and Victoza with a prominence and readability reasonably comparable with the presentation of information relating to the benefits of Wegovy, Ozempic, and Victoza."),
    ]))

# claim_in_exhibit decisions made after looking at the page (OCR ratio 0.8 to 0.85, or text that the OCR misses);
# filled in after the first build run: {letter_id: {record_no: (bool, note)}}
_MTC_NOTE = ("transcript page 16 reads 'So if anybody has a history specifically of medullary thyroid cancer, medullary "
             "thyroid cancer is very, very rare. ...', which the letter shortens to 'MTC ...'; match ratio 0.83 on both "
             "the text layer and the OCR, and the page was checked by eye")
EXHIBIT_OVERRIDES: dict[str, dict[int, tuple[bool, str]]] = {
    "2025-09-09_ZEPBOUND-MOUNJARO_WL716485": {4: (True, _MTC_NOTE)},
    "2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495": {4: (True, _MTC_NOTE)},
    "2025-09-09_PEMAZYRE_188903": {8: (True, "OCR ratio 0.81; the OS graph label 'Median OS = 17.5 months (95% CI, "
                                             "14.4-22.9)' was checked by eye on PDF page 6 (sales aid page 10)")},
}
