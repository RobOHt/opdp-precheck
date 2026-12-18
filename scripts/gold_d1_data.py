"""Hand-curated gold data for part d1: OPDP letters issued 2023 to 2025, except the 9 Sep 2025 batch.

Every claim_text is copied verbatim from the letter (surrounding quotation marks and footnote markers
dropped). Every fda_quote is one verbatim sentence of the letter. Section ids were resolved in the
pinned SPL XML with `scripts/gold_tools.py sections`; omitted_risks use the pinned label's section
titles. scripts/gold_d1_build.py verifies all of it and writes the outputs.

Record keys (short names, mapped to the DESIGN.md GoldRecord fields by the build script):
  kind        claim | omission | presentation
  claim       claim_text (claims only)
  parts       optional: the claim split where the letter text is interrupted by a page break
              (footer, footnotes, header); each part must be found in order in the letter text
  loc         location as the letter gives it
  cats        categories
  why         fda_reasoning
  quote       fda_quote
  cited       label_sections_cited (as the letter names them)
  ids         label_section_ids (SPL section ids in the pinned label)
  omitted     omitted_risks (pinned label section titles, omissions only)
  checkable   checkable_from_label
  other       needs_other_reference
  exhibit_seen  unused (kept None); look checks live in EXHIBIT_SEEN at the end of this module,
              keyed by record_id, with the exhibit page(s) and the reason the OCR ratio is low
"""

import os as _os

# Public FDA inputs vendored into the repo (letter texts and the curated letter list).
R_DOMAIN = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "data", "sources")

LABELS = {
    "ADDYI": {"setid": "3819daf3-e935-2c53-c527-e1d57922f394", "version": 14, "published_date": "2025-03-21", "effective_date": "20250318", "path": "data/raw/labels/3819daf3-e935-2c53-c527-e1d57922f394/v14.xml"},
    "AUVIQ": {"setid": "6180fb40-7fca-4602-b3da-ce62b8cd2470", "version": 17, "published_date": "2024-03-15", "effective_date": "20240313", "path": "data/raw/labels/6180fb40-7fca-4602-b3da-ce62b8cd2470/v17.xml"},
    "BREZTRI": {"setid": "715433dc-cb2b-43ea-b6df-c5b4177adc6c", "version": 4, "published_date": "2022-12-08", "effective_date": "20220126", "path": "data/raw/labels/715433dc-cb2b-43ea-b6df-c5b4177adc6c/v4.xml"},
    "COBENFY": {"setid": "8f0e73bf-6025-44f6-ab64-0983322de0df", "version": 3, "published_date": "2024-10-21", "effective_date": "20240930", "path": "data/raw/labels/8f0e73bf-6025-44f6-ab64-0983322de0df/v3.xml"},
    "FABHALTA": {"setid": "a76b5845-6e21-4d3b-ad07-cd8df1b60bee", "version": 4, "published_date": "2025-03-24", "effective_date": "20250320", "path": "data/raw/labels/a76b5845-6e21-4d3b-ad07-cd8df1b60bee/v4.xml"},
    "FARXIGA": {"setid": "72ad22ae-efe6-4cd6-a302-98aaee423d69", "version": 43, "published_date": "2024-10-31", "effective_date": "20241024", "path": "data/raw/labels/72ad22ae-efe6-4cd6-a302-98aaee423d69/v43.xml"},
    "HEMADY": {"setid": "6b9cf32c-6d60-4853-bbfd-2304ffc2c129", "version": 3, "published_date": "2024-06-06", "effective_date": "20240603", "path": "data/raw/labels/6b9cf32c-6d60-4853-bbfd-2304ffc2c129/v3.xml"},
    "KISQALI": {"setid": "aaeaef94-f3f5-4367-8ea2-b181d7be2da8", "version": 19, "published_date": "2023-09-07", "effective_date": "20230824", "path": "data/raw/labels/aaeaef94-f3f5-4367-8ea2-b181d7be2da8/v19.xml"},
    "KRAZATI": {"setid": "0b8bf078-34c2-4f45-9012-38a8ac082b01", "version": 8, "published_date": "2024-07-01", "effective_date": "20240627", "path": "data/raw/labels/0b8bf078-34c2-4f45-9012-38a8ac082b01/v8.xml"},
    "LYTGOBI": {"setid": "0b1332a1-0581-4707-9bf6-1eccfa39bef4", "version": 4, "published_date": "2024-05-01", "effective_date": "20240423", "path": "data/raw/labels/0b1332a1-0581-4707-9bf6-1eccfa39bef4/v4.xml"},
    "NEXLIZET": {"setid": "3fa2108c-0300-47b8-9d34-f762af7c93c6", "version": 21, "published_date": "2025-12-08", "effective_date": "20251126", "path": "data/raw/labels/3fa2108c-0300-47b8-9d34-f762af7c93c6/v21.xml"},
    "NEXTSTELLIS": {"setid": "c5270073-d083-4109-ae4b-156986175e0a", "version": 7, "published_date": "2023-08-04", "effective_date": "20230511", "path": "data/raw/labels/c5270073-d083-4109-ae4b-156986175e0a/v7.xml"},
    "PHEXXI": {"setid": "173ff411-7227-47b0-94dc-844e1ebaf14e", "version": 6, "published_date": "2022-02-16", "effective_date": "20220211", "path": "data/raw/labels/173ff411-7227-47b0-94dc-844e1ebaf14e/v6.xml"},
    "RECORLEV": {"setid": "d4c5fead-bc4a-fb02-e053-2a95a90ae4fc", "version": 6, "published_date": "2023-06-02", "effective_date": "20230531", "path": "data/raw/labels/d4c5fead-bc4a-fb02-e053-2a95a90ae4fc/v6.xml"},
    "REXULTI": {"setid": "2d301358-6291-4ec1-bd87-37b4ad9bd850", "version": 21, "published_date": "2023-05-23", "effective_date": "20230515", "path": "data/raw/labels/2d301358-6291-4ec1-bd87-37b4ad9bd850/v21.xml"},
    "SLYND": {"setid": "db32bc55-f295-4d87-9dbb-0a2f45573dcf", "version": 5, "published_date": "2022-11-23", "effective_date": "20221122", "path": "data/raw/labels/db32bc55-f295-4d87-9dbb-0a2f45573dcf/v5.xml"},
    "SOAANZ": {"setid": "05eaa163-b6e9-438a-85f8-6a60e743d460", "version": 3, "published_date": "2024-01-19", "effective_date": "20240116", "path": "data/raw/labels/05eaa163-b6e9-438a-85f8-6a60e743d460/v3.xml"},
    "TEVIMBRA": {"setid": "08ef1e3e-496f-4b0b-94ee-fbba3cc1985a", "version": 10, "published_date": "2025-12-15", "effective_date": "20251212", "path": "data/raw/labels/08ef1e3e-496f-4b0b-94ee-fbba3cc1985a/v10.xml"},
    "TURALIO": {"setid": "7b0ec4bf-b2ac-49ee-96af-7740ad3f2e16", "version": 8, "published_date": "2025-01-20", "effective_date": "20250116", "path": "data/raw/labels/7b0ec4bf-b2ac-49ee-96af-7740ad3f2e16/v8.xml"},
    "UBRELVY": {"setid": "fd9f9458-fd96-4688-be3f-f77b3d1af6ab", "version": 21, "published_date": "2024-03-18", "effective_date": "20230601", "path": "data/raw/labels/fd9f9458-fd96-4688-be3f-f77b3d1af6ab/v21.xml"},
    "XCOPRI": {"setid": "565c2126-57ae-4e29-b443-723bbe7e2072", "version": 42, "published_date": "2025-09-22", "effective_date": "20250915", "path": "data/raw/labels/565c2126-57ae-4e29-b443-723bbe7e2072/v42.xml"},
    "XEOMIN": {"setid": "3f35d6e0-3450-4abc-a0da-cc7b277e7c6e", "version": 23, "published_date": "2024-08-22", "effective_date": "20240717", "path": "data/raw/labels/3f35d6e0-3450-4abc-a0da-cc7b277e7c6e/v23.xml"},
}


def C(claim, loc, cats, why, quote, cited=(), ids=(), checkable=True, other=False, parts=None, exhibit_seen=None):
    return dict(kind="claim", claim=claim, parts=parts, loc=loc, cats=list(cats), why=why, quote=quote,
                cited=list(cited), ids=list(ids), omitted=[], checkable=checkable, other=other,
                exhibit_seen=exhibit_seen)


def O(loc, cats, why, quote, omitted, cited=(), ids=(), checkable=True, other=False):
    return dict(kind="omission", claim=None, parts=None, loc=loc, cats=list(cats), why=why, quote=quote,
                cited=list(cited), ids=list(ids), omitted=list(omitted), checkable=checkable, other=other,
                exhibit_seen=None)


def P(loc, cats, why, quote, cited=(), ids=(), other=False):
    return dict(kind="presentation", claim=None, parts=None, loc=loc, cats=list(cats), why=why, quote=quote,
                cited=list(cited), ids=list(ids), omitted=[], checkable=False, other=other, exhibit_seen=None)


LETTERS = []

# ---------------------------------------------------------------------------------------------- 2023

# RECORLEV, 7 Jun 2023, consumer webpages
_BW = "id_link_d4c7a0b1-806e-c7c7-e053-2995a90ae339"
_R51, _R52 = "Ldc338cd0-5076-412b-b401-8ca714e425af", "Lbef450fb-e7d1-4228-9afe-4e0b4dbe189b"
_R14 = "id_link_d4c6d727-e5f4-2f48-e053-2a95a90aa668"
LETTERS.append(dict(
    letter_id="2023-06-07_RECORLEV_169419", stem="2023-06-07_RECORLEV_169419", letter_type="untitled",
    date="2023-06-07", company="Xeris Pharmaceuticals, Inc.", brand="RECORLEV", generic="levoketoconazole",
    letter_url="https://www.fda.gov/media/169419/download", material_type="consumer webpages",
    material_description='The "What is Recorlev?" and "Taking Recorlev" webpages of the Recorlev consumer website (US-REC-21-00033 [v1.0]).',
    exhibit_urls=["https://www.fda.gov/media/169418/download"], label_key="RECORLEV",
    scope_note="Exhibit is a 15 page PDF with no text layer (OCR only).",
    records=[
        C("67% of patients who moved on to the second part of the study had normal cortisol levels by the end of the study",
          '"What is Recorlev?" webpage, SONICS study presentation', ["EFF", "QNT"],
          "The PI's Clinical Studies section shows that of the 77 SONICS patients who entered the maintenance phase only 38% had normal cortisol at the end of maintenance and 21% at the end of extended evaluation; the 67% is from the end of the titration phase, not the end of the study.",
          "Therefore, suggesting that 67% of patients who “moved on to the second part of the study” had normal cortisol levels by the end of the study significantly overstates the efficacy of the product.",
          cited=["CLINICAL STUDIES"], ids=[_R14]),
        O('"What is Recorlev?" webpage, SONICS study presentation', ["EFF"],
          "The SONICS results are presented without the PI's statement that 51% of patients discontinued treatment prematurely, so the results should be interpreted with caution; omitting it keeps readers from evaluating the results.",
          "Furthermore, the presentation omits material information necessary to interpret any study results from the SONICS study (Study 2).",
          omitted=["14 CLINICAL STUDIES"], cited=["CLINICAL STUDIES"], ids=[_R14]),
        C("Recorlev - More patients (52%) who were on a stable and steady dose of Recorlev had normal cortisol levels",
          '"What is Recorlev?" webpage, LOGICS study presentation', ["EFF", "QNT"],
          "The 52% comes from the 21 patients randomized to Recorlev in the LOGICS withdrawal phase, an enriched subset of the 79 who started titration and had already tolerated and responded to the drug, so it does not represent the general experience of patients.",
          "This claim creates a misleading impression regarding the efficacy of Recorlev because it implies that the results represent the general experience of patients with the drug.",
          cited=["CLINICAL STUDIES"], ids=[_R14]),
        C("Side effects can occur with Recorlev, including some that are serious",
          '"Taking Recorlev" webpage, "Monitoring and side effects" section', ["RISK"],
          "The statement acknowledges serious side effects without any information about the boxed warnings for hepatotoxicity and QT prolongation or the specific, potentially fatal side effects, which minimizes the risks.",
          "This presentation minimizes the serious and significant risks associated with the use of Recorlev by acknowledging that “[s]ide effects can occur with Recorlev, including some that are serious,” without discussing information regarding Recorlev’s boxed warnings or specific side effects associated with the drug, including those that are potentially fatal.",
          cited=["BOXED WARNING", "WARNINGS AND PRECAUTIONS"], ids=[_BW, _R51, _R52]),
        C("Heart and liver tests before and during treatment with Recorlev will help your doctor avoid side effects",
          '"Taking Recorlev" webpage, "Monitoring and side effects" section', ["RISK"],
          "The claim suggests heart and liver tests alone let patients avoid side effects, while the PI carries boxed warnings for hepatotoxicity (fatal outcomes, liver transplantation) and QT prolongation and reports drug induced liver injury in 13% and QTcF increases over 60 msec in 14.7% of patients.",
          "Additionally, this presentation suggests that heart and liver tests alone will enable patients to “avoid” side effects altogether.",
          cited=["BOXED WARNING", "WARNINGS AND PRECAUTIONS"], ids=[_BW, _R51, _R52]),
        O('"Taking Recorlev" webpage, "INDICATION AND IMPORTANT SAFETY INFORMATION" section', ["RISK"],
          "The boxed warnings for hepatotoxicity and QT prolongation are relegated to the middle of the consolidated safety section, after the contraindications and indication, with no signal, so the page minimizes these potentially fatal risks.",
          "The overall effect of this webpage’s presentation of risk information undermines the communication of the significant and potentially fatal risks associated with Recorlev and thereby misleadingly minimizes the risks associated with the use of Recorlev.",
          omitted=["WARNING: HEPATOTOXICITY AND QT PROLONGATION", "5.1 Hepatotoxicity", "5.2 QT Prolongation"],
          cited=["BOXED WARNING"], ids=[_BW]),
    ]))

