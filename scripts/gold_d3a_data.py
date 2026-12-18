"""Hand-built gold records for part d3a: the 32 OPDP letters dated 2025-09-09 whose brand starts with A to K.

Each letter lists its records. Claim and quote strings are typed from the letter; gold_d3a_build.py
restores the letter's exact characters (curly quotes, dashes) and verifies every string against the
letter text before writing anything. Section ids come from the pinned label XML (gold_tools sections).

Checkability rule used throughout: checkable_from_label is true when the fact FDA's objection rests on is
in the pinned PI (numbers, endpoints, durations, mechanism text, trial design such as "single-arm", warnings);
it is false, with needs_other_reference true, when FDA relies on facts the PI does not contain (post hoc or
exploratory analysis details, PRO instrument validity, rollover enrichment, guideline versions, other
products' labels, FDA's statement that no supporting data exist). Presentation records (visuals, audio,
layout, timing) are false/false because a text check of the piece cannot see them.
"""
from __future__ import annotations

PART = "d3a"
DATE = "2025-09-09"

# Pinned with `gold_tools.py label <BRAND> 2025-09-09 --company <C>` (latest DailyMed version published on or before the
# letter date). CALQUENCE: the letter names capsules but cites NDA 216387, which the tablet SPL below carries.
LABELS = {
    'ADZENYS_XR-ODT': {'setid': 'c1179269-00b5-48ea-972d-31e614e99b7e', 'version': 13, 'published_date': '2025-04-14', 'effective_date': '20250402', 'path': 'data/raw/labels/c1179269-00b5-48ea-972d-31e614e99b7e/v13.xml'},
    'AMVUTTRA': {'setid': '8db0facb-81b6-4006-9239-27dc6409c5d3', 'version': 7, 'published_date': '2025-03-31', 'effective_date': '20250325', 'path': 'data/raw/labels/8db0facb-81b6-4006-9239-27dc6409c5d3/v7.xml'},
    'ANKTIVA': {'setid': 'eae31db8-3e7a-d9e0-708d-74419d1b50ff', 'version': 9, 'published_date': '2025-06-26', 'effective_date': '20250624', 'path': 'data/raw/labels/eae31db8-3e7a-d9e0-708d-74419d1b50ff/v9.xml'},
    'APRETUDE': {'setid': '4338428e-43d4-4e02-ac9d-bd98e738a7da', 'version': 8, 'published_date': '2025-04-21', 'effective_date': '20250411', 'path': 'data/raw/labels/4338428e-43d4-4e02-ac9d-bd98e738a7da/v8.xml'},
    'ATTRUBY': {'setid': '913552ef-875d-4cb7-bf05-a7d20a394c38', 'version': 5, 'published_date': '2025-09-08', 'effective_date': '20250822', 'path': 'data/raw/labels/913552ef-875d-4cb7-bf05-a7d20a394c38/v5.xml'},
    'AUSTEDO_XR': {'setid': '7ea3c60a-45c7-44cc-afc2-d87fa53993c0', 'version': 35, 'published_date': '2025-03-24', 'effective_date': '20250228', 'path': 'data/raw/labels/7ea3c60a-45c7-44cc-afc2-d87fa53993c0/v35.xml'},
    'AUVELITY': {'setid': 'dcefda7c-9a68-278e-e053-2995a90aec79', 'version': 8, 'published_date': '2024-09-20', 'effective_date': '20240918', 'path': 'data/raw/labels/dcefda7c-9a68-278e-e053-2995a90aec79/v8.xml'},
    'BIMZELX': {'setid': '26b88358-871f-4c80-9d80-b2fb16477f81', 'version': 14, 'published_date': '2025-06-18', 'effective_date': '20250616', 'path': 'data/raw/labels/26b88358-871f-4c80-9d80-b2fb16477f81/v14.xml'},
    'CALQUENCE': {'setid': 'b1409184-3267-4d8c-8f17-4e01f69828b1', 'version': 7, 'published_date': '2025-02-21', 'effective_date': '20250116', 'path': 'data/raw/labels/b1409184-3267-4d8c-8f17-4e01f69828b1/v7.xml'},
    'CAMZYOS': {'setid': '669c936b-3ee6-4e36-8a22-79dd11b1255b', 'version': 8, 'published_date': '2025-05-01', 'effective_date': '20250417', 'path': 'data/raw/labels/669c936b-3ee6-4e36-8a22-79dd11b1255b/v8.xml'},
    'CONTRAVE': {'setid': '485ff360-32c8-11df-928b-0002a5d5c51b', 'version': 25, 'published_date': '2025-05-12', 'effective_date': '20250507', 'path': 'data/raw/labels/485ff360-32c8-11df-928b-0002a5d5c51b/v25.xml'},
    'COTEMPLA_XR-ODT': {'setid': '33f70f58-c871-42c8-8adb-345caeafefcd', 'version': 14, 'published_date': '2025-08-25', 'effective_date': '20250821', 'path': 'data/raw/labels/33f70f58-c871-42c8-8adb-345caeafefcd/v14.xml'},
    'DANZITEN': {'setid': 'd288d165-3505-49bb-9b2e-124490d65f49', 'version': 3, 'published_date': '2025-07-31', 'effective_date': '20250728', 'path': 'data/raw/labels/d288d165-3505-49bb-9b2e-124490d65f49/v3.xml'},
    'FASENRA': {'setid': 'da6aca1a-19ed-44a4-abb7-696c7d58b784', 'version': 26, 'published_date': '2024-10-18', 'effective_date': '20240917', 'path': 'data/raw/labels/da6aca1a-19ed-44a4-abb7-696c7d58b784/v26.xml'},
    'FRUZAQLA': {'setid': '186d786e-dc8a-45f2-b5e1-01ac0201879f', 'version': 5, 'published_date': '2025-03-10', 'effective_date': '20250306', 'path': 'data/raw/labels/186d786e-dc8a-45f2-b5e1-01ac0201879f/v5.xml'},
    'FYARRO': {'setid': '0f9bb784-53e2-46f9-a65d-1c6c2a230eaf', 'version': 6, 'published_date': '2024-10-30', 'effective_date': '20241028', 'path': 'data/raw/labels/0f9bb784-53e2-46f9-a65d-1c6c2a230eaf/v6.xml'},
    'ICLUSIG': {'setid': '16d804b6-4957-43ee-b18c-3b36ec37c5ac', 'version': 17, 'published_date': '2024-12-23', 'effective_date': '20241219', 'path': 'data/raw/labels/16d804b6-4957-43ee-b18c-3b36ec37c5ac/v17.xml'},
    'IMDELLTRA': {'setid': '1e7b6163-5d83-42ea-82c9-cf7620cdc782', 'version': 3, 'published_date': '2024-07-18', 'effective_date': '20240516', 'path': 'data/raw/labels/1e7b6163-5d83-42ea-82c9-cf7620cdc782/v3.xml'},
    'INGREZZA': {'setid': '4c970164-cafb-421f-9eb5-c226ef0a3417', 'version': 32, 'published_date': '2025-02-21', 'effective_date': '20250204', 'path': 'data/raw/labels/4c970164-cafb-421f-9eb5-c226ef0a3417/v32.xml'},
    'JARDIANCE': {'setid': 'faf3dd6a-9cd0-39c2-0d2e-232cb3f67565', 'version': 29, 'published_date': '2025-04-10', 'effective_date': '20250407', 'path': 'data/raw/labels/faf3dd6a-9cd0-39c2-0d2e-232cb3f67565/v29.xml'},
    'JEUVEAU': {'setid': '17a914c1-e54b-4b50-965d-b0fd9111bba4', 'version': 8, 'published_date': '2023-12-14', 'effective_date': '20230428', 'path': 'data/raw/labels/17a914c1-e54b-4b50-965d-b0fd9111bba4/v8.xml'},
    'JUBLIA': {'setid': '922d4d25-c530-11e1-9b21-0800200c9a66', 'version': 21, 'published_date': '2025-08-18', 'effective_date': '20250701', 'path': 'data/raw/labels/922d4d25-c530-11e1-9b21-0800200c9a66/v21.xml'},
    'KESIMPTA': {'setid': '6a8a3f53-2062-48ff-9dbe-b939df133ca3', 'version': 10, 'published_date': '2025-08-25', 'effective_date': '20250818', 'path': 'data/raw/labels/6a8a3f53-2062-48ff-9dbe-b939df133ca3/v10.xml'},
    'KISQALI': {'setid': 'aaeaef94-f3f5-4367-8ea2-b181d7be2da8', 'version': 25, 'published_date': '2025-08-08', 'effective_date': '20250728', 'path': 'data/raw/labels/aaeaef94-f3f5-4367-8ea2-b181d7be2da8/v25.xml'},
}

# Claims on the exhibit whose OCR ratio is 0.8 to 0.85 and that were confirmed by viewing the page with the Read tool
# (letter_id, claim prefix). Filled after review; see gold_d3a_build.py.
EXHIBIT_CONFIRMED: set[tuple[str, str]] = {
    ("2025-09-09_JEUVEAU_188902", "BoNT/A with NAPs effectively reduce glabellar strain"),  # 0.846, left edge clipped in the capture
    ("2025-09-09_ICLUSIG_188900", "PFS 50% estimated at 5 years"),            # 0.825, ring graphic around the number
    ("2025-09-09_ICLUSIG_188900", "Total CP-CML patient population: 73%"),    # 0.825
    ("2025-09-09_ICLUSIG_188900", "T315I: 66%"),                              # 0.812
    ("2025-09-09_CONTRAVE_188701", "It is designed to work in 2 ways"),       # 0.849, AVO split over frames 19-20 on one page
    ("2025-09-09_BIMZELX_188691", "Bimzelx (logo) CAN DELIVER TRANSFORMATIVE RELIEF OF HS SYMPTOMS"),  # 0.848, logo frame
    ("2025-09-09_BIMZELX_188693", "I was known for showing up and showing out"),  # 0.847, frames 1-2 on page 1
    ("2025-09-09_BIMZELX_188693", "Give yourself a chance to say"),               # 0.806, frames 13-14 on page 4
}


def C(claim, location, cats, reasoning, quote, cited=(), ids=(), checkable=True, other_ref=False):
    return dict(kind="claim", claim=claim, location=location, cats=list(cats), reasoning=reasoning, quote=quote,
                cited=list(cited), ids=list(ids), omitted=[], checkable=checkable, other_ref=other_ref)


def O(location, cats, reasoning, quote, omitted, cited=(), ids=()):
    return dict(kind="omission", claim=None, location=location, cats=list(cats), reasoning=reasoning, quote=quote,
                cited=list(cited), ids=list(ids), omitted=list(omitted), checkable=True, other_ref=False)


def P(location, cats, reasoning, quote, cited=(), ids=()):
    return dict(kind="presentation", claim=None, location=location, cats=list(cats), reasoning=reasoning,
                quote=quote, cited=list(cited), ids=list(ids), omitted=[], checkable=False, other_ref=False)


# ------------------------------------------------------------------ shared reasoning snippets

MS_VISUALS = "Attention-grabbing visuals during the major statement interfere with comprehension of the major statement."

# ------------------------------------------------------------------ letters

LETTERS: list[dict] = []

# ---------------------------------------------------------------- ADZENYS XR-ODT (warning letter)
ADZ_BW = "LINK_eccf353d-16cb-4adc-b791-b55642ef4195"
ADZ_CI = "LINK_60745078-f3ba-4a24-afba-c096ec295f44"
ADZ_WP = "LINK_62f6ef5f-23ac-48ad-aa8f-8a2eb876dc61"
LETTERS.append(dict(
    letter_id="2025-09-09_ADZENYS-XR-ODT_WL716599", text_file="WL_aytu-biopharma-716599-09092025.txt",
    brand="ADZENYS XR-ODT", generic="amphetamine", label_key="ADZENYS_XR-ODT",
    material_type="sponsored links (search ads)",
    material_description="Aytu Biopharma's sponsored links (Google search ads) for ADZENYS XR-ODT (amphetamine) extended-release orally disintegrating tablets, CII",
    exhibit_urls=["https://www.fda.gov/media/188772/download"],
    scope_note=("Warning letter about Google sponsored links. The exhibit is the Promotional Material PDF linked from the "
                "warning letter page (media 188772), which the curated row does not list. The missing established name is "
                "recorded as a presentation record (a labeling format requirement, not a label risk). The Form FDA-2253 "
                "submission failure is procedural and not recorded."),
    records=[
        O("sponsored links in search results (for example “Adzenys XR-ODT for ADHD.”)", ["RISK"],
          "The sponsored links make efficacy representations such as “Adzenys XR-ODT for ADHD.” but communicate no risk "
          "information at all for a Schedule II stimulant with a boxed warning for abuse, misuse and addiction. Link text "
          "such as “Medication Guide”, “Important Safety Info” or “Side Effects” does not cure the omission.",
          "The sponsored links are misleading because they include representations about the efficacy of Adzenys XR-ODT but fail to communicate any risk information.",
          omitted=["WARNING: ABUSE, MISUSE AND ADDICTION", "4. CONTRAINDICATIONS", "5.1 Abuse, Misuse, and Addiction",
                   "5.2 Risks to Patients with Serious Cardiac Disease", "5.3 Increased Blood Pressure and Heart Rate",
                   "5.4 Psychiatric Adverse Reactions", "5.5 Long-Term Suppression of Growth in Pediatric Patients",
                   "5.6 Peripheral Vasculopathy, including Raynaud's Phenomenon", "5.7 Serotonin Syndrome",
                   "5.8 Motor and Verbal Tics, and Worsening of Tourette’s Syndrome",
                   "5.9 Potential for Overdose Due to Medication Errors"],
          cited=["boxed warning", "contraindications", "warnings and precautions"], ids=[ADZ_BW, ADZ_CI, ADZ_WP]),
        P("sponsored links", ["OTHER"],
          "The sponsored links do not present the established name (amphetamine) prominently and in direct conjunction "
          "with the proprietary name, as required.",
          "The sponsored links fail to present the established name for Adzenys XR-ODT, thereby misbranding the product."),
    ]))