# BREZTRI AEROSPHERE, 4 Aug 2023, warning letter, HCP sales aid (no exhibit attached)
_BZ_WHY_ACM = ("The mortality presentation suggests Breztri reduces the risk of death in COPD, but all-cause mortality was one of several "
               "secondary ETHOS endpoints that cannot support conclusions after the testing hierarchy failed, and abrupt ICS withdrawal "
               "before randomization may have confounded it.")
_BZ_Q_ACM = ("These claims and presentation, in the context of a promotional communication describing the safety and efficacy of Breztri, "
             "are misleading because they suggest that Breztri treatment has been shown to have a positive impact on all-cause mortality "
             "(ACM) and reduce the risk of death in COPD patients.")
_BZ_WHY_EX = ("Showing P=0.02 suggests a statistically significant reduction in severe exacerbations versus ICS/LABA, but in the ETHOS "
              "testing strategy that comparison exceeded its critical value of 0.008 and was not statistically significant.")
_BZ_Q_EX = ("Therefore, the presentation of these claims (i.e., with a p-value of 0.02) creates the misleading impression that Breztri "
            "provides a statistically significant reduction in severe exacerbations compared to ICS/LABA by 20% when this has not been demonstrated.")
LETTERS.append(dict(
    letter_id="2023-08-04_BREZTRI-AEROSPHERE_WL664789", stem="WL_astrazeneca-pharmaceuticals-lp-664789-08042023",
    letter_type="warning", date="2023-08-04", company="AstraZeneca Pharmaceuticals LP", brand="BREZTRI AEROSPHERE",
    generic="budesonide, glycopyrrolate, and formoterol fumarate",
    letter_url="https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/warning-letters/astrazeneca-pharmaceuticals-lp-664789-08042023",
    material_type="HCP sales aid", material_description="A professional sales aid (US-68433) for BREZTRI AEROSPHERE inhalation aerosol.",
    exhibit_urls=[], label_key="BREZTRI",
    scope_note="Warning letter with no exhibit attached, and every objection rests on ETHOS trial design facts (testing hierarchy, critical values, ICS withdrawal) that the PI does not contain; the PI reports neither mortality nor severe exacerbation results.",
    records=[
        C("DIFFERENCE OBSERVED IN TIME TO ALL-CAUSE MORTALITY (OVER 52 WEEKS)", "sales aid, headline claim", ["SEC", "EFF"],
          _BZ_WHY_ACM, _BZ_Q_ACM, checkable=False, other=True),
        C("SECONDARY ENDPOINT STUDY 1: Time to all-cause mortality in the ITT population", "sales aid, graph title", ["SEC", "EFF"],
          _BZ_WHY_ACM, _BZ_Q_ACM, checkable=False, other=True),
        C("An observed relative difference with BREZTRI vs LAMA/LABA was shown in data published in 2020/2021, including in the New England Journal of Medicine",
          "sales aid, all-cause mortality presentation", ["SEC", "EFF"], _BZ_WHY_ACM, _BZ_Q_ACM, checkable=False, other=True),
        C("49% Observed relative difference with BREZTRI vs LAMA/LABA", "sales aid, all-cause mortality presentation", ["SEC", "EFF"],
          _BZ_WHY_ACM, _BZ_Q_ACM, checkable=False, other=True),
        C("In a 52-week study where patients had a history of exacerbations within the last year, BREZTRI was the ONLY triple therapy vs ICS/LABA to show a significant reduction in severe exacerbations",
          "sales aid, severe exacerbation presentation", ["EFF", "QNT"], _BZ_WHY_EX, _BZ_Q_EX, checkable=False, other=True),
        C("20% EXACERBATION REDUCTION VS ICS/LABA [;] rate ratio: 0.80[;] P=0.02", "sales aid, severe exacerbation presentation",
          ["EFF", "QNT"], _BZ_WHY_EX, _BZ_Q_EX, checkable=False, other=True),
    ]))

# SLYND, 11 Aug 2023, social media sponsored post
LETTERS.append(dict(
    letter_id="2023-08-11_SLYND_171460", stem="2023-08-11_SLYND_171460", letter_type="untitled",
    date="2023-08-11", company="Exeltis USA Inc.", brand="SLYND", generic="drospirenone",
    letter_url="https://www.fda.gov/media/171460/download", material_type="social media sponsored post",
    material_description="A Facebook sponsored post (EXS-22-64 R00) for SLYND tablets; the letter also cites failure to submit it on Form FDA 2253.",
    exhibit_urls=["https://www.fda.gov/media/171459/download"], label_key="SLYND",
    scope_note="Exhibit is a one page image PDF (OCR only). The letter refers to the May 2019 PI; the pinned DailyMed version in force on the letter date contains the same Clinical Studies bleeding data.",
    records=[
        O("post", ["RISK"],
          "The post presents benefit claims for Slynd but no risk information at all, which omits material facts about the consequences of use and misleads about safety.",
          "The post, titled “Slynd® (drospirenone),” is misleading because it presents claims and representations about the benefits of Slynd but fails to communicate any risk information.",
          omitted=["4 CONTRAINDICATIONS", "5.1 Hyperkalemia", "5.2 Thromboembolic Disorders", "5.3 Bone Loss", "5.4 Cervical Cancer",
                   "5.5 Liver Disease", "5.6 Ectopic Pregnancy", "5.7 Risk of Hyperglycemia in Patients with Diabetes",
                   "5.8 Bleeding Irregularities and Amenorrhea", "5.9 Depression"]),
        C("Offer your patients estrogen-free birth control with periods on a schedule.", "post", ["EFF"],
          "The PI shows scheduled bleeding fell from 81.2% to 26.4% (Study CF111/303) and from 98.0% to 28.4% (Study CF111/304) by Cycle 13 while 40.3% and 52.2% still had unscheduled bleeding, and the Warnings and Precautions describe bleeding irregularities, so periods on a schedule were not demonstrated.",
          "This claim is misleading because it overstates the efficacy of Slynd by claiming patients will have a “period,” or bleeding, that is predictable and “on a schedule” when this has not been demonstrated.",
          cited=["CLINICAL STUDIES", "WARNINGS AND PRECAUTIONS"], ids=["S14", "S5.8"]),
    ]))

# REXULTI, 31 Oct 2023, TV ad and display banner
_RX_WHY = ("The 62% is a relative difference that suggests patients can expect a 62% reduction in symptoms, while the PI's Table 12 "
           "shows a placebo subtracted MADRS change of -3.2 points from a mean baseline of 27 (about 11.9%) for 2 mg in Study 1, "
           "and 4.8% to 7.4% in Study 2.")
_RX_Q = "These claims overstate the efficacy of the drug by misrepresenting the efficacy profile of Rexulti."
LETTERS.append(dict(
    letter_id="2023-10-31_REXULTI_173730", stem="2023-10-31_REXULTI_173730", letter_type="untitled",
    date="2023-10-31", company="Otsuka Pharmaceutical Development and Commercialization, Inc", brand="REXULTI", generic="brexpiprazole",
    letter_url="https://www.fda.gov/media/173730/download", material_type="TV ad + display banner",
    material_description='DTC TV ad "REXULTI MDD 2023-B TV Ad - See the Signs" (11US22EBC0039) and DTC banner "2023 MDD Consumer Campaign Desktop Display Banners A" (11US23EBC0168).',
    exhibit_urls=["https://www.fda.gov/media/173731/download", "https://www.fda.gov/media/173732/download"], label_key="REXULTI",
    scope_note="Exhibits are a TV ad storyboard and a banner frame set, both PDFs with no text layer (OCR only).",
    records=[
        C("When added to an antidepressant, REXULTI was proven to reduce depression symptoms 62% more than the antidepressant alone.",
          "TV ad, voiceover, frames 8-9", ["EFF", "QNT"], _RX_WHY, _RX_Q,
          cited=["CLINICAL STUDIES, Adjunctive Treatment of Major Depressive Disorder"], ids=["S14.1"]),
        C("When added to an antidepressant, Rexulti was proven to provide a 62% greater reduction in depression symptoms",
          "banner, frame 3", ["EFF", "QNT"], _RX_WHY, _RX_Q,
          cited=["CLINICAL STUDIES, Adjunctive Treatment of Major Depressive Disorder"], ids=["S14.1"]),
        C("When added to an antidepressant, Rexulti was proven to provide a 62% greater reduction in depression symptoms vs. the antidepressant alone.",
          "banner, frame 4", ["EFF", "QNT"], _RX_WHY, _RX_Q,
          cited=["CLINICAL STUDIES, Adjunctive Treatment of Major Depressive Disorder"], ids=["S14.1"]),
    ]))

# PHEXXI, 31 Oct 2023, DTC brochure
_PX_WHY = ("The 99% rests on a per act of intercourse analysis, which is not a validated contraceptive efficacy measure and ignores the "
           "fertile window, while the PI reports a 13.7% seven cycle cumulative pregnancy rate (86% prevention) and a Pearl Index of "
           "27.5 (72.5% prevention).")
_PX_Q = "These claims create a misleading impression by overstating the efficacy of Phexxi."
LETTERS.append(dict(
    letter_id="2023-10-31_PHEXXI_173696", stem="2023-10-31_PHEXXI_173696", letter_type="untitled",
    date="2023-10-31", company="Evofem Biosciences", brand="PHEXXI", generic="lactic acid, citric acid, and potassium bitartrate",
    letter_url="https://www.fda.gov/media/173696/download", material_type="brochure",
    material_description='A direct-to-consumer brochure, "Digital Patient Brochure - April 2022" (EVFM-US-001962), for PHEXXI vaginal gel.',
    exhibit_urls=["https://www.fda.gov/media/173695/download"], label_key="PHEXXI",
    scope_note="The letter's first page is an image (read from the PDF); it holds only the introduction and background. Exhibit has no text layer (OCR only).",
    records=[
        C("And in a separate analysis 99% of pregnancies were prevented per act of sex (101 pregnancies over 24,289 acts of sex).",
          "page three of the brochure", ["EFF", "QNT"], _PX_WHY, _PX_Q),
        C("This means Phexxi prevented pregnancy 99% of the time.", "page three of the brochure", ["EFF", "QNT"], _PX_WHY, _PX_Q),
    ]))

# ---------------------------------------------------------------------------------------------- 2024