# ---------------------------------------------------------------- AMVUTTRA
AMV_CS = "S14.2"
AMV_LIFE = ("With scenes of two patients traveling and celebrating with family, the claims suggest Amvuttra lets patients "
            "be carefree about ATTR-CM, live as before diagnosis and broadly improve their quality of life. FDA notes that "
            "6-MWT and KCCQ-OS kept worsening in both arms through month 30, with only a slower decline on Amvuttra.")
AMV_Q = ("ATTR-CM is a chronic and progressively debilitating disease, and while treatment with Amvuttra may slow the progression "
         "of symptoms or functional decline, these data do not support suggestions that treatment with Amvuttra will relieve "
         "patients of concerns or burdens in their daily lives related to ATTR-CM, return them to a state prior to their "
         "diagnosis with ATTR-CM, or broadly improve their overall quality of life.")
LETTERS.append(dict(
    letter_id="2025-09-09_AMVUTTRA_188686", text_file="2025-09-09_AMVUTTRA_188686.txt",
    brand="AMVUTTRA", generic="vutrisiran", label_key="AMVUTTRA", material_type="TV ad",
    material_description="Direct-to-consumer broadcast advertisement (AMV-USA-00862) (TV ad)",
    exhibit_urls=[],
    scope_note=("TV ad with no exhibit attached by FDA, so there is no readable piece; out of scope. The pinned PI text "
                "reports only between-arm differences for 6-MWT and KCCQ-OS, so FDA's point that both arms kept worsening, "
                "and its facts on TTR reduction timing and first assessment times, are not in the PI."),
    records=[
        C("ATTR-CM can make it feel like you're missing out. But with Amvuttra, you don't just get a prescription, you get a ticket. One that may take you on a different journey.",
          "Audio voiceover (VO) 00:00-00:10", ["EFF", "QOL"], AMV_LIFE, AMV_Q, ["CLINICAL STUDIES"], [AMV_CS], False, True),
        C("…so you can choose your adventure, whether it's out there or right here.",
          "VO 00:30-00:37", ["EFF", "QOL"], AMV_LIFE,
          "The totality of these claims and presentations also misleadingly suggests that treatment with Amvuttra will broadly improve a patient's overall quality of life when this has not been demonstrated.",
          ["CLINICAL STUDIES"], [AMV_CS], False, True),
        C("Don't let ATTR-CM decide where tomorrow takes you….Amvuttra. Just the ticket for ATTR-CM.",
          "VO 00:49-00:52; 00:56-01:00", ["EFF", "QOL"], AMV_LIFE, AMV_Q, ["CLINICAL STUDIES"], [AMV_CS], False, True),
        C("It works to rapidly knock down TTR at the source",
          "VO 00:15-00:18, with SUPER: In ATTR-CM, TTR protein can misfold and build up in the body, causing symptoms.",
          ["EFF"],
          "The claim suggests Amvuttra quickly reduces TTR and so works fast. Maximum TTR reduction came by week six, while "
          "mortality and urgent heart failure outcomes were first assessed at three months and functional capacity and "
          "health status at six months, so leaving out these timeframes overstates how soon patients benefit.",
          "By omitting material information explaining these timeframes, the TV ad misleadingly suggests that Amvuttra has a faster onset of effect than what has been demonstrated.",
          checkable=False, other_ref=True),
    ]))

# ---------------------------------------------------------------- ANKTIVA
ANK_R = ("The webpage presents 36-month cystectomy avoidance and disease-specific survival from an updated presentation of "
         "QUILT-3.032. Because QUILT-3.032 was a single-arm study and these are time-to-event endpoints, the results are "
         "uninterpretable and cannot be attributed to Anktiva rather than the natural history of the disease.")
LETTERS.append(dict(
    letter_id="2025-09-09_ANKTIVA_188898", text_file="2025-09-09_ANKTIVA_188898.txt",
    brand="ANKTIVA", generic="nogapendekin alfa inbakicept-pmln", label_key="ANKTIVA", material_type="HCP webpage",
    material_description="“Efficacy and Safety” webpage on the ANKTIVA Healthcare Provider Branded Website (ANK-00079-US-v4.0)",
    exhibit_urls=["https://www.fda.gov/media/188893/download"],
    scope_note=("HCP webpage capture (one tall page, no text layer, OCR'd in strips with a layout-aware reading order). The claims keep the letter's nested "
                "bullet glyph 'o' between heading and value because the letter text prints it that way. The PI (section 14) "
                "describes QUILT-3.032 as a single-arm trial with complete response and duration of response endpoints, so "
                "the problem is visible from the PI."),
    records=[
        C("% of Responders Who Were Cystectomy Free At 36 Months o 84%",
          "“Efficacy and Safety” webpage", ["SEC", "EFF"], ANK_R,
          "These representations on the webpage misbrand Anktiva by misleadingly suggesting that QUILT-3.032 provided interpretable results regarding the effects of Anktiva on cystectomy avoidance and DSS, even though the design of the QUILT-3.032 study was not capable of establishing improvement on these time-to-event efficacy endpoints."),
        C("Disease-Specific Overall Survival at 36 Months o 99%",
          "“Efficacy and Safety” webpage", ["SEC", "EFF"], ANK_R,
          "However, as QUILT-3.032 was designed as a single-arm study (i.e., with no comparator arm) and cystectomy avoidance and DSS are time-to-event efficacy endpoints, the reported cystectomy avoidance and DSS results are uninterpretable; absent an appropriate comparator, it is not possible to determine if the observed effect is attributable to Anktiva or to other factor(s), such as the natural history of the disease."),
    ]))

# ---------------------------------------------------------------- APRETUDE
APR_WP = "ID_4b0811ab-1110-42f7-a018-8eb50e893cc0"
APR_R = ("Paired with sexually suggestive scenes, the claims suggest Apretude gives a sense of sexual freedom without the need "
         "to practice safer sex to reduce the risk of STIs. The PI's Warnings and Precautions say Apretude is used as part "
         "of a comprehensive prevention strategy that includes safer sex practices such as condoms, and the ad's statement "
         "that Apretude does not prevent other STIs does not cure the impression.")
APR_Q = "These claims and presentations misleadingly suggest that Apretude provides a sense of sexual freedom without the need to practice safer sex to reduce the risk of sexually transmitted infections (STIs)."
LETTERS.append(dict(
    letter_id="2025-09-09_APRETUDE_189906", text_file="2025-09-09_APRETUDE_189906.txt",
    brand="APRETUDE", generic="cabotegravir extended-release injectable suspension", label_key="APRETUDE",
    material_type="TV ad",
    material_description="Direct-to-consumer broadcast advertisement (TV ad) titled “A Game 60 TV Ad Pool Out 2025” (PM-US-CBT-STBD-250001)",
    exhibit_urls=["https://www.fda.gov/media/189907/download"],
    scope_note=("TV ad storyboard (six pages, no text layer). “You bring your A-game to everything you do.” and the "
                "attention-grabbing quote are verified against a re-extraction of the letter PDF that keeps real hyphens at "
                "line breaks (data/cases/2025-09-09_APRETUDE_189906/letter_text.txt), because the shared txt drops them "
                "(“Agame”, “attentiongrabbing”). The closing VO is split over the last two storyboard pages, so that claim "
                "is not contiguous on any one page (claim_in_exhibit false)."),
    records=[
        C("Playdate? You bring your A-game", "VO, opening scenes", ["RISK"], APR_R, APR_Q, ["WARNINGS AND PRECAUTIONS"], [APR_WP]),
        C("Ready to score? You bring your A-game", "VO, opening scenes", ["RISK"], APR_R,
          "This misleading impression is further exacerbated by claims such as, “Playdate?” and “Ready to score?” and scenes with the individuals engaging in sexually suggestive behaviors as described above.",
          ["WARNINGS AND PRECAUTIONS"], [APR_WP]),
        C("Bring your A-game to your sexual wellness.", "VO, opening scenes", ["RISK"], APR_R, APR_Q,
          ["WARNINGS AND PRECAUTIONS"], [APR_WP]),
        C("You bring your A-game to everything you do. Ask your doctor about APRETUDE.",
          "end of the TV ad, with couples walking together under a glowing “A”", ["RISK"], APR_R, APR_Q,
          ["WARNINGS AND PRECAUTIONS"], [APR_WP]),
        P("major statement", ["MS"],
          "Frequent scene changes and attention-grabbing visuals, including the sexually suggestive behavior, during the "
          "major statement interfere with comprehension of the major statement.",
          "Furthermore, the TV ad is misleading because the frequent scene changes and attention-grabbing visuals (e.g., the sexually suggestive behaviors described above) during the presentation of the major statement interfere with comprehension of the major statement."),
    ]))

# ---------------------------------------------------------------- ATTRUBY
ATT_CS = "s50"
ATT_LIFE = ("With images of an older man retiring and traveling with family to a national park, the claims suggest Attruby "
            "lets patients be carefree about ATTR-CM, live as before diagnosis and broadly improve their quality of life. "
            "FDA points to the PI's Clinical Studies, where 6MWD and KCCQ-OS kept worsening in both arms through month 30 "
            "with only a slower decline on Attruby; the “Individual results may vary” disclaimer does not cure this.")
ATT_Q = ("ATTR-CM is a chronic and progressively debilitating disease, and while treatment with Attruby may slow the progression "
         "of symptoms or functional decline, these data do not support suggestions that treatment with Attruby will relieve "
         "patients of concerns or burdens in their daily lives related to ATTR-CM, return them to a state prior to their "
         "diagnosis with ATTR-CM, or broadly improve their overall quality of life.")
ATT_Q2 = "The totality of these claims and presentations also misleadingly suggests that treatment with Attruby will broadly improve a patient's overall quality of life when this has not been demonstrated."
LETTERS.append(dict(
    letter_id="2025-09-09_ATTRUBY_188687", text_file="2025-09-09_ATTRUBY_188687.txt",
    brand="ATTRUBY", generic="acoramidis", label_key="ATTRUBY", material_type="TV ad",
    material_description="Direct-to-consumer broadcast advertisement (MAT-US-ACO-0617) (TV ad)",
    exhibit_urls=["https://www.fda.gov/media/188688/download"],
    scope_note=("TV ad storyboard with a text layer. FDA relies on the PI's Clinical Studies: PI Figures 1 and 2 (images in "
                "the SPL, checked by eye) show 6MWD and KCCQ-OS declining in both arms through month 30, less on Attruby; "
                "the PI text itself gives only the between-arm differences, so a text-only reader of the label sees less. "
                "The pinned label version was published one day before the letter. FDA stitches the first two VO quotes "
                "from lines spread over several storyboard frames and pages, so they are not contiguous on any one page "
                "(claim_in_exhibit false)."),
    records=[
        C("A diagnosis doesn't define you. Even ATTR-cardiac amyloidosis. You've come a long way. Your path was never set in stone. You charged ahead. So, why would life with ATTR-CM define you? You have the power of choice.",
          "Audio voiceover (VO), 00:00-00:20", ["EFF", "QOL"], ATT_LIFE, ATT_Q, ["CLINICAL STUDIES"], [ATT_CS]),
        C("People taking Attruby saw an impact on health-related quality of life…giving you more chances to do what you love with who you love.",
          "Audio voiceover (VO), 00:28-00:32; 00:36-00:40", ["EFF", "QOL"], ATT_LIFE, ATT_Q2, ["CLINICAL STUDIES"], [ATT_CS]),
        C("IMPACT ON HEALTH-RELATED QUALITY OF LIFE", "SUPER, 0:28", ["EFF", "QOL"], ATT_LIFE, ATT_Q2,
          ["CLINICAL STUDIES"], [ATT_CS]),
        C("It's time to get busy livin'", "VO, 00:58-01:00", ["EFF", "QOL"], ATT_LIFE, ATT_Q, ["CLINICAL STUDIES"], [ATT_CS]),
    ]))

# ---------------------------------------------------------------- AUSTEDO XR (two letters)
AUS_CS = "LINK_9d2466e5-9f82-4fde-8620-8e6c961a1be5"
AUS_R = ("Long post-treatment scenes show the protagonist doing daily tasks with no noticeable involuntary movements and "
         "carrying an orange travel mug perfectly steady, implying near-complete resolution of tardive dyskinesia. In the "
         "PI's Table 6 the AIMS improvement over placebo was only about 1.4 to 1.9 points from baselines of about 10, and the "
         "SUPERs (“Individual results may vary.” and the 33% vs 14% study result) do not cure the impression.")
AUS_Q = "These presentations misleadingly suggest that Austedo XR provides a greater magnitude of benefit in the treatment of TD than has been demonstrated."
LETTERS.append(dict(
    letter_id="2025-09-09_AUSTEDO-XR_188719", text_file="2025-09-09_AUSTEDO-XR_188719.txt",
    brand="AUSTEDO XR", generic="deutetrabenazine", label_key="AUSTEDO_XR", material_type="TV ads (2)",
    material_description="Two direct-to-consumer broadcast advertisements (TV ads) titled “Daughter Knows Best” (AUS-47657) and “Spouse Knows Best” (AUS-47658)",
    exhibit_urls=[],
    scope_note=("Two TV ads with no exhibit attached; the only finding is a visual portrayal of near-complete symptom "
                "resolution, recorded as a presentation. Out of scope. The pinned SPL covers AUSTEDO XR and AUSTEDO."),
    records=[P("post-treatment segments of both TV ads", ["EFF"], AUS_R, AUS_Q, ["CLINICAL STUDIES"], [AUS_CS])]))
LETTERS.append(dict(
    letter_id="2025-09-09_AUSTEDO-XR_188720", text_file="2025-09-09_AUSTEDO-XR_188720.txt",
    brand="AUSTEDO XR", generic="deutetrabenazine", label_key="AUSTEDO_XR", material_type="TV ad",
    material_description="Direct-to-consumer broadcast advertisement (TV ad) titled “As You Go Spot #2” (AUS-47112)",
    exhibit_urls=[],
    scope_note=("TV ad with no exhibit attached; the only finding is a visual portrayal of near-complete symptom "
                "resolution, recorded as a presentation. Out of scope. The pinned SPL covers AUSTEDO XR and AUSTEDO."),
    records=[P("post-treatment portion of the TV ad (Dan)", ["EFF"], AUS_R, AUS_Q, ["CLINICAL STUDIES"], [AUS_CS])]))

# ---------------------------------------------------------------- AUVELITY
AUV_R = ("Next to an image of a smiling, joyful woman, the claims suggest Auvelity specifically improves anhedonia so patients "
         "feel pleasure and joy again. The only support is a post hoc analysis of an unvalidated five-item subset of the "
         "MADRS from trials not designed to capture anhedonia, with no control of type 1 error, so the findings are "
         "exploratory; the “could have occurred at random” disclaimer does not cure this.")
AUV_Q = ("These claims and presentations, which appear next to an image of a woman smiling and appearing happy and joyous, "
         "create a misleading representation that treatment with Auvelity will provide a specific benefit of improving "
         "symptoms of anhedonia in patients with MDD, allowing patients to feel pleasure and joy, when this benefit has not been demonstrated.")
LETTERS.append(dict(
    letter_id="2025-09-09_AUVELITY_188689", text_file="2025-09-09_AUVELITY_188689.txt",
    brand="AUVELITY", generic="dextromethorphan hydrobromide and bupropion hydrochloride", label_key="AUVELITY",
    material_type="print ad",
    material_description="Direct-to-consumer print advertisement (PP-AUV-US-2400051) (print ad)",
    exhibit_urls=["https://www.fda.gov/media/188690/download"],
    scope_note=("Print ad (two pages, no text layer). Every claim rests on a post hoc anhedonia subscale analysis that is not "
                "in the PI, so FDA relies on study design facts outside the label; out of scope. The header “In a review of "
                "an AUVELITY study:” is kept in the location of the claim it introduces rather than as its own record. "
                "Reuses and re-verifies the two AUVELITY records from the earlier hand-checked sample."),
    records=[
        C("Do you ever feel a bit “meh”?", "print ad", ["EFF"], AUV_R, AUV_Q, checkable=False, other_ref=True),
        C("Not experiencing the same joy or pleasure in the things you used to could be a major symptom of depression, called anhedonia.",
          "print ad", ["EFF"], AUV_R, AUV_Q, checkable=False, other_ref=True),
        C("~75% of people with depression may experience lingering effects of anhedonia, even on treatment",
          "print ad, beside a pie chart graphic", ["EFF"], AUV_R, AUV_Q, checkable=False, other_ref=True),
        C("People taking Auvelity experienced a greater reduction in their anhedonia scores over 6 weeks vs placebo",
          "print ad, under “In a review of an AUVELITY study:”, beside a yellow down arrow", ["SEC", "EFF"], AUV_R,
          "Second, this analysis was conducted post hoc and there was no prespecified statistical procedure controlling for type 1 error, so it is not possible to ascertain whether the findings from the analysis were attributable to treatment with Auvelity or merely due to chance.",
          checkable=False, other_ref=True),
        C("More people taking AUVELITY achieved a 50% or greater improvement in their anhedonia scores over 6 weeks vs placebo",
          "print ad, beside a white up arrow", ["SEC", "EFF"], AUV_R,
          "Therefore, drawing conclusions or making representations that treatment with Auvelity improves anhedonia in patients with MDD based on this analysis of the five-item subset of the MADRS is misleading.",
          checkable=False, other_ref=True),
    ]))

# ---------------------------------------------------------------- BIMZELX (three letters)
BIM_SI = "S5.1"
BIM_PSA = "S14.2"
BIM_SI_CITE = "Warning and Precaution regarding suicidal ideation and behavior"
BIM_HS_R = ("With the patient moving from hiding her skin alone to an active social life, the claims suggest Bimzelx delivers "
            "transformative improvement in emotional and social functioning (health-related quality of life). The trials "
            "measured the DLQI, which lacks adequate content validity in moderate to severe HS, and FDA knows of no data "
            "supporting these claims, a concern heightened by the warning for suicidal ideation and behavior.")
BIM_HS_Q1 = "The totality of these claims and representations misleadingly suggests that Bimzelx has a positive impact on one's health-related quality of life (HRQoL)."
BIM_HS_Q2 = "Therefore, the TV ad is misleading because it suggests that Bimzelx has been shown to demonstrate “transformative” improvements in a patient's emotional and social functioning when this has not been demonstrated."
LETTERS.append(dict(
    letter_id="2025-09-09_BIMZELX_188691", text_file="2025-09-09_BIMZELX_188691.txt",
    brand="BIMZELX", generic="bimekizumab-bkzx", label_key="BIMZELX", material_type="TV ad",
    material_description="Direct-to-consumer broadcast advertisement “Chaquira” (US-BK-2400762) (TV ad), hidradenitis suppurativa",
    exhibit_urls=["https://www.fda.gov/media/188692/download"],
    scope_note=("TV ad storyboard with a text layer. The HRQoL objection rests on the DLQI's lack of content validity in HS "
                "and on FDA knowing of no supporting data, neither of which is in the PI, so no record is checkable from the "
                "label; out of scope. The PI is cited only for the suicidal ideation and behavior warning that makes the "
                "impression more concerning."),
    records=[
        C("Life with hidradenitis suppurativa. It's a lot about bandages. …But they can't hide everything.", "VO, frames 1-6",
          ["QOL", "EFF"], BIM_HS_R, BIM_HS_Q1, [BIM_SI_CITE], [BIM_SI], False, True),
        C("Then I started Bimzelx. I'm starting to feel like… I'm back.", "VO, frames 11-12",
          ["QOL", "EFF"], BIM_HS_R, BIM_HS_Q1, [BIM_SI_CITE], [BIM_SI], False, True),
        C("Bimzelx can deliver transformative relief of HS symptoms.", "VO, frame 15",
          ["QOL", "EFF"], BIM_HS_R, BIM_HS_Q2, [BIM_SI_CITE], [BIM_SI], False, True),
        C("Bimzelx (logo) CAN DELIVER TRANSFORMATIVE RELIEF OF HS SYMPTOMS", "on-screen text, frame 15",
          ["QOL", "EFF"], BIM_HS_R, BIM_HS_Q2, [BIM_SI_CITE], [BIM_SI], False, True),
        C("I'm back to making a difference.", "VO, frame 19",
          ["QOL", "EFF"], BIM_HS_R, BIM_HS_Q1, [BIM_SI_CITE], [BIM_SI], False, True),
        C("Give yourself a chance to say … I'm back.", "VO, frames 28-29",
          ["QOL", "EFF"], BIM_HS_R, BIM_HS_Q1, [BIM_SI_CITE], [BIM_SI], False, True),
        C("I'm Back", "on-screen text, frames 12, 19, and 29",
          ["QOL", "EFF"], BIM_HS_R, BIM_HS_Q1, [BIM_SI_CITE], [BIM_SI], False, True),
        P("major statement", ["MS"], MS_VISUALS + " Examples are the patient amid an industrious office scene and a busy restaurant, some with frequent scene changes.",
          "The TV ad is misleading because the attention-grabbing visuals (e.g., patient amidst an industrious office scene and a busy restaurant engagement), some with frequent scene changes, during the presentation of the major statement interfere with comprehension of the major statement."),
    ]))

BIM_PSO_R = ("With the patient going from alone and worried about his face to smiling and socializing, the claims suggest "
             "Bimzelx delivers transformative improvement in emotional and social functioning. The psoriasis trials measured "
             "symptoms (itching, pain, scaling) with a Patient Symptom Diary but did not evaluate HRQoL such as emotional or "
             "social functioning, and FDA knows of no supporting data, a concern heightened by the suicidal ideation and "
             "behavior warning.")
BIM_PSO_Q1 = "However, we are unaware of support for the effect of Bimzelx on HRQoL in adults with moderate to severe plaque psoriasis who are candidates for systemic therapy or phototherapy."
LETTERS.append(dict(
    letter_id="2025-09-09_BIMZELX_188693", text_file="2025-09-09_BIMZELX_188693.txt",
    brand="BIMZELX", generic="bimekizumab-bkzx", label_key="BIMZELX", material_type="TV ad",
    material_description="Direct-to-consumer broadcast advertisement “Fade Cut” (US-BK-2401669) (TV ad), plaque psoriasis",
    exhibit_urls=["https://www.fda.gov/media/188694/download"],
    scope_note=("TV ad storyboard with a text layer. The HRQoL objection rests on what the psoriasis trials measured and on "
                "FDA knowing of no supporting data, which the PI does not state, so no record is checkable from the label; "
                "out of scope. The PI is cited only for the suicidal ideation and behavior warning. The major statement "
                "quote is verified against data/cases/2025-09-09_BIMZELX_188693/letter_text.txt (letter PDF re-extracted "
                "with real line-break hyphens kept) because the shared txt prints “screen-inscreen”."),
    records=[
        C("I was known for showing up and showing out, … But psoriasis shut me down.", "VO, frames 1-2",
          ["QOL", "EFF"], BIM_PSO_R, BIM_PSO_Q1, [BIM_SI_CITE], [BIM_SI], False, True),
        C("With Bimzelx, I can't wait to say … I'm back.", "VO, frames 4-5",
          ["QOL", "EFF"], BIM_PSO_R, BIM_PSO_Q1, [BIM_SI_CITE], [BIM_SI], False, True),
        C("Bimzelx can deliver transformative relief.", "VO, frame 7",
          ["QOL", "EFF"], BIM_PSO_R, BIM_HS_Q2, [BIM_SI_CITE], [BIM_SI], False, True),
        C("Bimzelx (logo) CAN DELIVER TRANSFORMATIVE RELIEF", "on-screen text, frame 7",
          ["QOL", "EFF"], BIM_PSO_R, BIM_HS_Q2, [BIM_SI_CITE], [BIM_SI], False, True),
        C("I'm back to liking what I see looking back at me.", "VO, frame 10",
          ["QOL", "EFF"], BIM_PSO_R, BIM_PSO_Q1, [BIM_SI_CITE], [BIM_SI], False, True),
        C("Give yourself a chance to say … I'm back.", "VO, frames 14-15",
          ["QOL", "EFF"], BIM_PSO_R, BIM_PSO_Q1, [BIM_SI_CITE], [BIM_SI], False, True),
        C("I'm Back", "on-screen text, frames 5, 10, and 15",
          ["QOL", "EFF"], BIM_PSO_R, BIM_PSO_Q1, [BIM_SI_CITE], [BIM_SI], False, True),
        P("major statement", ["MS"], MS_VISUALS + " Examples are flashing store lights, friends jostling him and a screen-in-screen selfie, some with frequent scene changes.",
          "The TV ad is misleading because the attention-grabbing visuals (e.g., man walks in front of a store with flashing lights while checking his reflection in the glass; he is greeted by friends with light jostling and touching his head; and, takes a selfie with friends during a screen-in-screen view), some with frequent scene changes, during the presentation of the major statement interfere with comprehension of the major statement."),
    ]))

BIM_PSA_R = ("The before-and-after claims (body felt broken, mornings a nightmare, then back to reaching for new heights) imply "
             "a greater improvement than the trials showed: in the PI's Clinical Studies about 44% of Bimzelx patients reached "
             "ACR50 at week 16 versus 7% to 10% on placebo. They also suggest a transformative effect on emotional and social "
             "functioning that the HAQ-DI and FACIT-Fatigue data do not support, a concern heightened by the suicidal "
             "ideation and behavior warning.")