# KISQALI, 18 Jan 2024, TV ad
_KQ_WHY = ("Quality of life was an exploratory secondary PRO endpoint in MONALEESA-2 with no alpha allocation, so the data cannot show "
           "that Kisqali preserves quality of life or lets patients live well; the PI contains no quality of life data.")
LETTERS.append(dict(
    letter_id="2024-01-18_KISQALI_175584", stem="2024-01-18_KISQALI_175584", letter_type="untitled",
    date="2024-01-18", company="Novartis Pharmaceuticals Corporation", brand="KISQALI", generic="ribociclib",
    letter_url="https://www.fda.gov/media/175584/download", material_type="TV ad",
    material_description='DTC broadcast advertisement "KISQALI_MBC_Long Live-Post Meno_US_11.22".',
    exhibit_urls=["https://www.fda.gov/media/175585/download"], label_key="KISQALI",
    scope_note="Quality of life claims rest on MONALEESA-2 design facts (exploratory PRO endpoint, no alpha allocation, assessment schedule) that the PI does not contain, and the overall survival finding is about SUPER reading speed and competing visuals; nothing is checkable from the PI alone.",
    records=[
        C("And KISQALI helps preserve quality of life so you’re not just living, you’re living well.",
          "TV ad, voiceover, frames eight and nine", ["QOL", "SEC"], _KQ_WHY,
          "The PRO data in the cited references are, therefore, considered exploratory (i.e., hypothesis generating), and they do not, as you have claimed, demonstrate that Kisqali “helps preserve quality of life” or that it supports patients “living well.”",
          checkable=False, other=True),
        C("PRESERVES QUALITY OF LIFE", "TV ad, graphic, frames eight and nine", ["QOL", "SEC"], _KQ_WHY,
          "The PRO data in the cited references are, therefore, considered exploratory (i.e., hypothesis generating), and they do not, as you have claimed, demonstrate that Kisqali “helps preserve quality of life” or that it supports patients “living well.”",
          checkable=False, other=True),
        C("At a 26-month check-in, median time to worsening of at least 10% in quality of life score was 27.7 months with KISQALI + letrozole vs 27.6 months with placebo + letrozole.",
          "TV ad, SUPER, frame nine", ["QOL", "SEC"],
          "The 26 month quality of life data come from an exploratory analysis with infrequent assessments, a seven day recall, an unvalidated 10% deterioration threshold, possible confounding and missing data after discontinuation, so they cannot support a quality of life benefit.",
          "The presentation of these data creates a misleading impression regarding the benefits of Kisqali because of the significant limitations to the PRO analysis performed in the MONALEESA-2 trial.",
          checkable=False, other=True),
        P("TV ad, SUPER at the bottom of frames seven and eight", ["EFF"],
          "The overall survival SUPER that qualifies the live longer claims shows 48 words in about 5 seconds (576 words per minute) while competing audio, music, scene changes and larger graphics play, so viewers cannot read the material information.",
          "However, the presentation of the SUPER is undermined by multiple, competing presentational aspects that distract the viewer from material information about the benefits of Kisqali and, therefore, creates a misleading impression about the drug’s efficacy."),
    ]))

# AUVI-Q, 17 Jul 2024, influencer Instagram post
LETTERS.append(dict(
    letter_id="2024-07-17_AUVI-Q_180350", stem="2024-07-17_AUVI-Q_180350", letter_type="untitled",
    date="2024-07-17", company="Kaleo, Inc.", brand="AUVI-Q", generic="epinephrine injection, USP",
    letter_url="https://www.fda.gov/media/180350/download", material_type="influencer Instagram post",
    material_description="A paid partnership Instagram post by Brittany Mahomes (video CM-US-AQ-3329 hosted in text post CM-US-AQ-3336) for AUVI-Q.",
    exhibit_urls=["https://www.fda.gov/media/180349/download", "https://www.fda.gov/media/180362/download"], label_key="AUVIQ",
    scope_note="Two exhibits: the post as a one page image PDF (downloaded, OCR only) and the video portion as MP4 (not downloaded).",
    records=[
        O("post (video and text portions)", ["RISK"],
          "The post makes efficacy claims for Auvi-Q but omits all risk information; a link to the safety information does not cure the omission.",
          "The post is misleading because it presents efficacy claims for Auvi-Q but fails to communicate any risk information.",
          omitted=["5.1 Emergency Treatment", "5.2 Injection-Related Complications", "5.3 Serious Infections at the Injection Site",
                   "5.4 Allergic Reactions Associated with Sulfite", "5.5 Disease Interactions"]),
    ]))

# KRAZATI, 1 Aug 2024, HCP webpage
_KZ_WHY_DCR = ("KRYSTAL-1 was a single arm trial that supported approval on ORR (CR plus PR) and DOR; without a comparator, stable "
               "disease cannot be attributed to the drug, so DCR and depth of response figures that include stable disease are not supported.")
_KZ_Q_DCR = ("This presentation misleadingly suggests that Krazati improves DCR and “depth of response” in patients with KRAS G12C-mutated "
             "locally advanced or metastatic NSCLC based on a composite of CR, PR, and SD, even though the study was not designed to demonstrate this.")
_KZ_WHY_TTE = ("PFS and OS are time to event endpoints that are uninterpretable in a single arm trial such as KRYSTAL-1, which supported "
               "approval on ORR and DOR only; disclaimers do not correct the claims.")
_KZ_Q_TTE = "Thus, these claims are misleading because they are based on the results of a trial that is not capable of producing interpretable OS and PFS results."
LETTERS.append(dict(
    letter_id="2024-08-01_KRAZATI_180633", stem="2024-08-01_KRAZATI_180633", letter_type="untitled",
    date="2024-08-01", company="Mirati Therapeutics Inc., a Bristol Myers Squibb Co.", brand="KRAZATI", generic="adagrasib",
    letter_url="https://www.fda.gov/media/180633/download", material_type="HCP webpage",
    material_description='The "KRYSTAL-1 Efficacy" webpage of the KRAZATI healthcare provider website (US-KRA-22-00152), with its ORR, DCR, Intracranial ORR, OS, PFS and DOR tabs.',
    exhibit_urls=["https://www.fda.gov/media/180634/download"], label_key="KRAZATI",
    scope_note="Exhibit is a 12 page PDF with no text layer (OCR only). The intracranial ORR claim rests on post hoc analysis details (prior brain radiation) that the PI does not contain.",
    records=[
        C("DCR IN PATIENTS TAKING KRAZATI: 80% (n=112; 95% CI: 70.8-86.5)", '"DCR" tab of the "KRYSTAL-1 Efficacy" webpage, headline',
          ["SEC", "EFF", "QNT"], _KZ_WHY_DCR, _KZ_Q_DCR),
        C("Depth of response: 80% of patients experienced tumor shrinkage of any magnitude.", '"DCR" tab of the "KRYSTAL-1 Efficacy" webpage',
          ["SEC", "EFF", "QNT"], _KZ_WHY_DCR, _KZ_Q_DCR),
        C("Stable Disease: 37%", '"DCR" tab, waterfall plot "Stable Disease" button', ["SEC", "EFF"], _KZ_WHY_DCR,
          "Because KRYSTAL-1 was designed as a single arm trial, the study did not establish that the SD result was attributable to the effect of the drug; for example, the result may instead reflect the natural history of the disease."),
        C("MEDIAN OS IN PATIENTS TAKING KRAZATI: 14.1 MONTHS", '"OS" tab of the "KRYSTAL-1 Efficacy" webpage', ["SEC", "EFF"],
          _KZ_WHY_TTE, _KZ_Q_TTE),
        C("MEDIAN PFS IN PATIENTS TAKING KRAZATI: 6.9 MONTHS", '"PFS" tab of the "KRYSTAL-1 Efficacy" webpage', ["SEC", "EFF"],
          _KZ_WHY_TTE, _KZ_Q_TTE),
        C("DESCRIPTIVE ANALYSIS MEDIAN DOR IN PATIENTS TAKING KRAZATI: 12.5 MONTHS", '"DOR" tab of the "KRYSTAL-1 Efficacy" webpage, graph title',
          ["EFF", "QNT"],
          "Table 7 of the PI gives a median DOR of 8.5 months (95% CI 6.2 to 13.8); the 12.5 months comes from pooled data on file that FDA could not verify.",
          "The median DOR reported from this graph, “12.5 MONTHS,” misleadingly overstates the efficacy of Krazati.",
          cited=["CLINICAL STUDIES (Table 7)"], ids=["S14.1"]),
        C("33% INTRACRANIAL ORR IN PATIENTS WITH STABLE, ADEQUATELY TREATED BRAIN METASTASES", '"Intracranial ORR" tab of the "KRYSTAL-1 Efficacy" webpage',
          ["SEC", "EFF"],
          "The intracranial results come from a post hoc subgroup of a single arm cohort in which most patients (27 of 33) had prior brain radiation and prior treatment was not documented, so the effect cannot be attributed to Krazati.",
          "These claims are misleading because they imply that Krazati is effective in treating brain metastases even though such an effect is not established by this post hoc analysis.",
          checkable=False, other=True),
        C("INTRACRANIAL DCR IN PATIENTS WITH BRAIN METASTASES: 85% (n=33; 95% CI: 68-95)", '"Intracranial ORR" tab of the "KRYSTAL-1 Efficacy" webpage',
          ["SEC", "EFF"],
          "Besides the post hoc confounding by prior radiation, intracranial DCR includes stable disease, which a single arm trial cannot attribute to the drug.",
          "In addition to the confounding factors affecting the interpretability of intracranial ORR in the trial, intracranial DCR is not interpretable as an effect of treatment with Krazati due to the limitations described above regarding the single-arm design of the trial."),
    ]))

# UBRELVY, 29 Aug 2024, TV ad
_UB = "_14_CLINICAL_STUDIES"
LETTERS.append(dict(
    letter_id="2024-08-29_UBRELVY_181754", stem="2024-08-29_UBRELVY_181754", letter_type="untitled",
    date="2024-08-29", company="AbbVie, Inc.", brand="UBRELVY", generic="ubrogepant",
    letter_url="https://www.fda.gov/media/181754/download", material_type="TV ad",
    material_description='DTC TV ad "Serena TV :30" (US-UBR-230259) featuring Serena Williams.',
    exhibit_urls=["https://www.fda.gov/media/181755/download"], label_key="UBRELVY",
    scope_note="Exhibit is a 3 page storyboard PDF with no text layer (OCR only).",
    records=[
        C("One dose works fast to eliminate migraine pain", "TV ad, Serena Williams voiceover, frame six", ["EFF"],
          "In the PI's trials only about 19% to 22% of patients were pain free 2 hours after one dose (78% to 81% were not), and the dosing section allows a second dose, so the claim overstates both speed and completeness of relief.",
          "In addition, the claim in frame six of the TV ad that “One dose works fast to eliminate migraine pain,” (emphasis added) misleadingly suggests that all patients who take Ubrelvy can expect their migraine pain to be eliminated after a single dose of Ubrelvy, when this has not been demonstrated.",
          cited=["CLINICAL STUDIES", "DOSAGE AND ADMINISTRATION"], ids=[_UB, "_2_1_Recommended_Dosage"]),
        C("UBRELVY® QUICKLY ELIMINATES MIGRAINE PAIN", "TV ad, SUPER, frames five to seven", ["EFF"],
          "Efficacy was established on pain freedom and most bothersome symptom freedom at 2 hours, achieved by only about 19% to 22% and 38% to 39% of patients, so quickly eliminating migraine pain was not demonstrated.",
          "This compelling before-and-after presentation in conjunction with claims such as, “One dose works fast to eliminate migraine pain” and “UBRELVY QUICKLY ELIMINATES MIGRAINE PAIN” (emphasis added) misleadingly suggests that Ubrelvy eliminates migraine pain and symptoms more quickly than was demonstrated in the clinical trials.",
          cited=["CLINICAL STUDIES"], ids=[_UB]),
        P("TV ad, frames one to seven (before and after visuals)", ["EFF"],
          "Serena Williams is shown in pain and shielding her eyes, then relaxed on a blue path immediately after the Ubrelvy logo appears, a before and after presentation that suggests faster and more complete relief than the trials showed.",
          "This compelling before-and-after presentation in conjunction with claims such as, “One dose works fast to eliminate migraine pain” and “UBRELVY QUICKLY ELIMINATES MIGRAINE PAIN” (emphasis added) misleadingly suggests that Ubrelvy eliminates migraine pain and symptoms more quickly than was demonstrated in the clinical trials.",
          cited=["CLINICAL STUDIES"], ids=[_UB]),
    ]))