BIM_PSA_Q1 = "First, the magnitude of change suggested by these claims implies a greater improvement than was demonstrated in the clinical trials for Bimzelx."
BIM_PSA_Q2 = "Therefore, the TV ad is misleading because it suggests that Bimzelx has been shown to demonstrate “transformative” improvements in a patient's emotional and social functioning to a greater extent than has been demonstrated."
BIM_PSA_CITE = ["CLINICAL STUDIES", BIM_SI_CITE]
LETTERS.append(dict(
    letter_id="2025-09-09_BIMZELX_188695", text_file="2025-09-09_BIMZELX_188695.txt",
    brand="BIMZELX", generic="bimekizumab-bkzx", label_key="BIMZELX", material_type="TV ad",
    material_description="Direct-to-consumer broadcast advertisement “Can't Wait To Say ‘I'm Back’ 60” (US-BK-2400890) (TV ad), psoriatic arthritis",
    exhibit_urls=["https://www.fda.gov/media/188696/download"],
    scope_note=("TV ad storyboard (eight pages, no text layer). Page 2 of the letter PDF has no text layer and is missing from "
                "the shared txt; it was read with the Read tool and OCR'd into data/cases/2025-09-09_BIMZELX_188695/letter_text.txt, "
                "and quotes from it are verified against that file. A (b)(4) redaction on page 2 hides part of FDA's PRO "
                "reasoning. The magnitude objection rests on the PI's ACR50 results and the HRQoL objection on the PI's "
                "HAQ-DI and FACIT-Fatigue data. Several VO quotes join lines from different frames, pages or speakers and "
                "the on-screen quote carries FDA's “(logo)” note, so those claims stay below the OCR threshold although each "
                "part is visible on the storyboard."),
    records=[
        C("I've always known how to fix things. … But with psoriatic arthritis, … My body felt broken. … Mornings were a nightmare. … But it's not going to control me anymore.",
          "VO, frames 1-5", ["EFF", "QOL"], BIM_PSA_R, BIM_PSA_Q1, BIM_PSA_CITE, [BIM_PSA, BIM_SI]),
        C("With BIMZELX… I can't wait to say, … I'm Back.", "VO, frames 6-8",
          ["EFF", "QOL"], BIM_PSA_R, BIM_PSA_Q1, BIM_PSA_CITE, [BIM_PSA, BIM_SI]),
        C("BIMZELX can deliver transformative relief of joint pain, and stiffness.", "VO, frame 13",
          ["EFF", "QOL"], BIM_PSA_R, BIM_PSA_Q2, BIM_PSA_CITE, [BIM_PSA, BIM_SI]),
        C("Bimzelx (logo) CAN DELIVER TRANSFORMATIVE RELIEF", "on-screen text, frame 13",
          ["EFF", "QOL"], BIM_PSA_R, BIM_PSA_Q2, BIM_PSA_CITE, [BIM_PSA, BIM_SI]),
        C("I'm back to what moves me. … I'm back to reaching for new heights.", "VO, frames 15-16",
          ["EFF", "QOL"], BIM_PSA_R, BIM_PSA_Q1, BIM_PSA_CITE, [BIM_PSA, BIM_SI]),
        C("I'm back to what inspires me.", "VO, frame 20",
          ["EFF", "QOL"], BIM_PSA_R, BIM_PSA_Q2, BIM_PSA_CITE, [BIM_PSA, BIM_SI]),
        C("Give yourself a chance to say, 'I'm Back.'", "VO, frame 28",
          ["EFF", "QOL"], BIM_PSA_R, BIM_PSA_Q1, BIM_PSA_CITE, [BIM_PSA, BIM_SI]),
        C("I'm Back", "on-screen text, frames 8, 9, 11, and 28",
          ["EFF", "QOL"], BIM_PSA_R, BIM_PSA_Q1, BIM_PSA_CITE, [BIM_PSA, BIM_SI]),
    ]))

# ---------------------------------------------------------------- CALQUENCE
CAL_R = ("Shown with images of patients exploring a cliff top, splashing in a pool, sightseeing and playing with a dog, the "
         "claims suggest patients on Calquence can keep a normal, active lifestyle. FDA notes that adverse reactions are most "
         "likely when starting, stopping or changing the dose and that patients must be seen regularly to monitor efficacy "
         "and adverse effects, so the presentation downplays serious side effects and monitoring requirements.")
CAL_Q = "This presentation creates a misleading impression regarding the risk profile of Calquence."
LETTERS.append(dict(
    letter_id="2025-09-09_CALQUENCE_188697", text_file="2025-09-09_CALQUENCE_188697.txt",
    brand="CALQUENCE", generic="acalabrutinib", label_key="CALQUENCE", material_type="TV ad",
    material_description="DTC broadcast advertisement (TV ad) titled “2025 CALQUENCE DTC Commercial - Major Statement Update” (US-99628)",
    exhibit_urls=["https://www.fda.gov/media/188698/download"],
    scope_note=("TV ad storyboard (four pages, no text layer). FDA's risk objection rests on the lifestyle imagery and on "
                "clinical facts it does not tie to the PI (when adverse reactions are most likely, required regular visits), "
                "so no claim is checkable from the label; out of scope. One-word on-screen graphics that repeat the VO "
                "(exploring, splashing, sightseeing, playing) and the VO fragments “…the sightseeing…” and “…and the "
                "playing.” are kept in the location of the record they continue. The letter names CALQUENCE capsules but "
                "cites NDA 216387, the tablet NDA; the pinned SPL is the tablet label that carries NDA 216387."),
    records=[
        C("When you're ready to begin treatment… for chronic lymphocytic leukemia, CALQUENCE helps you do the fighting.",
          "Frames 1-2 VO", ["RISK"], CAL_R, CAL_Q, checkable=False, other_ref=True),
        C("And you can do the exploring.", "Frame 3 VO, with Frame 3 Graphic “exploring”", ["RISK"], CAL_R, CAL_Q,
          checkable=False, other_ref=True),
        C("You can do the splashing…",
          "Frames 5-7 VO (continues “…the sightseeing…” and “…and the playing.”), with Graphics “splashing”, “sightseeing” and “playing”",
          ["RISK"], CAL_R, CAL_Q, checkable=False, other_ref=True),
        P("major statement", ["MS"],
          "Distracting visuals (a man playing with a dog, a woman splashing in a pool, background scene changes while a "
          "couple goes sightseeing) during the major statement interfere with comprehension of the major statement.",
          "The TV ad is misleading because the distracting visuals such as a man playing with a dog, a woman splashing in the swimming pool, and multiple background scene changes while a couple goes sightseeing during the presentation of the major statement interfere with comprehension of the major statement."),
    ]))

# ---------------------------------------------------------------- CAMZYOS
CAM_CS = "ID_5003f458-f5b1-472a-9dda-132ae9eebeb3"
CAM_MOA = "ID_1c1fbc17-e5fa-43af-832c-5c68baf2cfdb"
CAM_EFT = "ID_86086999-559c-4e90-b5f6-3df2784c66ac"
CAM_MG = "ID_fd312b75-2fb4-40e7-810a-7b650c1ca7a8"
CAM_R = ("With scenes of the patient playing basketball, being lightly tackled and lifting his daughter overhead, the claims "
         "suggest all patients with obstructive HCM can expect this level of activity with little or no limitation. The PI's "
         "Clinical Studies show only 37% of Camzyos patients (vs 17% on placebo) met the EXPLORER-HCM primary endpoint at "
         "week 30, and the “Individual results may vary.” disclaimer does not cure the impression.")
CAM_Q1 = ("While treatment with Camzyos may help patients with HCM improve their functional capacity and symptoms, these data do "
          "not support implications that all patients can reasonably expect to perform the level of activity depicted in the TV "
          "ad or remain functional with little to no diminishment of or restrictions to daily activities while being on treatment with Camzyos.")
CAM_Q2 = "Therefore, claims and presentations implying that all patients can reasonably expect to perform this level of activity or functioning while being on treatment with Camzyos are misleading."
LETTERS.append(dict(
    letter_id="2025-09-09_CAMZYOS_188699", text_file="2025-09-09_CAMZYOS_188699.txt",
    brand="CAMZYOS", generic="mavacamten", label_key="CAMZYOS", material_type="TV ad",
    material_description="Direct-to-consumer television advertisement (TV ad) titled “TV 0:60 STORYBOARD: FEEL/SEE BASKETBALL” (3500-US-2500152)",
    exhibit_urls=["https://www.fda.gov/media/188700/download"],
    scope_note=("TV ad storyboard (five pages, no text layer). The continuation fragments “… and they can see.” and “And she "
                "can too.” are kept in the location of the claim they continue. The visuals quote spans a page break and is "
                "verified against data/cases/2025-09-09_CAMZYOS_188699/letter_text.txt (letter PDF text without page headers). "
                "The storyboard does ask viewers to tell their doctor about current or planned pregnancy; what it never says "
                "is that CAMZYOS may harm an unborn baby, which is the embryo-fetal toxicity content FDA finds missing. The "
                "VO “With CAMZYOS my symptoms have improved…” continues on the next storyboard page, so that claim is not "
                "contiguous on any one page."),
    records=[
        C("Back to the game I love.", "VO, Frame 1", ["EFF"], CAM_R, CAM_Q2, ["CLINICAL STUDIES, EXPLORER-HCM"], [CAM_CS]),
        C("It's great to be able to keep up with the guys again.", "VO, Frame 2", ["EFF"], CAM_R, CAM_Q1,
          ["CLINICAL STUDIES, EXPLORER-HCM"], [CAM_CS]),
        C("With CAMZYOS my symptoms have improved and I can be more active now.", "VO, Frame 5", ["EFF"], CAM_R, CAM_Q1,
          ["CLINICAL STUDIES, EXPLORER-HCM"], [CAM_CS]),
        C("It's a difference I can feel…", "VO, Frames 6-8 (continues “… and they can see.” and “And she can too.”)",
          ["EFF"], CAM_R, CAM_Q2, ["CLINICAL STUDIES, EXPLORER-HCM"], [CAM_CS]),
        C("It's great to be playing again.", "VO, Frame 19", ["EFF"], CAM_R, CAM_Q2,
          ["CLINICAL STUDIES, EXPLORER-HCM"], [CAM_CS]),
        C("CAMZYOS works by targeting what's causing oHCM", "VO, Frame 9", ["ADM"],
          "“Targeting what's causing” is vague and suggests Camzyos corrects the underlying genetic defects that cause HCM, "
          "while the PI's Clinical Pharmacology describes mavacamten as an allosteric and reversible inhibitor selective for "
          "cardiac myosin.",
          "The phrase, “targeting what's causing” is vague and misleadingly suggests that Camzyos works by correcting the underlying genetic defects that lead to HCM.",
          ["CLINICAL PHARMACOLOGY"], [CAM_MOA]),
        O("major statement", ["RISK"],
          "The TV ad presents uses and benefits, but its major statement omits the embryo-fetal toxicity warning that the "
          "Medication Guide conveys (“Are pregnant or plan to become pregnant. CAMZYOS may harm your unborn baby”), which "
          "minimizes the risk.",
          "By omitting this material risk information, the TV ad minimizes the warning and precaution for embryo-fetal toxicity and creates a misleading impression of the drug's safety.",
          omitted=["5.4 Embryo-Fetal Toxicity"],
          cited=["warning and precaution for embryo-fetal toxicity", "Medication Guide"], ids=[CAM_EFT, CAM_MG]),
        P("major statement (text portion)", ["MS"],
          "The font size and style, contrast with the background and placement on screen of the major statement text do not "
          "let it be read easily.",
          "In addition, the TV ad is misleading because the size and style of font, contrast with background, and placement on screen of the text portion of the major statement, do not allow the information to be read easily."),
        P("major statement", ["MS"],
          "Frequent scene changes and compelling visuals (friends stretching, greetings in the park, petting a dog, basketball "
          "with his daughter) during the major statement interfere with its comprehension.",
          "Furthermore, the TV ad is misleading because of the frequent scene changes and compelling, attention-grabbing visuals (e.g., the male hero's friends stretching and moving, the male hero greeting his friends in the park, the male hero's wife and daughter petting a dog, the male hero playing basketball with his daughter) during the presentation of the major statement, which interfere with the comprehension of the major statement."),
    ]))

# ---------------------------------------------------------------- CONTRAVE
CON_MOA = "S12.1"
CON_MG = "sec-114"
CON_R = ("The claims and on-screen text present Contrave's two-way action on hunger and cravings as a fully understood "
         "mechanism behind its weight loss. The PI's Mechanism of Action says nonclinical studies only suggest effects on two "
         "brain areas and that the exact neurochemical effects of Contrave leading to weight loss are not fully understood; "
         "the SUPER saying so lacks comparable emphasis.")
CON_Q1 = "These claims and presentations are misleading because they suggest that Contrave's mechanism of action in relation to its therapeutic effect is fully understood when this is not the case."
CON_CITE = ["CLINICAL PHARMACOLOGY, Mechanism of Action"]
LETTERS.append(dict(
    letter_id="2025-09-09_CONTRAVE_188701", text_file="2025-09-09_CONTRAVE_188701.txt",
    brand="CONTRAVE", generic="naltrexone hydrochloride and bupropion hydrochloride", label_key="CONTRAVE",
    material_type="TV ad",
    material_description="Direct-to-consumer television broadcast advertisement (TV ad) titled “CONTRAVE TV Spot 60 Sec_v2” (CON- 2306)",
    exhibit_urls=["https://www.fda.gov/media/188702/download"],
    scope_note=("TV ad storyboard with a text layer. The Medication Guide is one untitled SPL section (sec-114) in the pinned "
                "label, so Medication Guide citations resolve to it. The cravings question is split over frames 10 and 11 on "
                "two storyboard pages, so it is not contiguous on any one page (claim_in_exhibit false); the “2 ways” VO is "
                "split over frames 19 and 20 on one page and was confirmed by eye."),
    records=[
        C("CONTRAVE helps keep those cravings away.", "Audio Voice Over (AVO), song lyrics, Frame 5", ["ADM"], CON_R, CON_Q1,
          CON_CITE, [CON_MOA]),
        C("Is it hard to lose weight because it can be difficult to control cravings?", "AVO, Frames 10-11", ["ADM"], CON_R,
          "Additionally, these claims and presentations create a misleading impression about the physiology of weight loss, when the contribution of opioid antagonism and dopamine and norepinephrine neuronal reuptake inhibition to weight loss efficacy is not fully understood.",
          CON_CITE, [CON_MOA]),
        C("It is designed to work in 2 ways to help reduce hunger and control cravings.", "AVO", ["ADM"], CON_R,
          "Thus, the impression that Contrave's mechanism of action and neurochemical effects are fully understood is misleading.",
          CON_CITE, [CON_MOA]),
        C("2 Ways Reduce Hunger Control Cravings", "ON-SCREEN TEXT, Frames 19-20", ["ADM"], CON_R, CON_Q1,
          CON_CITE, [CON_MOA]),
        O("major statement", ["RISK"],
          "The TV ad presents uses and benefits, but its major statement leaves out the warning and precaution for activation "
          "of mania that the Medication Guide describes (bupropion can make people who were manic or depressed in the past "
          "manic or depressed again).",
          "The TV ad is also misleading because it includes claims and presentations about the uses and benefits of Contrave but fails to include the warning and precaution for activation of mania.",
          omitted=["5.8 Activation of Mania"],
          cited=["warning and precaution for activation of mania",
                 "“What are the possible side effects of CONTRAVE?” section of the Medication Guide (MG)"],
          ids=["S5.8", CON_MG]),
        O("major statement, Frame 22 (“Call a doctor right away if any unusual changes in mood, behaviors, thoughts, or feelings occur.”)",
          ["RISK"],
          "The major statement tells viewers to call a doctor about unusual changes in mood, behaviors, thoughts or feelings "
          "but leaves out the Medication Guide's directive to stop taking Contrave and call a healthcare provider right away.",
          "This claim includes the recommendation to call a healthcare provider, but fails to communicate the directive to stop taking Contrave.",
          omitted=["WARNING: SUICIDAL THOUGHTS AND BEHAVIORS", "5.1 Suicidal Behavior and Ideation"],
          cited=["“What is the most important information I should know about CONTRAVE?” section of the MG"], ids=[CON_MG]),
        O("major statement, frame 24 (“Do not take CONTRAVE if you have…history of seizures”)", ["RISK"],
          "The major statement mentions a history of seizures only as a contraindication and does not adequately convey that "
          "Contrave can cause seizures, as the Medication Guide's side effects section describes.",
          "By omitting these serious risks associated with Contrave and material information pertaining to the risks of Contrave, the TV ad creates a misleading impression of the drug's safety.",
          omitted=["5.3 Seizures"],
          cited=["“What are the possible side effects of CONTRAVE?” section of the MG"], ids=[CON_MG]),
    ]))