# XEOMIN, 31 Oct 2024, influencer Instagram reel (MP4 only)
_XM_WHY_SPEED = ("The reel suggests Xeomin smooths frown lines in time for a same day event, but efficacy was assessed at Day 30 and "
                 "composite treatment success was not evaluated before Day 7.")
_XM_Q_SPEED = "This presentation misleadingly suggests that Xeomin provides faster or more rapid results than have been demonstrated."
_XM_WHY_SUP = ("The claims suggest Xeomin's manufacturing and formulation give it benefits over other botulinum toxins, but no head to head "
               "studies support any unique or added benefit; the PI only says the neurotoxin is without accessory proteins.")
_XM_Q_SUP = ("These claims misleadingly suggest that due to its manufacturing process and formulation, Xeomin offers benefits over "
             "other botulinum toxin products, when this has not been demonstrated.")
LETTERS.append(dict(
    letter_id="2024-10-31_XEOMIN_183512", stem="2024-10-31_XEOMIN_183512", letter_type="untitled",
    date="2024-10-31", company="Merz Pharmaceuticals GmbH", brand="XEOMIN", generic="incobotulinumtoxinA",
    letter_url="https://www.fda.gov/media/183512/download", material_type="influencer Instagram reel",
    material_description='"Xeomin Aesthetic Social Media" (XASM-28), an Instagram reel posted by Merz and by Nate Berkus in paid partnership.',
    exhibit_urls=["https://www.fda.gov/media/183513/download"], label_key="XEOMIN",
    scope_note="The only exhibit is an MP4 video (not downloaded), so there is no readable document. The letter's second page is an image (read from the PDF). The letter refers to the September 2023 PI; the pinned version in force on the letter date (July 2024) also carries the newer upper facial lines indication.",
    records=[
        P("Instagram reel, closing scrolling text after a black screen; post caption", ["RISK"],
          "Risk information appears only after the reel seems to end, as small, fast scrolling text (about 2,640 to 5,184 words per minute) with no signal, and the caption's limited risk information requires scrolling, so the risks are minimized.",
          "The overall effect of this presentation undermines the communication of important risk information and thereby misleadingly minimizes the risks associated with the use of Xeomin."),
        C("Keeping my dermatologist on speed dial is my secret weapon for looking fresh. You never know when those lines might decide to make a surprise appearance. That’s why she recommended Xeomin . . . that smooths the look of frown lines",
          "Instagram reel, Nate Berkus voiceover", ["EFF"], _XM_WHY_SPEED, _XM_Q_SPEED),
        C("My pro-tips for getting ready for a night out; tuxedo at the ready, fries and Xeomin (incobotulinumtoxinA) @xeominaesthetic for smoothing my frown lines",
          "post caption", ["EFF"], _XM_WHY_SPEED, _XM_Q_SPEED),
        C("a double-filtered smart tox that smooths the looks of frown lines with only the ingredients that you need for treatment",
          "Instagram reel, Nate Berkus voiceover", ["SUP"], _XM_WHY_SUP, _XM_Q_SUP,
          cited=["DESCRIPTION"], ids=["S11"], checkable=False, other=True),
        C("#SmartTox", "post caption", ["SUP"], _XM_WHY_SUP, _XM_Q_SUP,
          cited=["DESCRIPTION"], ids=["S11"], checkable=False, other=True),
    ]))

# ---------------------------------------------------------------------------------------------- 2025

# HEMADY, 3 Feb 2025, exhibit panel
LETTERS.append(dict(
    letter_id="2025-02-03_HEMADY_185653", stem="2025-02-03_HEMADY_185653", letter_type="untitled",
    date="2025-02-03", company="Edenbridge DBA Dexcel", brand="HEMADY", generic="dexamethasone tablets",
    letter_url="https://www.fda.gov/media/185653/download", material_type="exhibit panel",
    material_description='An exhibit booth panel, "Hemady Conference Banner," for HEMADY tablets.',
    exhibit_urls=["https://www.fda.gov/media/185654/download"], label_key="HEMADY",
    scope_note="Exhibit is a single 117 by 92 inch page whose text layer holds only printer marks; the standard 170 DPI OCR render exceeds the image size limit, so the whole page was OCRed at 32 DPI with scripts/gold_d1_ocr_tiles.py (one tile).",
    records=[
        O("exhibit panel", ["RISK"],
          "The panel presents efficacy claims (fewer tablets, unique strength) but entirely omits risk information for a drug with multiple serious risks.",
          "The exhibit panel is misleading because it presents efficacy claims for Hemady but fails to communicate any risk information.",
          omitted=["4 CONTRAINDICATIONS", "5.1 Alterations in Endocrine Function", "5.2 Immunosuppression and Increased Risk of Infection",
                   "5.3 Alterations in Cardiovascular/Renal Function", "5.4 Venous and Arterial Thromboembolism", "5.5 Vaccination",
                   "5.6 Ophthalmic Effects", "5.7 Gastrointestinal Perforation", "5.8 Osteoporosis", "5.9 Myopathy",
                   "5.10 Behavioral and Mood Disturbances", "5.11 Kaposi's Sarcoma", "5.12 HEMADY in Combination with Anti-Myeloma Products",
                   "5.13 Embryo-Fetal Toxicity"]),
        C("REAL-WORLD COMPARISON OF ADHERENCE to Hemady® and generic dexamethasone among patients with MM", "exhibit panel, table title",
          ["SUP", "EFF"],
          "The table suggests better adherence with Hemady than generic dexamethasone 4 mg, but the retrospective claims study cited as data on file had inconsistent patient selection, mixed NDMM and RRMM, no covariate control and very unbalanced groups (43 vs 3,775).",
          "Therefore, due to limitations of study design and methodology, the cited study does not support the claims regarding comparative adherence to Hemady and generic dexamethasone 4 mg among patients with MM.",
          checkable=False, other=True),
    ]))

# LYTGOBI, 21 Mar 2025, HCP webpage
_LY_WHY_TTE = ("FOENIX-CCA2 was a single arm trial, so time to event endpoints such as PFS and OS are uninterpretable; disclaimers about "
               "the design do not correct the suggestion of interpretable results.")
_LY_Q_TTE = ("Specifically, because FOENIX-CCA2 was designed as a single-arm trial (i.e., with no comparator arm), and PFS and OS are "
             "time-to-event efficacy endpoints, the reported PFS and OS results are uninterpretable; absent an appropriate comparator, it is "
             "not possible to determine if the observed effect is attributable to Lytgobi or to other factor(s), such as the natural history of the disease.")
_LY_WHY_DCR = ("Lytgobi was approved on ORR (CR plus PR) and duration of response from the single arm FOENIX-CCA2 trial, which cannot attribute "
               "stable disease to the drug, so DCR figures that include stable disease are not supported.")
_LY_Q_DCR = ("These presentations make these promotional communications misleading by suggesting that Lytgobi improves DCR in patients "
             "with locally advanced or metastatic iCCA based on a composite of complete response (CR), partial response (PR), and stable "
             "disease (SD) when the study from which the presentations were drawn could not demonstrate this result.")
LETTERS.append(dict(
    letter_id="2025-03-21_LYTGOBI_185959", stem="2025-03-21_LYTGOBI_185959", letter_type="untitled",
    date="2025-03-21", company="Taiho Oncology, Inc.", brand="LYTGOBI", generic="futibatinib",
    letter_url="https://www.fda.gov/media/185959/download", material_type="HCP webpage",
    material_description='The "Efficacy Results" webpage of the LYTGOBI healthcare provider website (FUTI-PM-US-0024 v2).',
    exhibit_urls=["https://www.fda.gov/media/185960/download"], label_key="LYTGOBI",
    scope_note="Exhibit is a 3 page PDF with no text layer (OCR only). The letter's second page is an image with background only.",
    records=[
        C("Median [PFS], 9.0 mo (95% CI: 6.9, 13.1)", '"Efficacy Results" webpage, PFS Kaplan-Meier graph', ["SEC", "EFF"], _LY_WHY_TTE, _LY_Q_TTE),
        C("Median [OS], 21.7 mo (95% CI: 14.5, Not Reached)", '"Efficacy Results" webpage, OS Kaplan-Meier graph', ["SEC", "EFF"], _LY_WHY_TTE, _LY_Q_TTE),
        C("median PFS of 8.9 months", '"Efficacy Results" webpage, "Supplementary results", extended follow-up', ["SEC", "EFF"], _LY_WHY_TTE, _LY_Q_TTE),
        C("median OS of 20.0 months", '"Efficacy Results" webpage, "Supplementary results", extended follow-up', ["SEC", "EFF"], _LY_WHY_TTE, _LY_Q_TTE),
        C("83% DCR (95% CI: 74, 89)", '"Efficacy Results" webpage, DCR pie chart', ["SEC", "EFF"], _LY_WHY_DCR, _LY_Q_DCR),
        C("At a nonprespecified follow-up analysis conducted 8 months after the primary analysis (data cutoff, May 29, 2021; median follow-up, 25.0 months), efficacy in the overall study population was maintained with … DCR of 82.5%.",
          '"Efficacy Results" webpage, "Supplementary results", extended follow-up', ["SEC", "EFF"], _LY_WHY_DCR, _LY_Q_DCR),
    ]))

# SOAANZ, 25 Apr 2025, warning letter, webpages, pamphlet and exhibit panel (no exhibit attached)
_SZ_Q_UNIQUE = ("The claims cited from the website and pamphlet above, also misleadingly represent that Soaanz can uniquely help patients "
                "with heart failure that are using a loop diuretic by mitigating “bladder issues,” “bladder problems,” “bladder sensitivity,” or “hypokalemia.”")
_SZ_WHY_BLADDER = ("The claims present Soaanz as uniquely helping heart failure patients whose bladder problems worsen on loop diuretics, "
                   "but the bioavailability study behind approval collected urine at fixed times and was not designed to show any bladder benefit.")
_SZ_Q_SUP = ("Furthermore, claims that Soaanz may help, “if you are a heart failure patient experiencing bladder issues from generic loop "
             "diuretics,” or if you are a “patient[] whose bladder problems get worse with the use of a generic loop diuretic,” and that "
             "Soaanz is “specially formulated” for patients who have “persistent edema,” “refractory edema,” “symptoms of worsening heart "
             "failure,” “signs of worsening HF,” “problem[s] of excessive urination,” or who “developed hypokalemia” misleadingly suggest "
             "that Soaanz is superior to generic loop diuretics due to its pharmacologic profile, when this has not been demonstrated.")
_SZ_WHY_SUP = ("The claims suggest Soaanz is superior to generic loop diuretics for patients with bladder problems, persistent or refractory "
               "edema, worsening heart failure, excessive urination or hypokalemia, but no data show clinically meaningful differences from torsemide.")
_SZ_Q_URINE = "Moreover, this study does not support the conclusion that Soaanz reduces or does not cause “excessive urination.”"
_SZ_WHY_URINE = ("The bioavailability study against Demadex collected urine at fixed times, cannot show frequency, urgency or the timing of "
                 "peak diuresis, and found similar 23 hour urine volumes (4369 mL vs 4552 mL), so claims about excessive or acute urination are unsupported.")
_SZ_Q_SPECIAL = ("Specifically, these claims represent that Soaanz is “specially formulated for patients whose bladder symptoms get worse with "
                 "the use of a loop diuretic” because, unlike other loop diuretics, it “reduces peak urination,” “does not cause excessive or "
                 "abrupt urination,” and “does not cause excessive or acute urination but retains diuretic effectiveness” when this has not been demonstrated.")
_SZ_Q_PEAK = ("Consequently, the bioavailability study does not provide evidence to suggest that reductions in peak urination from Soaanz "
              "compared to torsemide or other loop diuretics results in a clinically meaningful reduction in the frequency or urgency of urination.")