# ---------------------------------------------------------------- COTEMPLA XR-ODT (warning letter)
COT_BW = "LINK_7cd8862e-a9d2-4022-aea7-2f4c24f2e7c9"
COT_CI = "LINK_106b8aa9-0212-4f2b-8a47-bc010d09fa00"
COT_WP = "LINK_bead33ab-41a8-4120-a56d-0d82ebb15088"
COT_SUB_R = ("Calling Cotempla XR-ODT a Concerta “substitute” or “equivalent” suggests the two are therapeutically equivalent "
             "and interchangeable, which has not been shown. FDA compares the Cotempla XR-ODT PI with Concerta's PI: dosage "
             "form, strengths and maximum daily dose all differ, so the drugs are not substitutable.")
LETTERS.append(dict(
    letter_id="2025-09-09_COTEMPLA-XR-ODT_WL716604", text_file="WL_aytu-biopharma-716604-09092025.txt",
    brand="COTEMPLA XR-ODT", generic="methylphenidate", label_key="COTEMPLA_XR-ODT",
    material_type="sponsored links (search ads)",
    material_description="Aytu Biopharma's sponsored links (Google search ads) for COTEMPLA XR-ODT (methylphenidate extended-release orally disintegrating tablets), CII",
    exhibit_urls=["https://www.fda.gov/media/188771/download"],
    scope_note=("Warning letter about Google sponsored links. The exhibit is the Promotional Material PDF linked from the "
                "warning letter page (media 188771), which the curated row does not list. The Concerta substitution claims "
                "need Concerta's own PI, which is outside the pinned label. The missing established name is recorded as a "
                "presentation record; the Form FDA-2253 submission failure is procedural and not recorded."),
    records=[
        O("sponsored links in search results (for example “Cotempla XR-ODT for ADHD” and “Cotempla XR-ODT Works Fast - Once-Daily ADHD Medication”)",
          ["RISK"],
          "The sponsored links make efficacy representations, such as “Cotempla XR-ODT for ADHD” and “Works Fast - "
          "Once-Daily ADHD Medication”, but communicate no risk information for a Schedule II stimulant with a boxed "
          "warning for abuse, misuse and addiction. Link text such as “Medication Guide” or “Important Safety Info” does not "
          "cure the omission.",
          "The sponsored links are misleading because they include representations about the efficacy of Cotempla XR-ODT but fail to communicate any risk information.",
          omitted=["WARNING: ABUSE, MISUSE, AND ADDICTION", "4 CONTRAINDICATIONS", "5.1 Abuse, Misuse, and Addiction",
                   "5.2 Risks to Patients with Serious Cardiac Disease", "5.3 Increased Blood Pressure and Heart Rate",
                   "5.4 Psychiatric Adverse Reactions", "5.5 Priapism",
                   "5.6 Peripheral Vasculopathy, including Raynaud's Phenomenon",
                   "5.7 Long-Term Suppression of Growth in Pediatric Patients", "5.8 Acute Angle Closure Glaucoma",
                   "5.9 Increased Intraocular Pressure and Glaucoma",
                   "5.10 Motor and Verbal Tics, and Worsening of Tourette's Syndrome"],
          cited=["boxed warning", "contraindications", "warnings and precautions"], ids=[COT_BW, COT_CI, COT_WP]),
        C("Cotempla XR-ODT for ADHD – Concerta Substitute", "sponsored link headline", ["SUP", "EFF"], COT_SUB_R,
          "The representation that Cotempla XR-ODT is a “substitute” for or is “equivalent” to Concerta® is misleading because it suggests that Cotempla XR-ODT is therapeutically equivalent to, and therefore substitutable for, Concerta, when that has not been demonstrated.",
          checkable=False, other_ref=True),
        C("Equivalent option to Concerta is available.", "sponsored link text", ["SUP", "EFF"], COT_SUB_R,
          "Given Cotempla XR-ODT's differences from Concerta in dosage form, dosage strengths, and maximum daily dosage, the drugs are not substitutable and representations suggesting the drugs are “equivalent” are misleading.",
          checkable=False, other_ref=True),
        P("sponsored links", ["OTHER"],
          "The sponsored links do not present the established name (methylphenidate) prominently and in direct conjunction "
          "with the proprietary name, as required.",
          "The sponsored links fail to present the established name for Cotempla XR-ODT, thereby misbranding the product."),
    ]))

# ---------------------------------------------------------------- DANZITEN
LETTERS.append(dict(
    letter_id="2025-09-09_DANZITEN_188703", text_file="2025-09-09_DANZITEN_188703.txt",
    brand="DANZITEN", generic="nilotinib", label_key="DANZITEN", material_type="TV background + video",
    material_description="Professional and direct-to-consumer TV Skin/Background (PP-DAN-US-0177) and Video (PP-DAN-US-0172)",
    exhibit_urls=["https://www.fda.gov/media/188704/download"],
    scope_note=("The exhibit is the TV skin/background (PP-DAN-US-0177) only; the video (PP-DAN-US-0172) was not attached, so "
                "the video-only findings (low blood count severity, order of risk information) cannot be seen on the exhibit, "
                "although the background also omits myelosuppression entirely. The indication omission is recorded as an "
                "omission with category IND and no omitted_risks. The pinned label (v3, July 2025) also lists a newly "
                "diagnosed CML-CP indication (1.1); FDA quotes only the resistant or intolerant indication (1.2)."),
    records=[
        O("background and video", ["RISK"],
          "The background and video promote Danziten's use and benefits but completely omit the warnings and precautions for "
          "cardiac and arterial vascular occlusive events, tumor lysis syndrome, hemorrhage, fluid retention and "
          "embryo-fetal toxicity; the referral to the full Prescribing Information and Boxed Warning does not cure this.",
          "Specifically, the background and video completely omit information regarding the warnings and precautions for cardiac and arterial vascular occlusive events, tumor lysis syndrome, hemorrhage, fluid retention, and embryo-fetal toxicity.",
          omitted=["5.5 Cardiac and Arterial Vascular Occlusive Events", "5.9 Tumor Lysis Syndrome", "5.10 Hemorrhage",
                   "5.13 Fluid Retention", "5.15 Embryo-Fetal Toxicity"],
          cited=["warnings and precautions, cardiac and arterial vascular occlusive events",
                 "warnings and precautions, tumor lysis syndrome", "warnings and precautions, hemorrhage",
                 "warnings and precautions, fluid retention", "warnings and precautions, embryo-fetal toxicity"],
          ids=["Section_5.5", "Section_5.9", "Section_5.10", "Section_5.13", "Section_5.15"]),
        O("video", ["RISK"],
          "The video mentions low blood counts without conveying that they are common but also severe, which minimizes the "
          "myelosuppression risk.",
          "Additionally, the video fails to communicate that low blood cell counts are common but also severe.",
          omitted=["5.2 Myelosuppression"]),
        P("video, risk information sequence", ["RISK"],
          "The video presents an adverse reaction (high blood sugar) before warnings and precautions (elevated liver enzymes, "
          "low blood counts, pancreatitis), so the risks are not in order of severity and the later ones seem less serious.",
          "Furthermore, the presentation of risk information in the video does not appear in a sequence that discloses risk information in the order of severity, and thus misleadingly minimizes the risks associated with Danziten.",
          cited=["ADVERSE REACTIONS", "WARNINGS AND PRECAUTIONS"], ids=["Section_6", "Section_5"]),
        O("background and video", ["IND"],
          "The background suggests Danziten is for adults taking Tasigna and the video suggests it is for chronic or "
          "accelerated phase CML after resistance or intolerance to any prior therapy; neither says the indication is "
          "limited to patients resistant or intolerant to prior therapy that included imatinib.",
          "Both the background and video do not specify that Danziten is indicated for patients who are resistant or intolerant to prior therapy that included imatinib.",
          omitted=[], cited=["INDICATIONS AND USAGE"], ids=["Section_1.2"]),
    ]))

# ---------------------------------------------------------------- FASENRA (three letters)
FAS_CS = "ID_96fea628-a435-49b2-8dee-acfd071be3bc"
FAS_PPI = "ID_d2aaba75-0364-4796-a4d1-a715b63861fa"
FAS_QOL_R = ("The before-and-after story (bored or stuck at home, then active with friends and collecting likes on social "
             "media) implies Fasenra improves social and emotional functioning and gives more benefit than shown. Fasenra "
             "improved the total AQLQ(S)+12 responder rate, but the trials were not designed to measure individual items "
             "such as social and emotional functioning.")
FAS_Q_TOT = "The totality of these claims and presentations misleadingly suggests that Fasenra provides greater benefits to patients ages 6 years and older with severe asthma, and with an eosinophilic phenotype than has been demonstrated."
FAS_Q_AQLQ = "Therefore, an improvement in the total AQLQ(S)+12 score does not necessarily correlate with a positive effect on individual components of the score."
FAS_HYP = P("major statement (audio)", ["MS", "RISK"],
            "Hypersensitivity information appears only in the SUPERs; the audio does not tell patients to tell their "
            "healthcare provider or get emergency help right away for symptoms of an allergic reaction, as the Patient "
            "Package Insert does.",
            "The TV ad fails to communicate in the audio that patients should tell their healthcare provider or get emergency help right away if they have symptoms of an allergic reaction, as conveyed in the Patient Package Insert for Fasenra.",
            ["Patient Package Insert"], [FAS_PPI])
FAS_DUAL = P("major statement", ["MS"],
             "Parts of the major statement lack the verbatim transcript or key terms on screen, and some SUPER text does not "
             "come from the audio, so the major statement is not presented in both audio and text (dual modality).",
             "Therefore, the TV ad is misleading because it fails to present the major statement concurrently using both audio and text (dual modality).")
LETTERS.append(dict(
    letter_id="2025-09-09_FASENRA_188717", text_file="2025-09-09_FASENRA_188717.txt",
    brand="FASENRA", generic="benralizumab", label_key="FASENRA", material_type="TV ad",
    material_description="Direct-to-consumer television advertisement (TV ad) titled “FASENRA TV 30 SALSA” (US95912)",
    exhibit_urls=["https://www.fda.gov/media/188718/download"],
    scope_note=("TV ad storyboard with a text layer. The efficacy objection rests on the AQLQ(S)+12 study design, which is "
                "not in the PI, and the other findings concern the SUPER, the major statement's audio, dual modality and "
                "distracting visuals; no record is checkable from the label, so out of scope."),
    records=[
        C("LOSING MY GROOVE. THANKS, ASTHMA", "on-screen text, frames 1-2 (social media meme)", ["EFF", "QOL"], FAS_QOL_R,
          FAS_Q_TOT, checkable=False, other_ref=True),
        C("Asthma. Does it have you missing out on what you love, with who you love? Get back to better breathing with FASENRA. . .",
          "VO, frames 1-4", ["EFF", "QOL"], FAS_QOL_R,
          "Specifically, the compelling before-and-after presentations imply an improvement in social and emotional functioning.",
          checkable=False, other_ref=True),
        P("SUPER, frames 3-7 (indication and dosing information)", ["IND", "EFF"],
          "The SUPER with the indication and dosing regimen is undermined by competing fast-paced salsa dancing and music "
          "that distract from it, creating a misleading impression about efficacy.",
          "However, the presentation of this SUPER is undermined by multiple, competing presentational aspects (i.e., fast-paced salsa dancing and music) that distract the viewer from this information about Fasenra and therefore, create a misleading impression about the drug's efficacy."),
        FAS_HYP, FAS_DUAL,
        P("major statement", ["MS"], "Fast-paced salsa dancing and background music during the major statement interfere with its comprehension.",
          "Furthermore, the TV ad is misleading because the attention-grabbing visuals and background music (i.e., fast-paced salsa dancing and music) during the presentation of the major statement interfere with comprehension of the major statement."),
    ]))
LETTERS.append(dict(
    letter_id="2025-09-09_FASENRA_188732", text_file="2025-09-09_FASENRA_188732.txt",
    brand="FASENRA", generic="benralizumab", label_key="FASENRA", material_type="TV ad",
    material_description="Direct-to-consumer television advertisement (TV ad) titled “FASENRA TV 30 Frisbee” (US94786)",
    exhibit_urls=[],
    scope_note=("TV ad with no exhibit attached; out of scope. The efficacy objection rests on the AQLQ(S)+12 study design, "
                "which is not in the PI."),
    records=[
        C("STUCK AT HOME WITH ASTHMA. IT'S RUFF", "on-screen text, opening social media meme", ["EFF", "QOL"], FAS_QOL_R,
          FAS_Q_TOT, checkable=False, other_ref=True),
        C("Asthma. Does it have you missing out on what you love, with who you love? Get back to better breathing with FASENRA. . . .",
          "voice-over, opening scenes", ["EFF", "QOL"], FAS_QOL_R, FAS_Q_AQLQ, checkable=False, other_ref=True),
        FAS_HYP, FAS_DUAL,
    ]))
FAS_R_R = ("Rachel's before-and-after story implies a greater and longer-term improvement in asthma control than shown, plus "
           "better social and emotional functioning. The PI's Clinical Studies show SIROCCO and CALIMA patients did not "
           "achieve complete prevention of exacerbations and that the trials lasted 48 and 56 weeks, while the trials were "
           "not designed to measure the social or emotional items of the AQLQ(S)+12.")
LETTERS.append(dict(
    letter_id="2025-09-09_FASENRA_188733", text_file="2025-09-09_FASENRA_188733.txt",
    brand="FASENRA", generic="benralizumab", label_key="FASENRA", material_type="TV ad",
    material_description="Direct-to-consumer television advertisement (TV ad) titled “FASENRA Rachel's Story - End card update” (US-102362)",
    exhibit_urls=[],
    scope_note=("TV ad with no exhibit attached; out of scope. “[My doctor] ran some tests and recommended adding Fasenra.” "
                "is quoted only as narration and is not recorded. The asthma control claims are checkable against the PI's "
                "Clinical Studies; the social and emotional claims rest on the AQLQ(S)+12 design, which is not in the PI. "
                "The “before-and-after” quote is verified against data/cases/2025-09-09_FASENRA_188733/letter_text.txt "
                "(letter PDF re-extracted with real line-break hyphens kept) because the shared txt prints “before-andafter”."),
    records=[
        C("Asthma was making me miss out on things I love, like spending time with my kids. My treatment plan was not doing enough for me. I was concerned about future attacks. So, I asked my doctor if we could do more.",
          "Rachel, opening, to camera", ["EFF", "QOL"], FAS_R_R,
          "Specifically, the compelling before-and-after presentations imply a greater and longer-term improvement in asthma control than has been demonstrated in clinical studies, as well as an improvement in social and emotional functioning.",
          checkable=False, other_ref=True),
        C("Now I'm breathing better. I haven't had an asthma attack in a year and I'm back to the things I've missed.",
          "Rachel, at the outdoor celebration", ["EFF", "QOL"], FAS_R_R,
          "According to the CLINICAL STUDIES section of the Prescribing Information for Fasenra, patients who received Fasenra in the SIROCCO and CALIMA clinical trials did not achieve complete prevention of exacerbations.",
          ["CLINICAL STUDIES"], [FAS_CS]),
        C("Like cheering for my boys.", "Rachel, at a soccer game", ["QOL", "EFF"], FAS_R_R, FAS_Q_AQLQ,
          checkable=False, other_ref=True),
        C("Running my shop, and spending time with friends.", "Rachel, working in a store", ["QOL", "EFF"], FAS_R_R,
          FAS_Q_AQLQ, checkable=False, other_ref=True),
        C("Haven't you missed enough?", "Rachel, at the soccer game", ["QOL", "EFF"], FAS_R_R, FAS_Q_TOT,
          checkable=False, other_ref=True),
        C("In two studies, 65% and 60% did not have an asthma attack", "SUPER, concurrent with Rachel's claims",
          ["QNT", "EFF"],
          "Shown with “I haven't had an asthma attack in a year”, the SUPER adds to the impression of lasting, complete "
          "control by leaving out the study durations; the PI's Clinical Studies give SIROCCO and CALIMA as 48 and 56 week "
          "trials in which patients did not achieve complete prevention of exacerbations.",
          "In fact, the SUPER, “In two studies, 65% and 60% did not have an asthma attack,” that is presented concurrently with these claims, further contributes to the misleading impression by omitting the study durations.",
          ["CLINICAL STUDIES"], [FAS_CS]),
        FAS_HYP, FAS_DUAL,
    ]))

# ---------------------------------------------------------------- FRUZAQLA (two letters)
FRU_R = ("The webpage suggests Fruzaqla has shown a benefit on global quality of life. The FRESCO-2 PRO endpoints were "
         "secondary with no alpha allocation, lost patients to attrition (notably in the placebo arm), were assessed too "
         "rarely with a recall period that missed on-treatment days, could be confounded by unrelated life events, and used "
         "time-to-deterioration analyses that miss patients who stopped treatment, so the data are exploratory and support "
         "no comparison between arms.")
LETTERS.append(dict(
    letter_id="2025-09-09_FRUZAQLA_188744", text_file="2025-09-09_FRUZAQLA_188744.txt",
    brand="FRUZAQLA", generic="fruquintinib", label_key="FRUZAQLA", material_type="consumer webpage",
    material_description="“Quality of Life” webpage (US-FRZ-0459v2.0) on the FRUZAQLA Consumer Website",
    exhibit_urls=["https://www.fda.gov/media/188741/download"],
    scope_note=("Consumer webpage capture (one tall page, no text layer, OCR'd in strips with a layout-aware reading order). FDA relies on FRESCO-2 PRO design "
                "limitations that are not in the PI, so no record is checkable from the label; out of scope. Claims keep "
                "the letter's nested-bullet glyph 'o' as the letter text prints it."),
    records=[
        C("IN THE FRESCO-2 STUDY FRUZAQLA HELPED PRESERVE CERTAIN QUALITY OF LIFE MEASURES", "“Quality of Life” webpage",
          ["QOL", "SEC"], FRU_R,
          "The PRO data are, therefore, considered exploratory (i.e., hypothesis generating), and they do not demonstrate that “Fruzaqla helped preserve certain quality of life measures.”",
          checkable=False, other_ref=True),
        C("A quality of life survey taken as part of the study showed more than 70% of people living with metastatic colorectal cancer (mCRC) taking FRUZAQLA + BSC reported their symptoms staying the same or taking longer to get worse compared with people taking placebo + BSC.",
          "“Quality of Life” webpage", ["QOL", "SEC"], FRU_R,
          "Due to this attrition of patients over the course of the study, notably in the placebo arm, and the lack of multiplicity adjustments for any PRO endpoints, no comparisons between the treatment arm and the placebo arm, such as those in the webpage described above, can be made.",
          checkable=False, other_ref=True),
        C("People taking FRUZAQLA completed several questionnaires that used different scales to measure well-being. o These scales measure the time it takes for symptoms of cancer to get worse o The questions cover how well people lived their lives with the disease (in terms of physical, emotional, and social functioning) and how bad their symptoms were",
          "“Quality of Life” webpage", ["QOL", "SEC"], FRU_R,
          "First, while PROs for global QoL were included in the FRESCO-2 study as secondary endpoints, there was no alpha-allocation.",
          checkable=False, other_ref=True),
        C("Symptoms that took longer to get worse with FRUZAQLA + BSC vs placebo + BSC: o Emotional health o Social well-being o Tiredness (fatigue) o Nausea/vomiting o Trouble sleeping (insomnia)",
          "“Quality of Life” webpage", ["QOL", "SEC"], FRU_R,
          "Fourth, PRO outcome endpoints that use time to deterioration in the analysis (i.e., amount of time for symptoms of disease to get worse or stay the same) are difficult to interpret.",
          checkable=False, other_ref=True),
        C("Symptoms that stayed the same with FRUZAQLA + BSC vs placebo + BSC: o Physical health o Brain functions (like memory or attention) o Pain",
          "“Quality of Life” webpage", ["QOL", "SEC"], FRU_R,
          "Because the study was not designed to account for these potential confounding factors, the outcome may reflect elements of a patient's QoL that are not directly related to the condition or the treatment being studied.",
          checkable=False, other_ref=True),
    ]))
LETTERS.append(dict(
    letter_id="2025-09-09_FRUZAQLA_188752", text_file="2025-09-09_FRUZAQLA_188752.txt",
    brand="FRUZAQLA", generic="fruquintinib", label_key="FRUZAQLA", material_type="TV ad",
    material_description="Direct-to-consumer broadcast advertisement (US-FRZ-0501v1.0) (TV ad)",
    exhibit_urls=["https://www.fda.gov/media/188753/download"],
    scope_note="TV ad storyboard (four pages, essentially no text layer). FDA quotes no claims; the risk omission is the graded unit.",
    records=[
        O("TV ad (major statement)", ["RISK"],
          "The TV ad presents efficacy claims for Fruzaqla but does not communicate the warning and precaution for "
          "gastrointestinal perforation.",
          "The TV ad is misleading because it presents efficacy claims and representations for Fruzaqla but fails to communicate the warning and precaution of gastrointestinal perforation.",
          omitted=["5.4. Gastrointestinal Perforation"],
          cited=["warning and precaution of gastrointestinal perforation"], ids=["S5.4"]),
        P("major statement", ["MS"],
          "A zoom toward and through a vase of flowers that turns into a man playing fetch with a dog, during the major "
          "statement, interferes with its comprehension.",
          "The TV ad is misleading because the attention-grabbing visuals (e.g., a zooming effect toward and through a vase of flowers transitioning to a man playing fetch with a dog) during the presentation of the major statement interferes with comprehension of the major statement."),
    ]))

# ---------------------------------------------------------------- FYARRO
FYA_SD_R = ("Fyarro was approved on overall response rate and duration of response from AMPECT, a single-arm trial. Without "
            "a comparator, stable disease, alone or inside a disease control rate, cannot be attributed to the drug rather than "
            "the natural history of PEComa, so the DCR calculation is unsupported; the post hoc and natural course "
            "disclaimers do not cure this.")
FYA_TTE_R = ("The webpage presents Kaplan-Meier PFS and OS results from AMPECT with the claim that Fyarro goes the distance. "
             "Because AMPECT was a single-arm trial and PFS and OS are time-to-event endpoints, the results are "
             "uninterpretable and cannot establish a survival benefit; the single-arm footnote does not cure this.")
FYA_Q_TTE = ("However, because AMPECT was designed as a single-arm trial (i.e., with no comparator arm), and PFS and OS are "
             "time-to-event efficacy endpoints, the reported PFS and OS results are uninterpretable; absent an appropriate "
             "comparator, it is not possible to determine if the observed effect is attributable to Fyarro or to other "
             "factor(s), such as the natural history of the disease.")
LETTERS.append(dict(
    letter_id="2025-09-09_FYARRO_188963", text_file="2025-09-09_FYARRO_188963.txt",
    brand="FYARRO", generic="sirolimus protein-bound particles for injectable suspension (albumin-bound)", label_key="FYARRO",
    material_type="HCP webpage",
    material_description="“Efficacy Data” webpage on the FYARRO Branded Healthcare Provider Website (US-FYA-2300007)",
    exhibit_urls=["https://www.fda.gov/media/188964/download"],
    scope_note=("HCP webpage capture shrunk onto one letter-size page (no text layer, OCR'd in strips with a layout-aware reading order). The PI (14.1) "
                "describes AMPECT as a single-arm trial with overall response rate and duration of response endpoints, so "
                "the stable disease, DCR, PFS and OS problems are visible from the PI. The response bar graphic and the "
                "waterfall plot are recorded as presentations because FDA describes them rather than quoting claim text. "
                "The capture's fine print (the DCR definition and the PFS and OS medians with confidence intervals) is too "
                "small to read reliably, so those claims stay below the OCR threshold (claim_in_exhibit false)."),
    records=[
        P("“Efficacy Data” webpage, response bar (7% CR, 32% PR, 52% SD, 10% PD)", ["SEC", "QNT", "EFF"], FYA_SD_R,
          "An assessment of delay in time to disease progression in patients treated with Fyarro (i.e., an assessment of SD) would need to be based on the results of a randomized controlled trial."),
        C("DISEASE CONTROL RATE 71% of patients with a confirmed response or with SD of ≥12 weeks' duration (95% Cl: 52%, 85.8%)",
          "“Efficacy Data” webpage", ["SEC", "QNT", "EFF"], FYA_SD_R,
          "Consequently, the DCR calculations, which are based on a composite that includes SD data, are not supported by the data cited."),
        P("“Efficacy Data” webpage, waterfall plot titled “TARGET LESION CHANGES AT STUDY-END ANALYSIS (N=31)” with SD and PD in the “BEST OVERALL RESPONSE” legend",
          ["SEC", "QNT", "EFF"], FYA_SD_R,
          "Because AMPECT was designed as a single-arm trial, the study did not establish that the SD result, whether considered alone or as a component of DCR, was attributable to the effect of the drug; for example, the result may instead reflect the natural history of the disease."),
        C("FYARRO goes the distance for patients with PEComa", "“Efficacy Data” webpage, above the Kaplan-Meier graphs",
          ["SEC", "EFF"], FYA_TTE_R,
          "The claim that, “FYARRO goes the distance for patients with PEComa” presented in conjunction with these endpoints furthers the misleading suggestion that a survival benefit (i.e., improvement in PFS and OS) has been established with Fyarro treatment."),
        C("~1 YEAR (10.6 months; 95% CI: 5.5, 41.2 months)", "Kaplan-Meier graph titled “MEDIAN PFS”", ["SEC", "EFF"],
          FYA_TTE_R,
          "These parts of the webpage misbrand Fyarro by misleadingly suggesting that AMPECT provided interpretable results regarding the effects of Fyarro on PFS and OS endpoints, even though the design of the AMPECT study was not capable of establishing improvement on time-to-event efficacy endpoints such as PFS or OS."),
        C(">4 YEARS (53.1 months; 95% CI: 22.2 months to not reached)", "Kaplan-Meier graph titled “MEDIAN OS”",
          ["SEC", "EFF"], FYA_TTE_R, FYA_Q_TTE),
    ]))