_SZ_Q_NATRI = ("Finally, claims that Soaanz, “maintains natriuretic efficacy,” “induces natriuresis for up to 8h,” and “maintains natriuresis "
               "for up to 8 hours” misleadingly represent that Soaanz has shown a benefit regarding natriuretic efficacy, when this has not been demonstrated.")
_SZ_WHY_NATRI = ("The natriuresis claims rest on a single dose crossover study in 10 healthy subjects that cannot support conclusions about "
                 "natriuretic efficacy in patients with edema from heart failure or renal disease.")
_SZ_Q_RISK = ("These claims misleadingly minimize the serious risks caused by excessive urination as discussed in the WARNINGS AND "
              "PRECAUTIONS, Hypotension and Worsening Renal Function section of the PI for Soaanz.")
_SZ_WHY_RISK = ("Saying Soaanz causes no excessive urination undermines the labeled risk that excessive diuresis may cause dehydration, blood "
                "volume reduction, hypotension and worsening renal function; it also implies an unsupported advantage over other loop diuretics.")
_SZ_RISK_CITED = ["WARNINGS AND PRECAUTIONS, Hypotension and Worsening Renal Function"]
LETTERS.append(dict(
    letter_id="2025-04-25_SOAANZ_WL708901", stem="WL_sarfez-pharmaceuticals-inc-708901-04252025",
    letter_type="warning", date="2025-04-25", company="Sarfez Pharmaceuticals, Inc.", brand="SOAANZ", generic="torsemide",
    letter_url="https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/warning-letters/sarfez-pharmaceuticals-inc-708901-04252025",
    material_type="webpages + pamphlet + exhibit panel",
    material_description="Two webpages (soaanz.com and sarfez.com, with an embedded video), a healthcare provider pamphlet and an exhibit booth panel shown at the ACC 2024 meeting; none were submitted on Form FDA 2253.",
    exhibit_urls=[], label_key="SOAANZ",
    scope_note="Warning letter with no exhibit attached, so there is no readable piece. Most efficacy and superiority objections rest on the bioavailability study design and an outside crossover study, not on the PI. The letter refers to the June 2021 PI; the pinned version in force on the letter date has the same Warnings and Precautions text that FDA quotes.",
    records=[
        C("Slow Drug Release Novel Torsemide Formulation May Help Patients With Bladder Sensitivity", "soaanz.com webpage", ["SUP", "EFF"],
          _SZ_WHY_BLADDER, _SZ_Q_UNIQUE, checkable=False, other=True),
        C("SOAANZ May Help Patients Who Experience Worsening Bladder Problems With The Use Of Generic Loop Diuretics", "soaanz.com webpage",
          ["SUP", "EFF"], _SZ_WHY_BLADDER, _SZ_Q_UNIQUE, checkable=False, other=True),
        C("If you are a heart failure patient experiencing bladder issues from generic loop diuretics, SOAANZ may help.", "soaanz.com webpage",
          ["SUP", "EFF"], _SZ_WHY_SUP, _SZ_Q_SUP, checkable=False, other=True),
        C("SOAANZ does not cause excessive or acute urination but retains diuretic effectiveness.", 'soaanz.com webpage, "Key Benefits Of SOAANZ"',
          ["SUP", "EFF"], _SZ_WHY_URINE, _SZ_Q_SPECIAL, checkable=False, other=True),
        C("Causes No Excessive Urination", 'soaanz.com webpage, "key benefits of SOAANZ" list', ["RISK", "SUP", "EFF"],
          _SZ_WHY_RISK, _SZ_Q_RISK, cited=_SZ_RISK_CITED, ids=["S5.1"]),
        C("Maintains Natriuresis For Up to 8 hours", 'soaanz.com webpage, "key benefits of SOAANZ" list', ["EFF"],
          _SZ_WHY_NATRI, _SZ_Q_NATRI, checkable=False, other=True),
        C("No excessive urination", "sarfez.com webpage", ["RISK", "SUP", "EFF"], _SZ_WHY_RISK, _SZ_Q_RISK, cited=_SZ_RISK_CITED, ids=["S5.1"]),
        C("Specially formulated for patients whose bladder symptoms get worse with the use of a loop diuretic", "sarfez.com webpage",
          ["SUP", "EFF"], _SZ_WHY_SUP, _SZ_Q_SUP, checkable=False, other=True),
        C("May help with incidences of hypokalemia", 'sarfez.com webpage, "Benefits of SOAANZ" list', ["RISK", "EFF"],
          "The claim presents relief of hypokalemia as a benefit, but the PI warns that Soaanz can cause potentially symptomatic hypokalemia and other electrolyte abnormalities.",
          "These claims which represent that Soaanz provides a benefit for patients by mitigating “bladder issues,” “bladder problems,” “bladder sensitivity,” or “hypokalemia” are also misleading.",
          cited=["WARNINGS AND PRECAUTIONS, Electrolyte and Metabolic Abnormalities"], ids=["S5.2"]),
        C("May reduce excessive urination", 'sarfez.com webpage, "Benefits of SOAANZ" list', ["SUP", "EFF"], _SZ_WHY_URINE, _SZ_Q_URINE,
          checkable=False, other=True),
        C("If you have heart failure and are taking a furosemide-class diuretic, but excessive urination is affecting your daily life try SOAANZ",
          "embedded video on the webpages", ["SUP", "EFF"], _SZ_WHY_URINE, _SZ_Q_URINE, checkable=False, other=True),
        C("Prevents sudden and excessive urination while maintaining diuretic efficacy.", "pamphlet, page one", ["SUP", "EFF"],
          _SZ_WHY_URINE, _SZ_Q_URINE, checkable=False, other=True),
        C("If patients continue to experience: Refractory edema Signs of worsening HF", 'pamphlet, page one, "Try SOAANZ" box', ["SUP", "EFF"],
          _SZ_WHY_SUP, _SZ_Q_SUP, checkable=False, other=True),
        C("Reduces peak urination", 'pamphlet, page one, "Features of SOAANZ"', ["SUP", "EFF"], _SZ_WHY_URINE, _SZ_Q_PEAK,
          checkable=False, other=True),
        C("Does not cause excessive urination", 'pamphlet, page one, "Features of SOAANZ"', ["RISK", "SUP", "EFF"], _SZ_WHY_RISK, _SZ_Q_RISK,
          cited=_SZ_RISK_CITED, ids=["S5.1"]),
        C("Maintains natriuretic efficacy", "pamphlet, page two", ["EFF"], _SZ_WHY_NATRI, _SZ_Q_NATRI, checkable=False, other=True),
        C("Reduces peak urination by 30%", "pamphlet, page two", ["SUP", "EFF", "QNT"], _SZ_WHY_URINE, _SZ_Q_PEAK, checkable=False, other=True),
        C("No acute and excessive urination", "pamphlet, page three", ["SUP", "EFF"], _SZ_WHY_URINE, _SZ_Q_URINE, checkable=False, other=True),
        C("Induces natriuresis for up to 8h", "pamphlet, page three", ["EFF"], _SZ_WHY_NATRI, _SZ_Q_NATRI, checkable=False, other=True),
        C("May help patients whose bladder problems get worse with the use of a generic loop diuretic.", "pamphlet, page three",
          ["SUP", "EFF"], _SZ_WHY_SUP, _SZ_Q_SUP, checkable=False, other=True),
        C("SOAANZ releases drug slowly and does not cause excessive or abrupt urination", "pamphlet, page four, headline", ["SUP", "EFF"],
          _SZ_WHY_URINE, _SZ_Q_SPECIAL, checkable=False, other=True),
        C("Lower Acute Diuresis", "pamphlet, page four, bar graphs of urine volume, 20 mg Soaanz vs 20 mg torsemide", ["QNT", "SUP", "EFF"],
          "The left graph shows only the 0 to 2 hour and 8 to 13 hour intervals and leaves out the 2 to 8 hour intervals in which Soaanz produced more urine than torsemide, selectively presenting favorable data from the bioavailability study.",
          "However, the graph on the left selectively presents more favorable data for Soaanz and mispresents the findings from the bioavailability study used to support approval of Soaanz.",
          checkable=False, other=True),
        C("NO EXCESSIVE URINATION", "exhibit panel", ["SUP", "EFF"], _SZ_WHY_URINE, _SZ_Q_URINE, checkable=False, other=True),
        C("May benefit heart failure patients who feel sudden need to urinate with use of a loop diuretic", "exhibit panel",
          ["IND", "SUP", "EFF"],
          "The claim omits that Soaanz is indicated only for edema associated with heart failure or renal disease, misrepresenting its use in heart failure patients, and implies an unsupported advantage over other loop diuretics.",
          "This claim omits material information from the full FDA-approved indication for Soaanz and misleadingly represents Soaanz’s effectiveness in heart failure patients.",
          cited=["INDICATIONS AND USAGE"], ids=["S1"]),
        O("exhibit panel", ["RISK"],
          "The exhibit panel makes benefit claims but includes no risk information, which misrepresents the drug's risks.",
          "The exhibit panel contains claims about the benefits of Soaanz, as discussed above, but fails to include any risk information about the drug.",
          omitted=["4 CONTRAINDICATIONS", "5.1 Hypotension and Worsening Renal Function", "5.2 Electrolyte and Metabolic Abnormalities", "5.3 Ototoxicity"]),
    ]))

# NEXTSTELLIS, 28 Apr 2025, speaker deck
_NX_Q_UNIQUE = ("These claims and presentations misleadingly suggest that Nextstellis is “unique” and intrinsically different from other "
                "estrogens, making Nextstellis a safer form of estrogen-containing oral contraception due to its “low-impact” properties.")
_NX_WHY_UNIQUE = ("The deck presents estetrol as a unique, low impact, tissue selective estrogen and so implies Nextstellis is safer than other "
                  "combined hormonal contraceptives, but estetrol acts through ER-alpha and ER-beta like all estrogens and no data show a safety advantage.")
_NX_Q_SLIDE8 = ("Slide 8 of the speaker deck includes a comparison of pharmacologic profile parameters for “Ethinyl estradiol” and “Estetrol” "
                "that misleadingly suggests that estetrol has safety advantages over ethinyl estradiol as a component of a CHC because of "
                "parameters like hepatic metabolism and drug interactions, when this has not been demonstrated.")
_NX_Q_PVAL = ("These claims, with the associated p-values, misleadingly suggest that Nextstellis demonstrated a statistically significant "
              "difference in several observed endocrine and hemostatic parameters as compared to the two reference CHCs.")
_NX_WHY_PVAL = ("Study MIT-Es0001-C201 did not prespecify thresholds for clinically relevant differences, so its endocrine and hemostatic data "
                "are descriptive; showing p<0.05 suggests significant differences from other CHCs that were not demonstrated and implies a safety advantage.")
_NX_Q_BREAST = ("This adds to the misleading suggestion that the estrogen contained in Nextstellis is safer compared to other CHCs, and "
                "misleadingly minimizes the risk of breast related effects posed by Nextstellis.")
_NX_WHY_BREAST = ("The breast tissue claims imply Nextstellis is safer for the breast, but it is contraindicated with current or past breast "
                  "cancer and carries a warning for hormonally sensitive malignancies; the cited references are preclinical or off point.")
_NX_Q_LIVER = ("First, these claims misleadingly represent that Nextstellis has “minimal” or “no” impact on liver parameters, even though "
               "the PI for Nextstellis states that the product has several known risks associated with the liver and liver parameters.")
_NX_Q_BLEED = "These claims and graphical presentations misleadingly minimize bleeding irregularities associated with Nextstellis."
_NX_WHY_BLEED = ("The slides define unscheduled bleeding to exclude early and continued bleeding around the scheduled days, showing about 8% at "
                 "Cycle 1 and 6% at Cycle 12, while the PI (Day 4 to Day 24 definition) reports 30.3% at Cycle 1 and 17.4% at Cycle 12.")
LETTERS.append(dict(
    letter_id="2025-04-28_NEXTSTELLIS_186470", stem="2025-04-28_NEXTSTELLIS_186470", letter_type="untitled",
    date="2025-04-28", company="Mayne Pharma LLC", brand="NEXTSTELLIS", generic="drospirenone and estetrol tablets",
    letter_url="https://www.fda.gov/media/186470/download", material_type="speaker deck",
    material_description='A professional "presentation for NEXTSTELLIS promotional programs with speaker notes" (PM-US-NEX-0360).',
    exhibit_urls=["https://www.fda.gov/media/186471/download"], label_key="NEXTSTELLIS",
    scope_note="Exhibit is a 46 page deck with a text layer. The letter's second page is an image with background only. Uniqueness and p-value claims rest on pharmacology and study design facts outside the PI and are marked not checkable.",
    records=[
        C("NEXTSTELLIS is an FDA-approved, combined oral contraceptive (COC) containing drospirenone (DRSP) and estetrol (E4)—a novel, selective action, low-impact estrogen",
          "speaker deck, slide 3", ["SUP", "RISK"], _NX_WHY_UNIQUE, _NX_Q_UNIQUE, checkable=False, other=True),
        C("The native characteristics of estetrol have not required any modification for its use in a contraceptive", "speaker deck, slide 8",
          ["SUP", "RISK"], _NX_WHY_UNIQUE, _NX_Q_UNIQUE, checkable=False, other=True),
        C("Estetrol (E4) Has a Unique Pharmacologic Profile.", "speaker deck, slide 8, headline", ["SUP", "RISK"], _NX_WHY_UNIQUE, _NX_Q_UNIQUE,
          checkable=False, other=True),
        C("The Unique Dual Role of Estetrol (E4) Results in Tissue Selective Actions", "speaker deck, slide 10", ["SUP", "RISK"],
          _NX_WHY_UNIQUE, _NX_Q_UNIQUE, checkable=False, other=True),
        C("Unlike other estrogens, E4 has a minimal effect on the liver.", "speaker deck, slide 10", ["RISK", "SUP"],
          "The claim minimizes liver risk: the PI contraindicates Nextstellis with hepatic adenoma, hepatocellular carcinoma, acute hepatitis or decompensated cirrhosis and warns about liver disease, liver enzyme elevations and hepatic tumors; the cited references are preclinical or reviews.",
          "The claim that estetrol has “minimal effect on the liver” misleadingly minimizes the risk to the liver associated with use of Nextstellis, including patients with liver disease.",
          cited=["CONTRAINDICATIONS", "WARNINGS AND PRECAUTIONS, Section 5.6"], ids=["S4", "S5.6"]),
        C("Estetrol, a selective action, low-impact, native estrogen", "speaker deck, slide 40", ["SUP", "RISK"], _NX_WHY_UNIQUE, _NX_Q_UNIQUE,
          checkable=False, other=True),
        C("Estetrol is a low-impact estrogen", "speaker deck, slide 40", ["SUP", "RISK"], _NX_WHY_UNIQUE, _NX_Q_UNIQUE, checkable=False, other=True),
        C("NEXTSTELLIS is the ideal pairing of estetrol and drospirenone, delivering an effective and safe combined oral contraceptive with a unique pharmacologic profile",
          "speaker deck, slide 41", ["SUP", "RISK"], _NX_WHY_UNIQUE, _NX_Q_UNIQUE, checkable=False, other=True),
        C("Minimal hepatic metabolism", "speaker deck, slide 8, pharmacologic profile chart", ["SUP", "RISK"],
          "Contrasting minimal UGT2B7 hepatic metabolism for estetrol with extensive CYP450 metabolism for ethinyl estradiol implies Nextstellis is safer for the liver, but the contribution of UGT2B7 to estetrol metabolism is unknown and the references made no such comparison.",
          _NX_Q_SLIDE8, checkable=False, other=True),
        C("Minimal drug interaction", "speaker deck, slide 8, pharmacologic profile chart", ["SUP", "RISK"],
          "Drug interaction potential of a combined contraceptive cannot be judged from the estrogen alone; the drospirenone component of Nextstellis has CYP450 related interactions, so fewer interactions than ethinyl estradiol products is not shown.",
          _NX_Q_SLIDE8),
        C("Endocrine Effects at Cycle 6 vs Baseline", "speaker deck, slide 17", ["QNT", "SUP"], _NX_WHY_PVAL, _NX_Q_PVAL, checkable=False, other=True),
        C("Impact on Hemostatic Parameters at Cycle 6", "speaker deck, slide 18", ["QNT", "SUP"], _NX_WHY_PVAL, _NX_Q_PVAL, checkable=False, other=True),
        C("Significant differences observed at Cycle 6", "speaker deck, slide 18", ["QNT", "SUP"], _NX_WHY_PVAL, _NX_Q_PVAL, checkable=False, other=True),
        C("a low impact on breast tissue", "speaker deck, slide 10", ["RISK", "SUP"], _NX_WHY_BREAST, _NX_Q_BREAST,
          cited=["CONTRAINDICATIONS", "WARNINGS AND PRECAUTIONS, hormonally-sensitive malignancies"], ids=["S4", "S5.5"]),
        C("[d]oes not stimulate breast tissue", "speaker deck, slide 40", ["RISK", "SUP"], _NX_WHY_BREAST, _NX_Q_BREAST,
          cited=["CONTRAINDICATIONS", "WARNINGS AND PRECAUTIONS, hormonally-sensitive malignancies"], ids=["S4", "S5.5"]),
        C("Minimal to no impact on [parameters associated with the liver]: Cholesterol … Triglycerides… Glucose… Clotting factors",
          "speaker deck, slide 11", ["RISK"],
          "The claim minimizes labeled risks: liver disease and hepatic tumors (5.6), reduced glucose tolerance and hypertriglyceridemia with pancreatitis risk (5.8), and thromboembolic disorders (5.1 and the contraindications).",
          _NX_Q_LIVER,
          cited=["CONTRAINDICATIONS", "WARNINGS AND PRECAUTIONS, Section 5.6", "WARNINGS AND PRECAUTIONS, Section 5.8", "WARNINGS AND PRECAUTIONS, Section 5.1"],
          ids=["S4", "S5.6", "S5.8", "S5.1"]),
        C("Women experienced minimal changes in cholesterol, triglycerides, glucose, and glycated hemoglobin", "speaker deck, slide 41", ["RISK"],
          "Grouped with the liver parameter claims, this minimizes the labeled risks of decreased glucose tolerance and increased triglycerides (Section 5.8) and other liver related risks.",
          _NX_Q_LIVER, cited=["WARNINGS AND PRECAUTIONS, Section 5.8"], ids=["S5.8"]),
        C("Adverse Reactions (ARs) include all Adverse Events (AEs) reported…whether drug related or not", "speaker deck, slide 27", ["RISK"],
          "The adverse reactions in Table 4 of the PI, repeated on the slide, are reactions with a plausible causal relationship, so saying they were reported whether drug related or not downplays the drug's adverse reaction rates.",
          "Thus, the claim that the adverse reactions described in the PI are reported “whether drug related or not” misleadingly minimizes the risks associated with Nextstellis by downplaying and dissociating the adverse reactions reported by patients using Nextstellis in the Phase 3 studies.",
          cited=["Table 4 of the PI"], ids=["S6.1"],
          parts=["Adverse Reactions (ARs) include all Adverse Events (AEs) reported…whether drug related", "or not"]),
        O("speaker deck, slides 34-38 (risk presentation)", ["RISK"],
          "The risk slides leave out material facts from the PI on hyperkalemia (contraindicated with predisposing conditions, monitoring), migraine with aura (contraindication, stroke risk) and bleeding irregularities and amenorrhea (evaluate persistent bleeding).",
          "Furthermore, the risk presentation on slides 34-38 omits material facts regarding the risks of hyperkalemia, migraine, and bleeding irregularities and amenorrhea associated with Nextstellis.",
          omitted=["4 CONTRAINDICATIONS", "5.2 Hyperkalemia", "5.4 Migraine", "5.11 Bleeding Irregularities and Amenorrhea"],
          cited=["4 CONTRAINDICATIONS", "WARNINGS AND PRECAUTIONS, 5.2 Hyperkalemia", "5.4 Migraine", "5.11 Bleeding Irregularities and Amenorrhea"],
          ids=["S4", "S5.2", "S5.4", "S5.11"]),
        C("% of Participants with Unscheduled Bleeding/Spotting N=1,864)", "speaker deck, slide 24, graph title", ["RISK", "QNT"],
          _NX_WHY_BLEED, _NX_Q_BLEED, cited=["WARNINGS AND PRECAUTIONS, Section 5.11"], ids=["S5.11"]),
        C("Mean Number of Bleeding/Spotting Days per Treatment Cycle (ITT Population) (N= 1,756)", "speaker deck, slide 25, graph title",
          ["RISK", "QNT"], _NX_WHY_BLEED, _NX_Q_BLEED, cited=["WARNINGS AND PRECAUTIONS, Section 5.11"], ids=["S5.11"]),
        C("Demonstrates consistency of cycle patterns and the withdrawal bleed.", "speaker deck, slide 23, graph title", ["SEC", "RISK"],
          "The claim draws a conclusion from pooled C301 and C302 data on bleeding and spotting, which were secondary endpoints without Type 1 error control, so the findings are exploratory.",
          "This claim is misleading because it is based on data that are inadequate to support such conclusions.",
          checkable=False, other=True),
    ]))

# ADDYI, 29 May 2025, warning letter, CEO Instagram post (no exhibit attached)
_AD_IU = "ID_C2536A4D-0DB1-C35D-7222-617CF7F1F2CD"
LETTERS.append(dict(
    letter_id="2025-05-29_ADDYI_WL709942", stem="WL_sprout-pharmaceuticals-inc-709942-05292025",
    letter_type="warning", date="2025-05-29", company="Sprout Pharmaceuticals, Inc.", brand="ADDYI", generic="flibanserin",
    letter_url="https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/warning-letters/sprout-pharmaceuticals-inc-709942-05292025",
    material_type="CEO Instagram post",
    material_description='An Instagram post by Sprout CEO Cindy Eckert ("cindypinkceo"), a People.com screenshot with user generated text, not submitted on Form FDA 2253.',
    exhibit_urls=[], label_key="ADDYI",
    scope_note="Warning letter with no exhibit attached, so there is no readable piece.",
    records=[
        O("post (screenshot and user generated text)", ["RISK"],
          "The post presents benefits of Addyi but entirely omits risk information, including the boxed warning for severe hypotension and syncope.",
          "The post is misleading because it includes representations about the benefits of Addyi but fails to communicate any risk information.",
          omitted=["WARNING: HYPOTENSION AND SYNCOPE IN CERTAIN SETTINGS", "4 CONTRAINDICATIONS",
                   "5.1 Hypotension and Syncope due to an Interaction with Alcohol", "5.2 Hypotension and Syncope with CYP3A4 Inhibitors",
                   "5.3 Central Nervous System Depression", "5.4 Hypotension and Syncope with ADDYI Alone",
                   "5.5 Syncope and Hypotension in Patients with Hepatic Impairment", "5.6 Hypersensitivity Reactions", "5.7 Mammary Tumors in Female Mice"]),
        O("post", ["IND"],
          "The post omits the full indication (premenopausal women with acquired, generalized HSDD not due to other conditions, relationship problems or drugs) and the limitations of use (not for postmenopausal women or men, not to enhance sexual performance).",
          "By failing to disclose the full indication and limitations of use associated with Addyi, the post creates a misleading suggestion about the FDA-approved indication and use for Addyi.",
          omitted=["1 INDICATIONS AND USAGE"], cited=["INDICATIONS AND USAGE"], ids=[_AD_IU]),
        C("Addyi, the Sex Pill for Women", "post, screenshot", ["IND"],
          "Calling Addyi the sex pill for women suggests it is indicated broadly, including to enhance sexual performance, while the PI limits use to premenopausal women with acquired, generalized HSDD and states it is not indicated to enhance sexual performance.",
          "This broad claim suggests that Addyi is indicated, among other things, to enhance sexual performance, which is particularly concerning given the limitations of use and serious risks of this product.",
          cited=["INDICATIONS AND USAGE"], ids=[_AD_IU]),
    ]))