# ---------------------------------------------------------------- ICLUSIG
ICL_R = ("The webpages present 5-year PFS and OS estimates from PACE and OPTIC. Neither trial had a comparator arm, and PFS "
         "and OS are time-to-event endpoints, so the results are uninterpretable and cannot be attributed to Iclusig rather "
         "than the natural history of the disease.")
ICL_Q = ("Specifically, because PACE and OPTIC were designed as single-arm trials (i.e., with no comparator arm), and PFS and "
         "OS are time-to-event efficacy endpoints, the reported PFS and OS results are uninterpretable; absent of an "
         "appropriate comparator, it is not possible to determine if the observed effect is attributable to Iclusig or to "
         "other factors, such as the natural history of the disease.")
ICL_NCCN_R = ("Citing NCCN Guidelines V.2.2024, the claims say ponatinib is the preferred option for patients with a T315I "
              "mutation in any phase, but the current version (V.3.2025) calls it a treatment option, preferred only for "
              "AP-CML or BP-CML, so the claims misrepresent current guidelines.")
ICL_NCCN_Q = "These claims misleadingly represent that the current NCCN Guidelines® state that Iclusig is the preferred treatment option for the treatment of CML in patients with a T315I mutation in any phase when this is not the case."
PACE_OS = "“CML PACE Trial Efficacy” webpage, “Estimated OS at 5 years”"
PACE_PFS = "“CML PACE Trial Efficacy” webpage, “Estimated PFS at 5 years”"
LETTERS.append(dict(
    letter_id="2025-09-09_ICLUSIG_188900", text_file="2025-09-09_ICLUSIG_188900.txt",
    brand="ICLUSIG", generic="ponatinib", label_key="ICLUSIG", material_type="HCP webpages",
    material_description="“T315I Mutation”, “CML OPTIC Trial Efficacy” and “CML PACE Trial Efficacy” webpages on the ICLUSIG Healthcare Provider Branded Website (USO-ICL-0558v4.0)",
    exhibit_urls=["https://www.fda.gov/media/188909/download"],
    scope_note=("Three HCP webpage captures (tall pages, no text layer, OCR'd in strips with a layout-aware reading order). The PI (14) describes PACE as "
                "single-arm and OPTIC as a dose-optimization trial, neither with a comparator arm, so the PFS and OS problems "
                "are visible from the PI. The NCCN claims rest on the current guideline version, which is outside the PI. "
                "Kaplan-Meier graphs and the sub-headings “Estimated OS at 5 years” and “Estimated PFS at 5 years” are kept "
                "in the location of the claims they frame."),
    records=[
        C("OS 66% estimated at 5 years (95% CI: 51%, 78%)", "“T315I Mutation” webpage, inside a pie chart", ["SEC", "EFF"], ICL_R, ICL_Q),
        C("PFS 50% estimated at 5 years (95% CI: 32%, 65%)", "“T315I Mutation” webpage, inside a pie chart", ["SEC", "EFF"], ICL_R, ICL_Q),
        C("ESTIMATED OS AND PFS DATA FOR OPTIC WITH A RESPONSE-BASED DOSING STRATEGY",
          "“CML OPTIC Trial Efficacy” webpage, “Estimated OS/PFS” tab, above Kaplan-Meier graphs of OS and PFS",
          ["SEC", "EFF"], ICL_R, ICL_Q),
        C("CONSISTENT ESTIMATED OS/PFS THROUGH YEAR 5, EVEN IN PATIENTS WITH A T315I MUTATION",
          "“CML PACE Trial Efficacy” webpage, “Estimated OS/PFS” tab, above Kaplan-Meier graphs of OS and PFS",
          ["SEC", "EFF"], ICL_R, ICL_Q),
        C("Total CP-CML patient population: 73% (95% CI: 66, 79)", PACE_OS + ", next to a pie chart", ["SEC", "EFF"], ICL_R, ICL_Q),
        C("Resistant/intolerant: 76% (95% CI: 68, 82)", PACE_OS, ["SEC", "EFF"], ICL_R, ICL_Q),
        C("T315I: 66% (95% CI: 51, 78)", PACE_OS, ["SEC", "EFF"], ICL_R, ICL_Q),
        C("Total CP-CML patient population: 53% (95% CI: 45, 60)", PACE_PFS + ", next to a pie chart", ["SEC", "EFF"], ICL_R, ICL_Q),
        C("Resistant/intolerant: 52% (95% CI: 46, 62)", PACE_PFS, ["SEC", "EFF"], ICL_R, ICL_Q),
        C("T315I: 50% (95% CI: 32, 65)", PACE_PFS, ["SEC", "EFF"], ICL_R, ICL_Q),
        C("Median OS and PFS were not reached", "“CML PACE Trial Efficacy” webpage, “Estimated OS/PFS” tab", ["SEC", "EFF"], ICL_R, ICL_Q),
        C("NCCN CATEGORY 2A PREFERRED RECOMMENDATION", "“T315I Mutation” webpage", ["SUP"], ICL_NCCN_R, ICL_NCCN_Q,
          checkable=False, other_ref=True),
        C("Ponatinib is the preferred treatment option for patients with a T315I mutation in any phase.",
          "“T315I Mutation” webpage", ["SUP"], ICL_NCCN_R, ICL_NCCN_Q, checkable=False, other_ref=True),
    ]))

# ---------------------------------------------------------------- IMDELLTRA
LETTERS.append(dict(
    letter_id="2025-09-09_IMDELLTRA_188901", text_file="2025-09-09_IMDELLTRA_188901.txt",
    brand="IMDELLTRA", generic="tarlatamab-dlle", label_key="IMDELLTRA", material_type="HCP webpage",
    material_description="“ORR” webpage on the IMDELLTRA Healthcare Provider Branded Website (USA-757-80287)",
    exhibit_urls=[],
    scope_note=("HCP webpage with no exhibit attached; FDA describes a waterfall plot rather than quoting claim text, so the "
                "finding is recorded as a presentation. Out of scope."),
    records=[
        P("“ORR” webpage, “Efficacy, Depth of response” section, waterfall plot titled “Tumor change from baseline with IMDELLTRA®”",
          ["SEC", "QNT", "EFF"],
          "The waterfall plot presents stable disease as part of the depth of response. DeLLphi-301 was a single-arm trial, "
          "so stable disease cannot be attributed to Imdelltra rather than the natural history of the disease, and the "
          "disclaimer below the plot does not cure this.",
          "Consequently, the presentation of the “depth of response” achieved by patients treated with Imdelltra, which includes SD data, is not supported by the data cited."),
    ]))

# ---------------------------------------------------------------- INGREZZA
ING_CS = "_14_1_Tardive_Dyskinesia"
ING_WK2_R = ("The claims suggest patients will improve earlier than shown. The primary endpoint was at week 6; the week 2 "
             "change was an exploratory endpoint, so it may be a chance finding and cannot support conclusions.")
ING_SAT_R = ("The claims suggest almost all patients are satisfied with Ingrezza, but the satisfaction data come from a "
             "rollover study of patients who completed the long-term KINECT 3 and 4 studies, an enriched population that "
             "leaves out patients who did not enroll or who stopped because of an unfavorable response.")
LETTERS.append(dict(
    letter_id="2025-09-09_INGREZZA_188721", text_file="2025-09-09_INGREZZA_188721.txt",
    brand="INGREZZA", generic="valbenazine", label_key="INGREZZA", material_type="TV ad",
    material_description="Direct-to-consumer broadcast advertisement (TV ad) titled “TakING on TD Pool Out 1” (CP-VBZ-US-3838)",
    exhibit_urls=["https://www.fda.gov/media/188722/download"],
    scope_note=("TV ad storyboard (13 pages, no text layer). The early-onset claims rest on the week 2 analysis being "
                "exploratory and the satisfaction claims on the rollover study's enrichment, neither of which the PI states "
                "(the PI shows AIMS change by visit in a figure without flagging week 2), so no claim is checkable from the "
                "label; the visual overstatement is a presentation. Out of scope."),
    records=[
        P("post-treatment segment", ["EFF"],
          "A long post-treatment segment shows the protagonists working with no noticeable involuntary movements, implying "
          "near-complete resolution of tardive dyskinesia. In the PI's Table 4 the AIMS change at week 6 was -1.8 (40 mg) and "
          "-3.1 (80 mg) relative to placebo from baselines near 10, and 40 mg was not significant after multiplicity adjustment.",
          "These presentations misleadingly suggest that Ingrezza provides a greater magnitude of benefit in the treatment of TD than has been demonstrated.",
          ["CLINICAL STUDIES"], [ING_CS]),
        C("…quickly reducing TD movements by greater than 5 times at 2 weeks.", "Narrator", ["EFF", "SEC"], ING_WK2_R,
          "These claims misleadingly suggest that patients will experience improvement in TD symptoms earlier than was demonstrated in the clinical trial.",
          ["CLINICAL STUDIES"], [ING_CS], False, True),
        C("ReducING TD Movements >5X at 2 WEEKS vs placebo.", "Text-graphic", ["EFF", "SEC"], ING_WK2_R,
          "Claims that draw conclusions from exploratory endpoints are misleading.",
          ["CLINICAL STUDIES"], [ING_CS], False, True),
        C("In a 6-week clinical trial, reductions based on average change from baseline to Week 2 on an uncontrollable movement severity scale for INGREZZA (40 mg and 80 mg combined) -1.7 vs placebo -0.3.",
          "SUPER", ["EFF", "SEC"], ING_WK2_R,
          "The change from baseline to week 2 was included in the trial as an exploratory endpoint (i.e., hypothesis-generating), therefore, it is not known whether this result represents a false positive finding that occurred by chance alone.",
          ["CLINICAL STUDIES"], [ING_CS], False, True),
        C("98% of people were still satisfied with INGREZZA after 2 years.", "Narrator", ["SEC", "QOL"], ING_SAT_R,
          "Therefore, it is misleading to suggest that the PSQ results from this enriched patient population represent the general experience expected in patients who take Ingrezza.",
          checkable=False, other_ref=True),
        C("Long-LastING Satisfaction >98% still satisfied after 2 YEARS.", "Text-graphic", ["SEC", "QOL"], ING_SAT_R,
          "This claims misleadingly suggest that almost all patients who take Ingrezza are satisfied with their treatment.",
          checkable=False, other_ref=True),
        C("55 of 56 patients in a rollover study of patients taking INGREZZA for 48 weeks after completing long-term KINECT 3 & KINECT 4 studies. Based on Patient Satisfaction Questionnaire [(PSQ)] given to patients at beginning and end of treatment.",
          "SUPER", ["SEC", "QOL"], ING_SAT_R,
          "Also, patients who are not satisfied with their treatment during the rollover study may stop taking the drug before the end of the study.",
          checkable=False, other_ref=True),
    ]))

# ---------------------------------------------------------------- JARDIANCE (three letters)
JAR_IND_Q = ("As a result, the presentation of the indications and limitations of use is undermined by multiple, competing "
             "presentational aspects that distract the viewer from important information about the benefits of Jardiance "
             "and, therefore, creates a misleading impression about the drug's efficacy.")
JAR_FONT_Q = ("In addition, the TV ad is misleading because the size and style of font, contrast with background, and "
              "placement on screen of the text portion of the major statement, do not allow the information to be read easily.")
JAR_ADS = [
    ("2025-09-09_JARDIANCE_188746", "“jardiancetdtvspot6movienight-cm” (PC-US-137344)", "movie night",
     "Furthermore, the TV ad is misleading because of the frequent scene changes and compelling, attention-grabbing visuals (e.g., a photo stand-in with face holes, a movie screen, a man throwing up popcorn and catching in mouth, enlarged popcorn bucket props, a man operating a film projector with flashing lights, a dog wearing 3D glasses) during the presentation of the major statement, which interfere with the comprehension of the major statement."),
    ("2025-09-09_JARDIANCE_188747", "“jardiancet2dbigstorysoftball75syoutubeolv-cm” (PC-US-142523)", "softball game",
     "Furthermore, the TV ad is misleading because of the frequent scene changes and compelling, attention-grabbing visuals (e.g., a woman filling an oversized cup with water, choreographed dancing of players in the dugout, a dog carrying a baseball bat in mouth, a man stretching his arms while being mimicked by individuals in the bleachers, enlarged peanut bucket props, an umpire energetically turning and walking away after cleaning home plate) during the presentation of the major statement, which interfere with the comprehension of the major statement."),
    ("2025-09-09_JARDIANCE_188748", "“jardiancet2dbigstorysupermarket75syoutubeolv-cm” (PC-US-141206)", "supermarket",
     "Furthermore, the TV ad is misleading because of the frequent scene changes and compelling, attention-grabbing visuals (e.g., hands reaching through a refrigerator display to hand milk cartons to individuals, a man stacking cans on an elaborate, multicolor patterned can display, a man dancing and swaying while cleaning a wet floor, an “employee of the month” replicating a self-portrait on the wall) during the presentation of the major statement, which interfere with the comprehension of the major statement."),
]
for lid, title, setting, vis_q in JAR_ADS:
    LETTERS.append(dict(
        letter_id=lid, text_file=f"{lid}.txt", brand="JARDIANCE", generic="empagliflozin", label_key="JARDIANCE",
        material_type="TV ad",
        material_description=f"Direct-to-consumer broadcast advertisement (TV ad) entitled {title}",
        exhibit_urls=[],
        scope_note=("TV ad with no exhibit attached and only presentation findings; out of scope. The visuals quote spans a "
                    f"page break and is verified against data/cases/{lid}/letter_text.txt (letter PDF text without page headers)."),
        records=[
            P("throughout the TV ad (audio, SUPERs and visuals presenting the indications and limitations of use)", ["IND", "EFF"],
              f"Choreographed dancing at a {setting} setting, frequent scene changes and background music compete with the "
              "indications and limitations of use, undermining them and creating a misleading impression about efficacy.",
              JAR_IND_Q),
            P("major statement (text portion)", ["MS"],
              "The font size and style, contrast with the background and placement on screen of the major statement text do "
              "not let it be read easily.", JAR_FONT_Q),
            P("major statement", ["MS"],
              "Frequent scene changes and compelling, attention-grabbing visuals during the major statement interfere with its comprehension.",
              vis_q),
        ]))