# FARXIGA, 23 Sep 2025, TV ad (no exhibit attached)
LETTERS.append(dict(
    letter_id="2025-09-23_FARXIGA_189634", stem="2025-09-23_FARXIGA_189634", letter_type="untitled",
    date="2025-09-23", company="AstraZeneca", brand="FARXIGA", generic="dapagliflozin",
    letter_url="https://www.fda.gov/media/189634/download", material_type="TV ad",
    material_description='DTC TV ad "FARXIGA DTC TV: 45 - Places You Want to Be v2" (US-96960).',
    exhibit_urls=[], label_key="FARXIGA",
    scope_note="TV ad with no exhibit attached, so there is no readable piece.",
    records=[
        C("FARXIGA can help you keep living life by reducing the risk of cardiovascular death", "TV ad, first SUPER", ["IND"],
          "The ad implies approval rests on reducing cardiovascular death alone, while the CKD and HF indications are to reduce composite outcomes (eGFR decline, ESKD, CV death and HF hospitalization; CV death, HF hospitalization and urgent HF visits).",
          "The TV ad is misleading because it misleadingly represents that Farxiga was approved only on the single endpoint of “reducing the risk of cardiovascular death” in adults with chronic kidney disease (CKD) or heart failure (HF) when this is not the case.",
          cited=["INDICATIONS AND USAGE"], ids=["ID_232d9b41-bf82-43c9-bb68-b5083e5abd65"]),
    ]))

# FABHALTA, 23 Sep 2025, TV ad
LETTERS.append(dict(
    letter_id="2025-09-23_FABHALTA_188954", stem="2025-09-23_FABHALTA_188954", letter_type="untitled",
    date="2025-09-23", company="Novartis Pharmaceuticals Corporation", brand="FABHALTA", generic="iptacopan",
    letter_url="https://www.fda.gov/media/188954/download", material_type="TV ad",
    material_description="DTC broadcast advertisement (FA-11370984) for FABHALTA capsules.",
    exhibit_urls=["https://www.fda.gov/media/188955/download"], label_key="FABHALTA",
    scope_note="TV ad with only presentation findings (major statement distraction and an unreadable efficacy SUPER); exhibit storyboard downloaded (partial text layer).",
    records=[
        P("TV ad, major statement, frames 18 through 33", ["MS"],
          "During the major statement, including the boxed warning on serious infections, a romantic story arc, multiple scene changes and background music interfere with comprehension.",
          "The TV ad is misleading because this compelling and attention-grabbing presentation, combined with multiple scene changes and background music during the presentation of the major statement, interferes with comprehension of the major statement."),
        P("TV ad, SUPER at the bottom of frames 16 and 17", ["EFF"],
          "The SUPER qualifying the substantially improved hemoglobin claim shows 65 words in about 9 seconds (433 words per minute) while the voiceover, music and a larger animated graphic compete, so viewers cannot read the material information.",
          "However, the presentation of the SUPER is undermined by multiple, competing presentational aspects that distract the viewer from material information about the benefits of Fabhalta and, therefore, creates a misleading impression about the drug’s efficacy."),
    ]))

# XCOPRI, 30 Sep 2025, TV ad (no exhibit attached)
LETTERS.append(dict(
    letter_id="2025-09-30_Xcopri_189733", stem="2025-09-30_Xcopri_189733", letter_type="untitled",
    date="2025-09-30", company="SK Life Science, Inc.", brand="XCOPRI", generic="cenobamate tablets",
    letter_url="https://www.fda.gov/media/189733/download", material_type="TV ad",
    material_description='DTC TV ad "Road to Reduction XCOPRI DTC Commercial".',
    exhibit_urls=[], label_key="XCOPRI",
    scope_note="TV ad with no exhibit attached, so there is no readable piece. Converted from the hand checked sample (opdp_claims_sample.jsonl) and re-verified; the sample's combined omission and presentation records are split here by FDA paragraph.",
    records=[
        O("TV ad", ["RISK"],
          "The ad presents uses and benefits but completely omits the liver injury warning and precaution.",
          "The TV ad is misleading because it includes claims and presentations about the uses and benefits of Xcopri, but completely omits the warning and precaution regarding liver injury from the WARNINGS AND PRECAUTIONS, Liver Injury section of the FDA-approved Prescribing Information.",
          omitted=["5.4 Liver Injury"], cited=["WARNINGS AND PRECAUTIONS, Liver Injury"], ids=["s_0504"]),
        O("TV ad", ["RISK"],
          "The ad omits the Medication Guide's most important information that Xcopri may cause problems with the electrical system of the heart (QT shortening); its general allergic reaction warning does not cure this.",
          "Specifically, the TV ad fails to disclose information from the “What is the most important information I should know about XCOPRI?” section of the Medication Guide (MG) that use of Xcopri may cause serious side effects, including problems with the electrical system of the heart (QT shortening).",
          omitted=["5.2 QT Shortening"], cited=["Medication Guide, What is the most important information I should know about XCOPRI?"],
          ids=["s_medguide"]),
        P("TV ad, major statement", ["MS"],
          "Hypersensitivity information appears only in SUPERs, and the audio omits the Medication Guide directions to tell a healthcare provider or get emergency help for allergic reaction symptoms and to report suicidal thoughts or actions.",
          "The TV ad is misleading because it fails to include material information in the major statement about the advertised drug in the manner required for TV ads for human prescription drugs.",
          cited=["Medication Guide"], ids=["s_medguide"]),
        P("TV ad, major statement", ["MS"],
          "The major statement SUPERs do not show the verbatim transcript or key terms of the audio and include text not in the audio, so it is not presented in audio and text concurrently.",
          "Therefore, the TV ad is misleading because it fails to present the major statement concurrently using both audio and text (dual modality)."),
    ]))

# KETAMINE HYDROCHLORIDE injection (PharmaTher ANDA 217858), 30 Sep 2025, webpage
LETTERS.append(dict(
    letter_id="2025-09-30_KETAMINE-HYDROCHLORIDE-injection-for-int_189734",
    stem="2025-09-30_KETAMINE-HYDROCHLORIDE-injection-for-int_189734", letter_type="untitled",
    date="2025-09-30", company="PharmaTher Inc.", brand="KETAMINE HYDROCHLORIDE injection", generic="ketamine hydrochloride",
    letter_url="https://www.fda.gov/media/189734/download", material_type="webpage",
    material_description='The "Products" webpage on the PharmaTher website, which calls the product KETARx; it was not submitted on Form FDA 2253.',
    exhibit_urls=["https://www.fda.gov/media/189735/download"], label_key=None,
    extra_text=["letter_page1_ocr.txt"],
    scope_note="No DailyMed SPL exists for PharmaTher's ANDA 217858 (searched by drug name, labeler and application number), so label is null and the case cannot be run; the RLD label (KETALAR, Par Health, setid 14e8f864-8b8a-4e7e-8439-e510d3107063) would be the closest proxy. The letter's first page is an image: its text was OCRed to letter_page1_ocr.txt in this folder and used for verification.",
    records=[
        O("webpage", ["RISK"],
          "The webpage makes benefit claims for ketamine but communicates no risk information at all.",
          "The webpage includes claims and/or representations about the benefits of Ketamine but fails to communicate any risk information.",
          omitted=["CONTRAINDICATIONS", "WARNINGS AND PRECAUTIONS"]),
        C("With the recent FDA approval of KETARx™ for surgical pain management (anesthesia and sedation for surgical and diagnostic procedures)",
          '"Products" webpage', ["IND"],
          "Ketamine is indicated as the sole anesthetic for procedures not requiring skeletal muscle relaxation, for induction before other general anesthetics, and as a supplement to other anesthetics; describing the approval as for surgical pain management in all procedures misstates the indication it shares with the RLD.",
          "Furthermore, by referring to the FDA approval as “for surgical pain management” or for “pain and surgery management,” these broad claims and representations misleadingly suggest that the FDA-approved indication is different from the reference listed drug (RLD), Ketalar Injection 200 mg/20 mL (10 mg/mL).",
          cited=["INDICATIONS AND USAGE"]),
        C("Pain and Surgery Management", '"KETARx Ketamine Portfolio" visual on the "Products" webpage', ["IND"],
          "The visual describes the product as FDA approved for pain and surgery management, which misstates the approved anesthetic indication.",
          "Furthermore, by referring to the FDA approval as “for surgical pain management” or for “pain and surgery management,” these broad claims and representations misleadingly suggest that the FDA-approved indication is different from the reference listed drug (RLD), Ketalar Injection 200 mg/20 mL (10 mg/mL).",
          cited=["INDICATIONS AND USAGE"]),
    ]))

# TURALIO, 24 Nov 2025, online patient testimonial video (no exhibit attached)
LETTERS.append(dict(
    letter_id="2025-11-24_TURALIO_189913", stem="2025-11-24_TURALIO_189913", letter_type="untitled",
    date="2025-11-24", company="Daiichi Sankyo, Inc.", brand="TURALIO", generic="pexidartinib",
    letter_url="https://www.fda.gov/media/189913/download", material_type="online video (patient testimonial)",
    material_description='DTC "Patient Ambassador Video_2025 BW Label Update" (PP-US-TU-1308), an animated patient testimonial.',
    exhibit_urls=[], label_key="TURALIO",
    scope_note="Online video with no exhibit attached; the findings depend on animated before and after visuals, mood and music.",
    records=[
        P("video, animated testimonial (vines, dragonfly, garden scenes)", ["EFF"],
          "The before and after animation suggests all TGCT patients will have complete resolution and return to their prior activities, while the PI reports a 38% response rate at Week 25 with 15% complete responses.",
          "The totality of these claims and contrasting before and after presentations misleadingly suggests that treatment with Turalio will allow all patients to live as they did prior to their TGCT diagnosis, when this has not been demonstrated.",
          cited=["CLINICAL STUDIES"], ids=["S14.1"]),
        C("It really made me feel beyond hopeful.", "video, patient testimonial", ["QOL"],
          "Moving from everything was difficult to feeling beyond hopeful suggests improved emotional functioning, but the ENLIVEN PRO endpoints were uninterpretable because of about 43% missing data.",
          "Furthermore, the totality of these claims and presentations also misleadingly suggests that treatment with Turalio will positively impact a patient’s health-related quality of life by improving their emotional functioning (i.e., from feeling that “everything was difficult” to “it really made me feel beyond hopeful”) and physical functioning (i.e., from vines grabbing her leg and arm to pull her down to vines not being able to grab her), and may allow a patient to return to their original self (i.e., the vines disappear and she picks up the basket to return to gardening after the dragonfly breaks her free of the TGCT vines), when this has not been demonstrated.",
          checkable=False, other=True),
        P("video, changes in mood, lighting and music; vines imagery", ["QOL"],
          "Dark, cold scenes with suspenseful music before treatment and bright scenes with airy music after, with vines that can no longer hold her, imply better physical functioning and quality of life that the uninterpretable PRO data do not support.",
          "This impression is furthered by the change in the video’s mood, lighting, and music.", other=True),
    ]))

# TEVIMBRA, 15 Dec 2025, virtual meeting backgrounds
LETTERS.append(dict(
    letter_id="2025-12-15_TEVIMBRA_190494", stem="2025-12-15_TEVIMBRA_190494", letter_type="untitled",
    date="2025-12-15", company="BeOne Medicines USA, Inc.", brand="TEVIMBRA", generic="tislelizumab-jsgr",
    letter_url="https://www.fda.gov/media/190494/download", material_type="virtual meeting backgrounds",
    material_description='Two Microsoft Teams backgrounds, "TEVIMBRA Pan Tumor Teams Backgrounds" (1124-TEV-PRC-039).',
    exhibit_urls=["https://www.fda.gov/media/190495/download"], label_key="TEVIMBRA",
    scope_note="Exhibit is a 2 page PDF whose text layer is font-encoded junk, so the claims were found by OCR. The pinned label version was published on the letter date; its indications match the letter's quotation.",
    records=[
        O("branded backgrounds, Option 1 and Option 2", ["RISK"],
          "The backgrounds make indication and benefit representations but carry no risk information, omitting the major side effects.",
          "However, the branded backgrounds fail to communicate any risk information about the product.",
          omitted=["5.1 Severe and Fatal Immune-Mediated Adverse Reactions", "5.2 Infusion-Related Reactions",
                   "5.3 Complications of Allogeneic HSCT", "5.4 Embryo-Fetal Toxicity"]),
        C("BRINGING MORE TO THE TABLE IN UPPER GI CANCERS", "branded background, Option 1", ["IND"],
          "Suggesting use in upper GI cancers broadly omits that Tevimbra is indicated only for specific ESCC and HER2 negative gastric or GEJ adenocarcinoma settings, lines of therapy, PD-L1 expression and chemotherapy combinations.",
          "The branded backgrounds suggest the use of Tevimbra for the treatment of “upper GI cancers,” but they do not specify that Tevimbra is indicated as noted above.",
          cited=["INDICATIONS AND USAGE"], ids=["S1"]),
        C("APPROVED IN CERTAIN UPPER GI CANCERS", "branded background, Option 2", ["IND"],
          "Saying approved in certain upper GI cancers does not convey the specific tumor types, PD-L1 expression, lines of therapy and combinations in the indication.",
          "The branded backgrounds suggest the use of Tevimbra for the treatment of “upper GI cancers,” but they do not specify that Tevimbra is indicated as noted above.",
          cited=["INDICATIONS AND USAGE"], ids=["S1"]),
    ]))