# ---------------------------------------------------------------- JEUVEAU
JEU_BW = "ID_a65252ec-c044-4b52-9780-c005fcb503d9"
JEU_IMM = "ID_496ceb97-3ee3-4880-a94d-5e782b1191b4"
JEU_SUP_R = ("The claims suggest that Jeuveau's manufacturing process and formulation (vacuum-dried, 900 kDa complex with "
             "accessory proteins) give it benefits over other botulinum toxin products. FDA knows of no head-to-head studies "
             "against other botulinum toxins for glabellar lines that could support “full efficacy” or “full benefit” claims.")
JEU_NAP_R = ("In this promotional context, the claims about nontoxin accessory proteins and the 900 kDa molecule imply that "
             "Jeuveau's formulation offers added benefits over other botulinum products, but the cited review article only "
             "theorizes about BoNT/A products in general and gives no comparative evidence.")
JEU_AB_R = ("The claims suggest Jeuveau's manufacturing process reduces or eliminates antibody formation and so the risk of "
            "immunogenicity. The cited studies do not show this, and the PI's Immunogenicity section says there is a "
            "potential for immunogenicity and that comparing antibody incidence across studies or products may be misleading.")
LETTERS.append(dict(
    letter_id="2025-09-09_JEUVEAU_188902", text_file="2025-09-09_JEUVEAU_188902.txt",
    brand="JEUVEAU", generic="prabotulinumtoxinA-xvfs", label_key="JEUVEAU", material_type="professional newsletter",
    material_description="Professional newsletter “Science Behind Jeuveau” (US-JUV-2500066)",
    exhibit_urls=["https://www.fda.gov/media/188910/download"],
    scope_note=("Professional newsletter (one tall page, no text layer, OCR'd in strips with a layout-aware reading order). "
                "The superiority claims rest on FDA knowing of no head-to-head studies and on the cited review article, which "
                "are outside the PI; the immunogenicity claims are checkable against the PI's Immunogenicity section and the "
                "“may diffuse less” claim against the Boxed Warning on distant spread of toxin effect. The capture clips the "
                "left edge of the NAP claims and FDA's quote of the first one inserts “[botulinum neurotoxin type A]”, so that "
                "claim stays below the OCR threshold although it is visible on the page."),
    records=[
        C("MANUFACTURING MATTERS-NOT ALL TOXINS ARE CREATED EQUAL", "newsletter", ["SUP"], JEU_SUP_R,
          "The newsletter is misleading because it includes claims and representations that suggest that because of its manufacturing process and formulation, Jeuveau offers benefits over other botulinum toxin products, when this has not been demonstrated.",
          checkable=False, other_ref=True),
        C("ENSURE PATIENTS GET THE FULL BENEFITS OF TREATMENT", "newsletter", ["SUP"], JEU_SUP_R,
          "The newsletter is misleading because it includes claims and representations that suggest that because of its manufacturing process and formulation, Jeuveau offers benefits over other botulinum toxin products, when this has not been demonstrated.",
          checkable=False, other_ref=True),
        C("Consistency and efficacy starts with manufacturing. Trust vacuum-dried Jeuveau®, a 900 kDa BoNT/A that utilizes the full complex with active accessory protein for full efficacy.",
          "newsletter", ["SUP"], JEU_SUP_R,
          "We are not aware of any head-to-head studies comparing Jeuveau to other botulinum toxin products for this use that could be used to support claims that Jeuveau has any unique or added benefits contributing to “full efficacy” or “full benefit” of treatment.",
          checkable=False, other_ref=True),
        C("NAPs play an active role in BoNT/A [botulinum neurotoxin type A] activity…", "newsletter, nontoxin accessory proteins section",
          ["SUP"], JEU_NAP_R,
          "In the context of this promotional newsletter for Jeuveau, these claims create a misleading impression that Jeuveau's formulation, which contains NAPs and has a 900 kDa molecular weight, offers additional benefits compared to other botulinum products with differing characteristics, when this has not been demonstrated.",
          checkable=False, other_ref=True),
        C("BoNT/A with NAPs effectively reduce glabellar strain vs non-complexed formulation",
          "newsletter, nontoxin accessory proteins section", ["SUP"], JEU_NAP_R,
          "The article only theorizes about the generalized impacts to BoNT/A products and does not evaluate or provide evidence to support the comparative advantage claims above.",
          checkable=False, other_ref=True),
        C("The field effect of the 900 kDa molecule may contribute to the precision profile, supporting the theory larger structures may diffuse less",
          "newsletter, nontoxin accessory proteins section", ["SUP", "RISK"],
          JEU_NAP_R + " The “may diffuse less” claim also minimizes the serious risk of distant spread of toxin effect in the Boxed Warning.",
          "This is especially concerning considering the claim, “900 kDa molecule[s]…may diffuse less” which also minimizes the serious risk of distant spreading of toxin effects detailed in the BOXED WARNING associated with Jeuveau.",
          ["BOXED WARNING"], [JEU_BW]),
        C("Avoids crystal formation, helping maintain integrity of the toxin, including accessory proteins, for efficacy with less risk of antibody formation.",
          "newsletter, manufacturing process section", ["RISK", "SUP"], JEU_AB_R,
          "These claims suggest that Jeuveau's manufacturing process reduces or eliminates the formation of antibodies and thus, reduces the risk of immunogenicity, when this has not been demonstrated.",
          ["ADVERSE REACTIONS, Immunogenicity"], [JEU_IMM]),
        C("In clinical studies, vacuum-dried toxin formulations produced no antibodies after exposure.",
          "newsletter, manufacturing process section", ["RISK", "SUP"], JEU_AB_R,
          "Thus, the newsletter minimizes the risk of immunogenicity with Jeuveau treatment and misleadingly suggests Jeuveau offers additional benefits compared to other botulinum products due to manufacturing processes.",
          ["ADVERSE REACTIONS, Immunogenicity"], [JEU_IMM]),
    ]))

# ---------------------------------------------------------------- JUBLIA
JUB_CS = "s14"
LETTERS.append(dict(
    letter_id="2025-09-09_JUBLIA_188749", text_file="2025-09-09_JUBLIA_188749.txt",
    brand="JUBLIA", generic="efinaconazole", label_key="JUBLIA", material_type="TV ad",
    material_description="Direct-to-consumer broadcast advertisement (JUB.0058.USA.24) (TV ad)",
    exhibit_urls=["https://www.fda.gov/media/188742/download"],
    scope_note=("TV ad storyboard with a text layer. The complete cure and immediate results impressions come mostly from "
                "the visuals and are recorded as presentations; the repeated claim “don't fear the fungus” is the checkable claim."),
    records=[
        C("don't fear the fungus", "repeated in the voiceover, on-screen supers and branded side panels", ["EFF"],
          "With the Bigfoot foot gone after treatment, the claim minimizes onychomycosis and implies it is easily treated and "
          "cured with Jublia. The PI's Clinical Studies show complete cure in only 17.8% and 15.2% of Jublia patients versus "
          "3.3% and 5.5% on vehicle, so treatment does not guarantee a complete cure.",
          "However, per the results stated above, treatment with Jublia does not guarantee a complete cure for onychomycosis in all patients, and claims and representations that suggest such, are unsupported and misleading.",
          ["CLINICAL STUDIES"], [JUB_CS]),
        P("post-treatment yoga class scenes", ["EFF"],
          "The man returns to yoga class with no sign of the Bigfoot foot, touching his bare feet among classmates who no "
          "longer move away, implying all treated patients can expect a complete cure; the PI's complete cure rates were "
          "17.8% and 15.2%.",
          "The TV ad is misleading because it creates a misleading impression that all patients, once treated with Jublia, can expect a complete cure, when this has not been demonstrated.",
          ["CLINICAL STUDIES"], [JUB_CS]),
        P("scenes after a single application", ["EFF"],
          "The ad shows the infection resolved shortly after one application, implying immediate results, while the PI "
          "assesses efficacy at week 52 after 48 weeks of once-daily treatment; the early “Apply to affected toenails for 48 "
          "weeks” super does not cure this.",
          "Additionally, the TV ad is misleading because it creates the impression that Jublia can offer immediate results treating onychomycosis, when this has not been demonstrated.",
          ["CLINICAL STUDIES", "DOSAGE AND ADMINISTRATION"], [JUB_CS, "s2"]),
    ]))

# ---------------------------------------------------------------- KESIMPTA
KES_R = ("The claims suggest the whole Kesimpta administration process takes one minute, oversimplifying the steps. The "
         "Instructions for Use require several detailed steps that take longer, the PI's Dosage and Administration says the "
         "first injection should be performed under the guidance of a healthcare professional, and the small SUPER on typical "
         "administration time does not cure this.")
KES_CITE = ["Instructions for Use", "DOSAGE AND ADMINISTRATION"]
KES_IDS = ["sec-42", "sec-43", "s2p3"]
LETTERS.append(dict(
    letter_id="2025-09-09_KESIMPTA_188723", text_file="2025-09-09_KESIMPTA_188723.txt",
    brand="KESIMPTA", generic="ofatumumab", label_key="KESIMPTA", material_type="TV ad",
    material_description="Direct-to-consumer television advertisement (TV ad) titled “KSM DTC My Time My Way :60 TVC Campaign Expansion 11-24” (FA-11225957)",
    exhibit_urls=["https://www.fda.gov/media/188724/download"],
    scope_note=("TV ad storyboard (three pages, no text layer). Reuses and re-verifies the KESIMPTA records from the earlier "
                "hand-checked sample. The pinned SPL has two Instructions for Use sections (pen and syringe); both are listed."),
    records=[
        C("When ready, I take it at home in one minute a month.", "Frame seven, voiceover", ["ADM"], KES_R,
          "This claim and presentation are misleading because they suggest that the overall administration process of Kesimpta can be completed in “1 minute,” thereby oversimplifying the steps involved.",
          KES_CITE, KES_IDS),
        C("Treatment TIME Take it at home 1 MINUTE A MONTH.", "Frame seven, SUPER", ["ADM"], KES_R,
          "The FDA-approved Instructions for Use for Kesimpta include a number of detailed steps required for proper administration of the product which take longer than “1 minute” to complete.",
          KES_CITE, KES_IDS),
        P("major statement", ["MS"],
          "Zooming effects (yoga class, train tunnel, microphone) and the celebrity scoring at air hockey during the major "
          "statement interfere with its comprehension.",
          "The TV ad is misleading because the attention-grabbing visuals (e.g., the zooming effect under the woman doing yoga and toward the yoga teacher, the zooming effect through the train tunnel and toward the father and child, the zooming effect with the microphone moving toward Jamie Lynn Sigler, and Jamie Lynn Sigler scoring the winning shot while playing air hockey with her family) during the presentation of the major statement interferes with comprehension of the major statement."),
    ]))

# ---------------------------------------------------------------- KISQALI
LETTERS.append(dict(
    letter_id="2025-09-09_KISQALI_188751", text_file="2025-09-09_KISQALI_188751.txt",
    brand="KISQALI", generic="ribociclib", label_key="KISQALI", material_type="TV ad",
    material_description="DTC broadcast advertisement (TV ad) “KISQALI_mBC_OKE_Jordan 60 Second Major Statement Update_US_2.25”",
    exhibit_urls=["https://www.fda.gov/media/188745/download"],
    scope_note=("TV ad storyboard with a text layer. The VO claims FDA lists as context (“…a pill that stops cancer from "
                "growing…and can help me live longer.” and the indication statement) and the postmenopausal OS claim, which "
                "matches the PI, are not recorded as findings."),
    records=[
        C("Premenopausal women taking KISQALI with an NSAI and goserelin lived for 58.7 months vs 47.7 months on an NSAI and goserelin alone",
          "SUPER, frame 13", ["SEC", "QNT", "EFF"],
          "The SUPER gives median overall survival from a 54-month extended exploratory analysis that was not prespecified, "
          "had no control of type 1 error and may be skewed by censoring, and that needs the full Kaplan-Meier curve to "
          "interpret. The PI's Clinical Studies give the final protocol analysis: median OS not reached on Kisqali versus "
          "40.7 months on the comparator (HR 0.699).",
          "However, the OS results for premenopausal women presented on frame 13 are from a 54-month extended exploratory analysis, which was not pre-specified and is observational in nature.",
          ["CLINICAL STUDIES"], ["sec-45"]),
        P("SUPER, frame 13 (material information for the claim “KISQALI . . . can help me live longer”)", ["EFF"],
          "The SUPER shows 40 words in about 6 seconds (about 400 words per minute, well above typical reading speed) while "
          "the audio states the indication and music with lyrics plays, so most viewers cannot read the material "
          "information about efficacy.",
          "Overall, by presenting competing modalities during the presentation of the SUPER, which itself is presented in a manner that would not allow most viewers to read, process, and comprehend the material information it presents, the TV ad misleadingly undermines the communication of material information about the drug's efficacy."),
    ]))