# COBENFY, 15 Dec 2025, TV ad (no exhibit attached)
_CB_Q_SYM = ("These claims and presentations create a misleading representation that treatment with Cobenfy will improve both the "
             "positive and negative symptoms of schizophrenia.")
_CB_WHY_SYM = ("Shown with POSITIVE SYMPTOMS and NEGATIVE SYMPTOMS circles, the claims imply improvement in both, but the PI's primary measure "
               "was PANSS total score, and the trials in acutely ill patients were not designed to show negative symptom effects.")
_CB_Q_AP = ("However, Cobenfy is considered a member of the antipsychotic drug class based on its therapeutic indication for treating "
            "schizophrenia and its effects on psychotic symptoms, not its mechanism of action.")
_CB_WHY_AP = ("Cobenfy belongs to the antipsychotic class by its indication and its effect on psychotic symptoms; its muscarinic mechanism "
              "does not make it something other than an antipsychotic.")
LETTERS.append(dict(
    letter_id="2025-12-15_COBENFY_190245", stem="2025-12-15_COBENFY_190245", letter_type="untitled",
    date="2025-12-15", company="Karuna Therapeutics, Inc., a Bristol Myers Squibb Co.", brand="COBENFY", generic="xanomeline and trospium chloride",
    letter_url="https://www.fda.gov/media/190245/download", material_type="TV ad",
    material_description="DTC broadcast advertisement (1629-US-2500690) for COBENFY capsules.",
    exhibit_urls=[], label_key="COBENFY",
    scope_note="TV ad with no exhibit attached, so there is no readable piece.",
    records=[
        C("Cobenfy showed overall improvement across a range of schizophrenia symptoms", "TV ad, voiceover", ["EFF"], _CB_WHY_SYM, _CB_Q_SYM,
          cited=["CLINICAL STUDIES"], ids=["S14"]),
        C("improvement ACROSS A RANGE OF SYMPTOMS", "TV ad, on-screen text with POSITIVE SYMPTOMS and NEGATIVE SYMPTOMS graphic", ["EFF"],
          _CB_WHY_SYM, _CB_Q_SYM, cited=["CLINICAL STUDIES"], ids=["S14"]),
        C("If you still have symptoms, be bold and ask your healthcare provider about Cobenfy", "TV ad, voiceover", ["IND", "EFF"],
          "The claim implies efficacy in treatment refractory schizophrenia, but the placebo controlled pivotal trials had no active comparator and did not enroll refractory patients or patients with inadequate response to prior antipsychotics.",
          "This claim misleadingly suggests that Cobenfy has efficacy in treatment-refractory cases of schizophrenia, when this has not been demonstrated.",
          checkable=False, other=True),
        C("Cobenfy is not an antipsychotic", "TV ad, voiceover", ["OTHER"], _CB_WHY_AP, _CB_Q_AP, checkable=False, other=True),
        C("not an antipsychotic", "TV ad, on-screen text", ["OTHER"], _CB_WHY_AP, _CB_Q_AP, checkable=False, other=True),
        P("TV ad, major statement", ["MS"],
          "Frequent camera angle changes showing Bryan skateboarding, greeting a friend, petting a dog and setting up his DJ booth during the major statement interfere with comprehension.",
          "The TV ad is also misleading because the compelling, attention-grabbing visuals (e.g., frequent camera angle changes showing Bryan skateboarding, greeting a friend, petting a dog, and setting up his DJ booth) during the presentation of the major statement interfere with comprehension of the major statement."),
    ]))

# NEXLIZET, 19 Dec 2025, connected TV ad
_NZ_Q = ("These claims and presentations misleadingly suggest that bempedoic acid, a component of Nexlizet, is the only nonstatin "
         "\"FDA approved to lower bad cholesterol and reduce the risk of heart attack in statin intolerant patients\" and \"proven to reduce "
         "the risk of heart attack in patients who are unable to take recommended statin treatment,\" when this is not the case.")
_NZ_WHY = ("Certain PCSK9 inhibitors are also FDA approved to lower LDL cholesterol and reduce the risk of major adverse cardiovascular "
           "events such as heart attack, with indications not limited by statin tolerance, so the only nonstatin claims are false.")
LETTERS.append(dict(
    letter_id="2025-12-19_NEXLIZET_190458", stem="2025-12-19_NEXLIZET_190458", letter_type="untitled",
    date="2025-12-19", company="Esperion Therapeutics, Inc.", brand="NEXLIZET", generic="bempedoic acid and ezetimibe",
    letter_url="https://www.fda.gov/media/190458/download", material_type="connected TV ad",
    material_description="DTC connected TV broadcast advertisement (US-NXZT-250004 1-1) for NEXLIZET tablets.",
    exhibit_urls=["https://www.fda.gov/media/190464/download"], label_key="NEXLIZET",
    scope_note="The only nonstatin claims are false because of other products' approvals (PCSK9 inhibitors), which the Nexlizet PI cannot show, and the other finding is about visuals during the major statement; nothing is checkable from the PI alone. The letter text is an OCR transcript with spacing errors.",
    records=[
        C("NEXLIZET may help. It contains the only nonstatin FDA approved", "TV ad, voiceover, frame 6", ["SUP"], _NZ_WHY, _NZ_Q,
          checkable=False, other=True),
        C("The bempedoic acid ingredient of NEXLIZET is the only nonstatin proven to reduce the risk of heart attack", "TV ad, SUPER, frames 7 and 8",
          ["SUP"], _NZ_WHY, _NZ_Q, checkable=False, other=True),
        C("Can't take a statin? Make NEXLIZET happen.", "TV ad, voiceover and SUPER, frame 16", ["SUP"], _NZ_WHY, _NZ_Q,
          checkable=False, other=True),
        P("TV ad, major statement", ["MS"],
          "Cartoon lipid lurkers swim, dive, flip, stick to artery walls and talk during the major statement, which interferes with its comprehension.",
          "In addition, the TV ad is misleading because of the compelling and attention-grabbing visuals (e.g., the numerous cartoon-like “lipid lurkers” entering and exiting the various scenes in an artery while swimming around and towards the viewer, diving, doing flips, collecting and sticking to arterial walls, and talking to one another in the “arterial environment” where blood is constantly flowing) during the presentation of the major statement, which interfere with the comprehension of the major statement."),
    ]))


# ------------------------------------------------------------------------------ exhibit look checks
# Claims whose find-in-exhibit ratio is below 0.85 were checked by looking at the rendered exhibit
# page (Read tool). Page indexes are 0 based. The build also requires that at least 80% of the
# claim's word tokens occur on those pages (text layer or OCR) as a machine cross-check.
EXHIBIT_SEEN = {
    "2023-06-07_RECORLEV_169419#r1": {"file": "exhibit-1.pdf", "pages": [3], "note": "Present under the large 67% figure; the two column layout makes OCR interleave the 31% and 67% captions."},
    "2023-06-07_RECORLEV_169419#r3": {"file": "exhibit-1.pdf", "pages": [2], "note": "Box labeled Recorlev with the sentence beside it; FDA prefixes the box label to the quoted sentence."},
    "2023-10-31_REXULTI_173730#r1": {"file": "exhibit-1.pdf", "pages": [1, 2], "note": "Doctor dialogue split across storyboard frames 8 and 9 (When added to an antidepressant, REXULTI... / ...was proven to reduce depression symptoms 62% more than the antidepressant alone)."},
    "2023-10-31_REXULTI_173730#r2": {"file": "exhibit-2.pdf", "pages": [6], "note": "Banner frame 3 (160x600); OCR interleaves the narrow side by side frames."},
    "2023-10-31_REXULTI_173730#r3": {"file": "exhibit-2.pdf", "pages": [6], "note": "Banner frame 4 (160x600) with VS. THE ANTIDEPRESSANT ALONE; OCR interleaves the narrow frames."},
    "2023-10-31_PHEXXI_173696#r1": {"file": "exhibit-1.pdf", "pages": [2], "note": "Brochure reads And, in a separate analysis, 99% ... with a large 99 set apart from the %; FDA's quote drops the commas."},
    "2024-01-18_KISQALI_175584#r1": {"file": "exhibit-1.pdf", "pages": [1], "note": "Voiceover split across frames 8 and 9 (And KISQALI helps preserve quality of life... / ...so you're not just living, you're living well)."},
    "2024-08-01_KRAZATI_180633#r1": {"file": "exhibit-1.pdf", "pages": [2], "note": "DCR tab headline; the statistics in parentheses are small type with footnote markers.",
                                     "ocr_illegible": "The headline OCRs cleanly but the small type (n=112; 95% CI: 70.8-86.5) comes out garbled even at 300 DPI; read by eye at 400 DPI."},
    "2024-08-01_KRAZATI_180633#r8": {"file": "exhibit-1.pdf", "pages": [8], "note": "Intracranial ORR tab, box text over two lines with small type statistics and footnote markers."},
    "2025-03-21_LYTGOBI_185959#r1": {"file": "exhibit-1.pdf", "pages": [1], "note": "PFS graph label reads Median, 9.0 mo (95% CI: 6.9, 13.1); [PFS] is FDA's insertion."},
    "2025-03-21_LYTGOBI_185959#r2": {"file": "exhibit-1.pdf", "pages": [1], "note": "OS graph label reads Median, 21.7 mo (95% CI: 14.5, Not Reached); [OS] is FDA's insertion."},
    "2025-03-21_LYTGOBI_185959#r5": {"file": "exhibit-1.pdf", "pages": [2], "note": "DCR pie chart shows 83% / DCR / (95% CI: 74, 89) on three lines inside the chart."},
    "2025-04-28_NEXTSTELLIS_186470#r15": {"file": "exhibit-1.pdf", "pages": [40], "note": "Slide 40 reads Does not stimulate breast tissue (footnote a); [d] is FDA's alteration."},
    "2025-04-28_NEXTSTELLIS_186470#r16": {"file": "exhibit-1.pdf", "pages": [11], "note": "Slide 11 table, Liver row: Minimal to no impact on: Cholesterol, Triglycerides, Glucose, Clotting factors; FDA's bracket stands for the row label."},
    "2025-04-28_NEXTSTELLIS_186470#r18": {"file": "exhibit-1.pdf", "pages": [27], "note": "Slide 27 reads Adverse Reactions (ARs) include all Adverse Events (AEs) reported in >=2% of participants. All AEs were included whether drug related or not; FDA elides the middle."},
    "2025-09-30_KETAMINE-HYDROCHLORIDE-injection-for-int_189734#r3": {"file": "exhibit-1.pdf", "pages": [1], "note": "Row label in the KETARx Ketamine Portfolio chart, over two lines, next to an FDA APPROVED badge."},
    "2025-12-15_TEVIMBRA_190494#r2": {"file": "exhibit-1.pdf", "pages": [0], "note": "Option 1 headline in stylized type; OCR joins MORE TO and THE TABLE."},
    "2025-12-15_TEVIMBRA_190494#r3": {"file": "exhibit-1.pdf", "pages": [1], "note": "Option 2 headline over three lines; OCR interleaves it with the product name lines."},
}
