"""Hand-authored gold records for part d2: every 2026 letter in the curated file (29 letters).

Each record was written from a full reading of the letter. Claims are copied verbatim from the letter
(surrounding quotation marks, footnote markers, edge ellipses and sub-bullet glyphs dropped). The build
script (scripts/gold_d2_build.py) adds ids, verification flags, exhibit files and categories.

Conventions used throughout:
* checkable=True when the pinned PI alone lets a reviewer see the problem FDA describes (PI numbers,
  populations, endpoints, indication, design facts, listed risks, or no support at all when FDA's ground is
  lack of evidence). checkable=False when FDA relies on facts outside the PI (post hoc or open-label
  extension analyses, other approved products, outside study design) and then other=True, or when the
  objection depends on video, audio or page layout (then other=False).
* Statements FDA quotes only as examples of benefit presentations in a piece whose problem is missing or
  less prominent risk information are kept as claims with checkable=False; the omission or presentation
  record carries the objection.
* Indication omissions are omission records whose omitted_risks names the INDICATIONS AND USAGE section.
* label_section_ids are the ids printed by `gold_tools.py sections` for the pinned XML. Sections without an
  ID attribute get the tool's synthesized "sec-<n>" id, which precheck/labels/spl.py reproduces.
"""
from __future__ import annotations


def C(claim, loc, cats, why, quote, cited=(), ids=(), check=True, other=False, exh=None, note=None):
    return dict(kind="claim", claim=claim, loc=loc, cats=list(cats), why=why, quote=quote, cited=list(cited),
                ids=list(ids), omitted=[], check=check, other=other, exh=exh, note=note)


def O(loc, cats, why, quote, omitted, cited=(), ids=(), check=True, other=False):
    return dict(kind="omission", claim=None, loc=loc, cats=list(cats), why=why, quote=quote, cited=list(cited),
                ids=list(ids), omitted=list(omitted), check=check, other=other, exh=None, note=None)


def P(loc, cats, why, quote, cited=(), ids=(), check=False, other=False):
    return dict(kind="presentation", claim=None, loc=loc, cats=list(cats), why=why, quote=quote, cited=list(cited),
                ids=list(ids), omitted=[], check=check, other=other, exh=None, note=None)


# Labels pinned with scripts/gold_tools.py label <BRAND> <letter date> (see hand-back for overrides).
LABELS = {
    "ANKTIVA": {"setid": "eae31db8-3e7a-d9e0-708d-74419d1b50ff", "version": 9, "published_date": "2025-06-26", "effective_date": "20250624", "path": "data/raw/labels/eae31db8-3e7a-d9e0-708d-74419d1b50ff/v9.xml"},
    "BRUKINSA_v21": {"setid": "3e08fe23-d70e-424c-bc51-1222e320f902", "version": 21, "published_date": "2025-12-05", "effective_date": "20250924", "path": "data/raw/labels/3e08fe23-d70e-424c-bc51-1222e320f902/v21.xml"},
    "NEFFY": {"setid": "a1758142-a905-401d-8961-05829f51023a", "version": 5, "published_date": "2025-11-17", "effective_date": "20251027", "path": "data/raw/labels/a1758142-a905-401d-8961-05829f51023a/v5.xml"},
    "VYVGART HYTRULO": {"setid": "7104d9e5-9910-47f5-9a93-741ac50f43b6", "version": 9, "published_date": "2025-12-05", "effective_date": "20251202", "path": "data/raw/labels/7104d9e5-9910-47f5-9a93-741ac50f43b6/v9.xml"},
    "WEGOVY": {"setid": "ee06186f-2aa3-4990-a760-757579d8f77b", "version": 14, "published_date": "2026-01-06", "effective_date": "20251222", "path": "data/raw/labels/ee06186f-2aa3-4990-a760-757579d8f77b/v14.xml"},
    "TREMFYA": {"setid": "1e6dc9ae-1c4c-42d9-87aa-c315ecc51b56", "version": 27, "published_date": "2025-11-17", "effective_date": "20251027", "path": "data/raw/labels/1e6dc9ae-1c4c-42d9-87aa-c315ecc51b56/v27.xml"},
    "VONJO": {"setid": "4b5ab444-0e1a-4984-99db-76ad11a298ee", "version": 8, "published_date": "2025-11-17", "effective_date": "20251010", "path": "data/raw/labels/4b5ab444-0e1a-4984-99db-76ad11a298ee/v8.xml"},
    "OZEMPIC": {"setid": "adec4fd2-6858-4c99-91d4-531f5f2a2d79", "version": 18, "published_date": "2026-01-26", "effective_date": "20251014", "path": "data/raw/labels/adec4fd2-6858-4c99-91d4-531f5f2a2d79/v18.xml"},
    "LUCEMYRA": {"setid": "b748f308-ba71-4fd9-84ec-ec7e0f210885", "version": 9, "published_date": "2026-01-23", "effective_date": "20260121", "path": "data/raw/labels/b748f308-ba71-4fd9-84ec-ec7e0f210885/v9.xml"},
    "ALYMSYS": {"setid": "6b4040a2-a5c5-4ff0-ab45-935d7e49cf78", "version": 9, "published_date": "2026-03-24", "effective_date": "20260323", "path": "data/raw/labels/6b4040a2-a5c5-4ff0-ab45-935d7e49cf78/v9.xml"},
    "ADCETRIS": {"setid": "3904f8dd-1aef-3490-e48f-bd55f32ed67f", "version": 38, "published_date": "2025-11-17", "effective_date": "20251111", "path": "data/raw/labels/3904f8dd-1aef-3490-e48f-bd55f32ed67f/v38.xml"},
    "NIKTIMVO": {"setid": "bb6dba23-e7a6-4765-a1e6-b9e277ce0381", "version": 5, "published_date": "2025-11-18", "effective_date": "20250116", "path": "data/raw/labels/bb6dba23-e7a6-4765-a1e6-b9e277ce0381/v5.xml"},
    "AMVUTTRA": {"setid": "8db0facb-81b6-4006-9239-27dc6409c5d3", "version": 8, "published_date": "2025-11-17", "effective_date": "20251106", "path": "data/raw/labels/8db0facb-81b6-4006-9239-27dc6409c5d3/v8.xml"},
    "NUBEQA": {"setid": "1a7cb212-56e4-4b9d-a73d-bfee7fe4735e", "version": 23, "published_date": "2026-04-13", "effective_date": "20250603", "path": "data/raw/labels/1a7cb212-56e4-4b9d-a73d-bfee7fe4735e/v23.xml"},
    "BRUKINSA_v22": {"setid": "3e08fe23-d70e-424c-bc51-1222e320f902", "version": 22, "published_date": "2026-02-03", "effective_date": "20260202", "path": "data/raw/labels/3e08fe23-d70e-424c-bc51-1222e320f902/v22.xml"},
    "SUCRAID": {"setid": "d613bb7f-c3f4-462e-81a2-da2347cc4b6b", "version": 21, "published_date": "2025-12-31", "effective_date": "20251229", "path": "data/raw/labels/d613bb7f-c3f4-462e-81a2-da2347cc4b6b/v21.xml"},
    "PHOTOFRIN": {"setid": "5c4841b4-fbc0-4163-8ee1-cb28629cbfbf", "version": 15, "published_date": "2026-04-30", "effective_date": "20260428", "path": "data/raw/labels/5c4841b4-fbc0-4163-8ee1-cb28629cbfbf/v15.xml"},
    "VYEPTI": {"setid": "79065861-6aa5-4d1f-829f-3a6471286b36", "version": 30, "published_date": "2026-06-22", "effective_date": "20260605", "path": "data/raw/labels/79065861-6aa5-4d1f-829f-3a6471286b36/v30.xml"},
    "TOBI PODHALER": {"setid": "c4b5bb1f-e158-4ac1-9c35-e98a416c743a", "version": 13, "published_date": "2026-06-18", "effective_date": "20260415", "path": "data/raw/labels/c4b5bb1f-e158-4ac1-9c35-e98a416c743a/v13.xml"},
    "BEYFORTUS": {"setid": "2f08fa60-f674-432d-801b-1f9514bd9b39", "version": 27, "published_date": "2026-07-13", "effective_date": "20260626", "path": "data/raw/labels/2f08fa60-f674-432d-801b-1f9514bd9b39/v27.xml"},
    "FILSPARI": {"setid": "d7354af1-f304-f4d9-e053-2995a90ab219", "version": 7, "published_date": "2026-04-17", "effective_date": "20260409", "path": "data/raw/labels/d7354af1-f304-f4d9-e053-2995a90ab219/v7.xml"},
    "VECTIBIX": {"setid": "e0fa4bca-f245-4d92-ae29-b0c630a315c2", "version": 161, "published_date": "2026-06-26", "effective_date": "20260623", "path": "data/raw/labels/e0fa4bca-f245-4d92-ae29-b0c630a315c2/v161.xml"},
    "JEUVEAU": {"setid": "17a914c1-e54b-4b50-965d-b0fd9111bba4", "version": 8, "published_date": "2023-12-14", "effective_date": "20230428", "path": "data/raw/labels/17a914c1-e54b-4b50-965d-b0fd9111bba4/v8.xml"},
    "NEREUS": {"setid": "1a021ebd-16ac-4354-b4b2-1c3950c091e5", "version": 5, "published_date": "2026-10-19", "effective_date": "20260901", "path": "data/raw/labels/1a021ebd-16ac-4354-b4b2-1c3950c091e5/v5.xml"},
    "INLEXZO": {"setid": "3aef8dbc-34d0-4150-89f0-3b16cf0fbfdb", "version": 2, "published_date": "2026-10-29", "effective_date": "20261026", "path": "data/raw/labels/3aef8dbc-34d0-4150-89f0-3b16cf0fbfdb/v2.xml"},
    "ZORYVE_foam": {"setid": "f9e0b4a9-a227-4947-b00c-41fb18d16589", "version": 14, "published_date": "2026-10-09", "effective_date": "20261007", "path": "data/raw/labels/f9e0b4a9-a227-4947-b00c-41fb18d16589/v14.xml"},
}

LETTERS: list[dict] = []


def L(**kw):
    kw.setdefault("ocr_pages", [])
    kw.setdefault("in_scope", None)
    LETTERS.append(kw)


# =====================================================================================================
# 1. ANKTIVA untitled, 2026-01-07
_q1 = ("These representations on the webpage and consumer webpage misbrand Anktiva by misleadingly suggesting that "
       "QUILT-3.032 provided interpretable results regarding the effects of Anktiva on cystectomy avoidance and DSS, "
       "even though the design of the QUILT-3.032 study was not capable of establishing improvement on these "
       "time-to-event efficacy endpoints.")
_q2 = ("However, as QUILT-3.032 was designed as a single-arm study (i.e., with no comparator arm) and cystectomy "
       "avoidance and DSS are time-to-event efficacy endpoints, the reported cystectomy avoidance and DSS results are "
       "uninterpretable; absent an appropriate comparator, it is not possible to determine if the observed effect is "
       "attributable to Anktiva or to other factor(s), such as the natural history of the disease.")
L(letter_id="2026-01-07_ANKTIVA_190567", text_file="2026-01-07_ANKTIVA_190567.txt", letter_type="untitled",
  date="2026-01-07", company="Altor BioScience, LLC (an indirect wholly-owned subsidiary of ImmunityBio, Inc.)",
  brand="ANKTIVA", generic="nogapendekin alfa inbakicept-pmln", material_type="HCP + consumer webpages",
  material_description="“Efficacy and Safety” webpage (US-ANK-250071-v1.0) of the ANKTIVA HCP branded website and "
                       "“Why ANKTIVA®” webpage (US-ANK-250072-v1.0) of the ANKTIVA consumer website",
  label=LABELS["ANKTIVA"],
  scope_note="The letter names no label section, but the PI's CLINICAL STUDIES describes QUILT-3.032 as a single-arm trial "
             "whose efficacy outcomes were complete response and duration of response only, so the cystectomy and "
             "survival claims are checkable from the label. Records 1 and 2 join a heading and its value that the letter "
             "prints as nested bullets. An untitled letter of September 9, 2025 addressed similar claims.",
  records=[
      C("% Of Responders Who Were Cystectomy Free At 36 Months 84%", "“Efficacy and Safety” HCP webpage", ["SEC", "EFF"],
        "The 36-month cystectomy-free rate is a time-to-event result from QUILT-3.032, a single-arm study in which Anktiva "
        "was approved on complete response and duration of response, so it cannot be attributed to Anktiva without a "
        "comparator. The footnote calling it a prespecified secondary endpoint to be interpreted with caution does not cure this.",
        _q1),
      C("Disease-Specific Overall Survival at 36 Months 99%", "“Efficacy and Safety” HCP webpage", ["SEC", "EFF"],
        "Disease-specific survival at 36 months is a time-to-event result from the single-arm QUILT-3.032 study, so it is "
        "uninterpretable without a comparator and may reflect the natural history of the disease.", _q2),
      C("84% of patients who responded to ANKTIVA were able to keep their bladders at 36 months (n=100)",
        "“Why ANKTIVA®” consumer webpage", ["SEC", "EFF"],
        "Consumer version of the cystectomy avoidance result from the single-arm QUILT-3.032 study, which cannot establish "
        "an effect of Anktiva on a time-to-event endpoint.", _q1),
      C("99% Disease-Specific Overall Survival at 36 Months", "“Why ANKTIVA®” consumer webpage", ["SEC", "EFF"],
        "Consumer version of the disease-specific survival result from the single-arm QUILT-3.032 study, which cannot "
        "establish an effect of Anktiva on a time-to-event endpoint.", _q2),
  ])

# =====================================================================================================
# 2. BRUKINSA untitled, 2026-01-07
L(letter_id="2026-01-07_BRUKINSA_190549", text_file="2026-01-07_BRUKINSA_190549.txt", letter_type="untitled",
  date="2026-01-07", company="BeOne Medicines USA, Inc.", brand="BRUKINSA", generic="zanubrutinib", material_type="TV ad",
  material_description="DTC broadcast advertisement (0525-BRU-PRC-137)", label=LABELS["BRUKINSA_v21"],
  scope_note="TV ad with no exhibit attached. The risk finding depends on the ad's gondola and mountaintop travel imagery; "
             "the other findings are major statement presentation issues.",
  records=[
      C("With a CLL diagnosis, there may be moments that seem unclear. But when it’s time for treatment, one thing is clear: Brukinsa.",
        "voiceover, opening", ["RISK"],
        "Part of the claims and travel imagery whose totality suggests that patients on Brukinsa can travel freely and stay "
        "in control, which downplays serious side effects and the need for regular monitoring.",
        "The totality of these claims and presentations creates a misleading impression regarding the risk profile of Brukinsa.",
        check=False),
      C("See your future clearly again with Brukinsa. Ask your doctor about Brukinsa, the CLL treatment that keeps you in control.",
        "voiceover, final scenes", ["RISK"],
        "With scenes of the patient travelling by gondola to a mountaintop, the claim that Brukinsa keeps patients in control "
        "implies they can travel and keep a normal, active lifestyle, downplaying serious adverse reactions and the regular "
        "health care provider visits needed to monitor them.",
        "Therefore, these claims and presentations create a misleading impression that patients on Brukinsa can maintain a "
        "normal, active lifestyle, thereby downplaying the serious side effects and monitoring requirements.",
        check=False),
      P("major statement", ["MS"],
        "Parts of the major statement have audio without verbatim matching text, and some SUPERs carry text that is not in "
        "the audio, so the major statement is not presented in dual modality.",
        "Therefore, the TV ad is misleading because it fails to present the major statement concurrently using both audio "
        "and text (dual modality)."),
      P("major statement", ["MS"],
        "The major statement plays at the emotional peak of the ad, over the family reunion on the mountaintop, and these "
        "attention-grabbing visuals interfere with comprehension of the risks.",
        "Therefore, the TV ad is misleading because these compelling and attention-grabbing visuals during the presentation "
        "of the major statement interfere with comprehension of the major statement."),
  ])

# =====================================================================================================
# 3. NEFFY untitled, 2026-01-23
_neffy_q34 = ("These claims are misleading because they suggest that Neffy alone can provide assurance that a patient with a "
              "history of life-threatening allergic reactions does not need to worry or take precautionary measures to "
              "avoid exposure to allergens.")
_neffy_w34 = ("Suggests that having Neffy frees patients with life-threatening allergies from stress or hesitation and from "
              "the need to take precautions against allergen exposure, which is not the case.")
L(letter_id="2026-01-23_NEFFY_190753", text_file="2026-01-23_NEFFY_190753.txt", letter_type="untitled", date="2026-01-23",
  company="ARS Pharmaceutical Operations, Inc.", brand="NEFFY", generic="epinephrine nasal spray", material_type="TV ad",
  material_description="DTC broadcast advertisement (NEF-US-0882-1)", label=LABELS["NEFFY"],
  scope_note="TV ad with no exhibit attached. The Patient Information section of the pinned SPL has no ID attribute and "
             "is cited by its synthesized id sec-63. An untitled letter of September 9, 2025 addressed similar claims.",
  records=[
      C("No needles! Goodbye!", "Jingle, 0:04 and 0:53", ["EFF", "QOL"],
        "Suggests patients can say goodbye to all injectable treatment for allergic emergencies, but the Patient Information "
        "tells patients to get emergency medical help after using Neffy, which may involve injectable treatment; the SUPER "
        "about other injectable products does not cure this.",
        "These claims are misleading because they suggest that patients will be able to completely avoid using any "
        "injectable treatments for emergency treatment of allergic reactions (i.e., say “goodbye” to needles) when this has "
        "not been demonstrated.",
        cited=["Patient Information (PPI)"], ids=["sec-63"]),
      C("Goodbye, needle fear.", "Audio voiceover (VO), 0:26", ["EFF", "QOL"],
        "Suggests Neffy eliminates needle fear or otherwise improves patients' mental or emotional state about needles, and "
        "FDA knows of no evidence for any such effect.",
        "FDA is unaware of any evidence to support suggestions that treatment with Neffy has an effect on needle fear or "
        "otherwise has a positive impact on a patient’s mental or emotional state regarding needles."),
      C("Hello, getaways. Goodbye, stressful days.", "VO, 0:19", ["EFF", "QOL"], _neffy_w34, _neffy_q34,
        check=False, other=True),
      C("Hello, celebration. Goodbye, hesitation.", "VO, 0:22", ["EFF", "QOL"], _neffy_w34, _neffy_q34,
        check=False, other=True),
      P("0:03, 0:06, 0:14 and 0:17", ["ADM"],
        "Repeated shots of the device out of its blister pack in a carry case, bags and a pocket contradict the instruction "
        "to keep Neffy in the blister pack until use; each device sprays once, so improper storage can leave patients unable "
        "to dose in an emergency.",
        "In addition, the TV ad is misleading regarding the storage and handling of Neffy.",
        cited=["PATIENT COUNSELING INFORMATION", "Patient Information (PPI), How should I store neffy?"],
        ids=["S17", "sec-63"],
        check=True),
  ])

# =====================================================================================================
# 4. VYVGART HYTRULO untitled 191009, 2026-01-30
_vy_adm_w = ("With scenes of travel and tailgating, these claims suggest self-injection can be done easily anywhere, "
             "oversimplifying an administration process that the Instructions for Use set out in detailed steps (30 minutes "
             "to reach room temperature, gathering supplies, hand washing, abdominal injection, sharps disposal). The small "
             "SUPER pointing to the Instructions for Use does not cure this.")
_vy_adm_q = ("These claims and presentations are misleading because they suggest that the administration of Vyvgart Hytrulo "
             "can be easily completed while traveling or attending an outdoor sporting event, thereby oversimplifying the "
             "administration process.")
_vy_omit = dict(
    loc="major statement", cats=["RISK"],
    why="The major statement omits the hypersensitivity and infusion or injection-related reaction warnings, including the "
        "symptoms the Patient Information tells patients to act on.",
    quote="The TV ad is also misleading because it includes claims and presentations about the uses and benefits of Vyvgart "
          "Hytrulo but omits material risk information pertaining to the warning and precautions for hypersensitivity "
          "reactions and infusion/injection-related reactions.",
    omitted=["5.2 Hypersensitivity Reactions", "5.3 Infusion/Injection-Related Reactions"],
    cited=["Patient Information, What are the possible side effects of VYVGART HYTRULO?",
           "warning and precautions for hypersensitivity reactions and infusion/injection-related reactions"],
    ids=["PPI", "S5.2", "S5.3"])
L(letter_id="2026-01-30_VYVGART-HYTRULO_191009", text_file="2026-01-30_VYVGART-HYTRULO_191009.txt", letter_type="untitled",
  date="2026-01-30", company="argenx US, Inc.", brand="VYVGART HYTRULO", generic="efgartigimod alfa and hyaluronidase-qvfc",
  material_type="TV ad", material_description="DTC television advertisement (US-VYV_HYT-25-00032)",
  label=LABELS["VYVGART HYTRULO"],
  scope_note="TV ad with no exhibit attached.",
  records=[
      C("It’s my treatment, my way", "man in coffee shop (audio)", ["ADM"], _vy_adm_w, _vy_adm_q,
        cited=["Instructions for Use"], ids=["IFU"]),
      C("VYVGART Hytrulo self-injection for treatment MY way", "SUPER", ["ADM"], _vy_adm_w, _vy_adm_q,
        cited=["Instructions for Use"], ids=["IFU"]),
      C("Vyvgart Hytrulo, for weekend-away Steve.", "barista (audio), coffee cup labeled “WEEKEND AWAY Steve”", ["ADM"],
        _vy_adm_w, _vy_adm_q, cited=["Instructions for Use"], ids=["IFU"]),
      C("It’s travel ready, and can go where I go", "man on a mountain walkway (audio)", ["ADM"], _vy_adm_w, _vy_adm_q,
        cited=["Instructions for Use"], ids=["IFU"]),
      C("VYVGART Hytrulo self-injection can go where I go.", "SUPER", ["ADM"], _vy_adm_w, _vy_adm_q,
        cited=["Instructions for Use"], ids=["IFU"]),
      C("Self-injection fits my plans", "woman in coffee shop (audio)", ["ADM"], _vy_adm_w, _vy_adm_q,
        cited=["Instructions for Use"], ids=["IFU"]),
      C("VYVGART Hytrulo A self-injection that can fit MY plans", "SUPER, before a stadium tailgating scene", ["ADM"],
        _vy_adm_w, _vy_adm_q, cited=["Instructions for Use"], ids=["IFU"]),
      O(**_vy_omit),
      P("major statement", ["MS"],
        "Attention-grabbing visuals during the major statement (a zoom onto food on a grill, tailgating, a robotic arm, a "
        "family on a mountain path taking a selfie) interfere with comprehension of the risks.",
        "The TV ad is misleading because the attention-grabbing visuals (e.g., zooming effect into a close-up of food cooking "
        "on a grill followed by a woman at a tailgating event in a stadium parking lot with friends, a woman looking at a "
        "robotic arm with several other people, a man walking with his family and then taking a selfie on a path on top of "
        "a mountain range) during the presentation of the major statement interfere with comprehension of the major statement."),
  ])

# =====================================================================================================
# 5. VYVGART HYTRULO untitled 191010, 2026-01-30
_vy2_w = ("With scenes of CIDP patients golfing, driving and meeting friends, the claims imply all patients on Vyvgart "
          "Hytrulo can do these activities with little or no limitation, but the trial enrolled patients with disability "
          "and showed only a longer time to clinical deterioration.")
_vy2_q = ("The totality of these claims and presentations create a misleading impression that all patients with CIDP, while "
          "on treatment with Vyvgart Hytrulo, can expect to engage in these activities (e.g., playing golf, driving a car) "
          "and remain functional with little to no diminishment of or restrictions to daily activities, when this has not "
          "been demonstrated.")
_vy2_adm_w = ("Suggests a dose takes about 30 seconds and can be given while golfing, oversimplifying the detailed "
              "preparation and administration steps in the Instructions for Use. The small SUPER pointing to the "
              "Instructions for Use does not cure this.")
_vy2_adm_q = ("These claims and presentations are misleading because they suggest that the administration of Vyvgart "
              "Hytrulo can be completed in 30 seconds while participating in outdoor activities such as golfing, thereby "
              "oversimplifying the administration process.")
L(letter_id="2026-01-30_VYVGART-HYTRULO_191010", text_file="2026-01-30_VYVGART-HYTRULO_191010.txt", letter_type="untitled",
  date="2026-01-30", company="argenx US, Inc.", brand="VYVGART HYTRULO", generic="efgartigimod alfa and hyaluronidase-qvfc",
  material_type="TV ad", material_description="DTC television advertisement (US-VYV_HYT-24-00109)",
  label=LABELS["VYVGART HYTRULO"],
  scope_note="TV ad with no exhibit attached. The claim that the drug was proven to reduce the risk of symptoms getting "
             "worse is close to the PI's time-to-deterioration result and is objectionable only within the ad's totality, "
             "so it is marked not checkable from the label.",
  records=[
      C("and while I still have CIDP, I have a chance to live vividly.", "patient (audio)", ["EFF", "QOL"], _vy2_w, _vy2_q,
        cited=["CLINICAL STUDIES"], ids=["S14.2"]),
      C("Vyvgart Hytrulo has been proven to significantly reduce the risk of symptoms getting worse.", "audio", ["EFF"],
        "One of the claims whose totality, with the golf and driving scenes, implies patients will stay functional with "
        "little or no restriction, while the trial showed only a longer time to clinical deterioration.", _vy2_q,
        cited=["CLINICAL STUDIES"], ids=["S14.2"], check=False),
      C("I’m hitting fairways with the fellas. I’m hitting the road with my number one. That’s how we live vividly with Vyvgart Hytrulo",
        "patient (audio)", ["EFF", "QOL"], _vy2_w, _vy2_q, cited=["CLINICAL STUDIES"], ids=["S14.2"]),
      C("For patients identified as responders entering the main part of the study, the risk of arm and leg symptoms getting "
        "worse was 61% lower for patients taking VYVGART Hytrulo, compared to patients taking placebo (VYVGART Hytrulo=111 "
        "patients; placebo=110 patients).", "SUPER", ["QNT", "EFF"],
        "The 61% figure restates the hazard ratio of 0.394 for time to clinical deterioration as a lower risk of worsening; a "
        "hazard ratio does not show the actual risk reduction, and the risk difference for relapse was about 25.7%.",
        "This claim is misleading because the time to clinical deterioration, the primary endpoint of the clinical trial, is "
        "not the same as the risk of worsening.", cited=["CLINICAL STUDIES"], ids=["S14.2"]),
      C("And I can treat my CIDP with a once weekly injection in about 30 seconds", "man golfing (audio)", ["ADM"],
        _vy2_adm_w, _vy2_adm_q, cited=["Instructions for Use"], ids=["IFU"]),
      C("VYVGART Hytrulo (efgartigimod alfa and hyaluronidase-qvfc) a once-weekly self-injection that takes about 30 seconds",
        "on-screen text", ["ADM"], _vy2_adm_w, _vy2_adm_q, cited=["Instructions for Use"], ids=["IFU"]),
      O(**_vy_omit),
      P("major statement", ["MS"],
        "Frequent scene changes (golf, a crosswalk, driving, food trucks) and on-screen text (a license plate reading "
        "NMBR 1) during the major statement interfere with comprehension of the risks.",
        "The TV ad is misleading because the attention-grabbing visuals (e.g., multiple scene changes that alternate between "
        "a man putting on a golf course, to a car stopping for a pedestrian in a crosswalk, to a woman driving a car, to four "
        "men walking on a golf course, to a woman pulling up in her car to several food trucks) and on-screen text (a car "
        "license plate “NMBR 1”) during the presentation of the major statement interfere with comprehension of the major "
        "statement."),
  ])

# =====================================================================================================
# 6. WEGOVY untitled, 2026-02-05 (page 1 of the letter has no text layer)
_weg_sup_w = ("Part of claims and presentations whose totality suggests that, because it is a pill, Wegovy offers superior "
              "efficacy or safety over other approved GLP-1 treatments for weight loss; the PI shows only placebo-controlled "
              "data for the tablet.")
_weg_sup_q = ("The totality of these claims and presentations misleadingly suggest that because of its dosage form (i.e., pill), "
              "Wegovy offers an advancement or improvement (i.e., superior efficacy and/or safety) over other currently "
              "approved glucagon-like peptide-1 (GLP-1) treatments for weight loss.")
_weg_ll_w = ("Implies more weight loss than other approved GLP-1 treatments and benefits beyond weight loss such as emotional "
             "relief, reduced psychological burden or hope, none of which has been demonstrated.")
_weg_ll_q = ("For example, the claims “live lighter” and “a way forward” misleadingly imply additional weight loss compared to "
             "other currently approved GLP-1 treatments, when this has not been demonstrated.")
_weg_cs = dict(cited=["CLINICAL STUDIES"], ids=["ID_ab59ceb6-2b1a-4ba2-9144-0e0caefc328b"])
L(letter_id="2026-02-05_WEGOVY_191020", text_file="2026-02-05_WEGOVY_191020.txt", letter_type="untitled", date="2026-02-05",
  company="Novo Nordisk Inc.", brand="WEGOVY", generic="semaglutide", material_type="TV ad",
  material_description="DTC television broadcast advertisement “January 2026 Pill Spot” (US25SEMO01839) for WEGOVY tablets",
  label=LABELS["WEGOVY"], ocr_pages=[0],
  scope_note="TV ad with no exhibit attached. Page 1 of the letter PDF has no text layer, so the claims quoted there were "
             "verified against an OCR of that page and checked visually. “Meet Wegovy pill” (voiceover and on-screen) is "
             "listed but makes no claim on its own and is not recorded. The pinned SPL covers Wegovy injection and tablets.",
  records=[
      C("The first and only FDA approved GLP-1 weight loss pill.", "VO", ["SUP"], _weg_sup_w, _weg_sup_q, **_weg_cs),
      C("Only GLP-1 weight-loss pill", "ON-SCREEN TEXT", ["SUP"], _weg_sup_w, _weg_sup_q, **_weg_cs),
      C("Weight loss has never looked like this.", "VO", ["SUP", "EFF"], _weg_sup_w, _weg_sup_q, **_weg_cs),
      C("Now you can live lighter by losing weight.", "VO", ["EFF", "SUP", "QOL"], _weg_ll_w, _weg_ll_q, **_weg_cs),
      C("LIVE LIGHTER™ by losing weight", "ON-SCREEN TEXT", ["EFF", "SUP", "QOL"], _weg_ll_w, _weg_ll_q, **_weg_cs),
      C("The power of Wegovy, now in the palm of your hand.", "VO", ["SUP"], _weg_sup_w, _weg_sup_q, **_weg_cs),
      C("Weight loss with Wegovy isn’t a shortcut. It’s a way forward.", "VO", ["EFF", "SUP", "QOL"], _weg_ll_w, _weg_ll_q,
        **_weg_cs),
      C("Live lighter by losing weight and keeping it off.", "VO", ["EFF", "SUP", "QOL"], _weg_ll_w, _weg_ll_q, **_weg_cs),
      C("LIVE LIGHTER™ by losing weight and keeping it off", "ON-SCREEN TEXT", ["EFF", "SUP", "QOL"], _weg_ll_w, _weg_ll_q,
        **_weg_cs),
      P("major statement", ["MS"],
        "SUPERs in the major statement carry information that is not in the audio, so the major statement is not presented "
        "in dual modality.",
        "Therefore, the TV ad is misleading because it fails to present the major statement concurrently using both audio "
        "and text (dual modality)."),
  ])

# =====================================================================================================
# 7. TREMFYA untitled, 2026-02-06
_tr_rem_w = ("Implies many treated patients reach clinical remission at one year and keep it through two years, but the "
             "one-year rates (45% and 50% at Week 44 in UC2) are only among patients who responded at Week 12 (38% and about "
             "39% did not respond in UC1 and UC3), and the two-year figures come from a long-term extension that enrolled a "
             "further selected subset.")
_tr_rem_q = ("Therefore, it is misleading to suggest that “many people” or “~1 out of 2 patients” treated with Tremfya will "
             "achieve clinical remission at one year when in fact, 38% and about 39% of patients in UC1 and UC3, "
             "respectively, did not respond to treatment at Week 12.")
_tr_heal_w = ("Suggests Tremfya cures ulcerative colitis (“healing”), but endoscopic response or remission does not guarantee "
              "a long-term curative effect; the disclaimer that visually assessed areas may not represent the whole colon "
              "does not cure this.")
_tr_heal_q = ("These claims misleadingly overstate the efficacy of Tremfya by suggesting that Tremfya has been shown to have a "
              "curative effect in patients with moderately to severely active ulcerative colitis (e.g., by “healing”), when "
              "this is not the case.")
_tr_cs = dict(cited=["CLINICAL STUDIES"], ids=["S14.3"])
L(letter_id="2026-02-06_TREMFYA_191066", text_file="2026-02-06_TREMFYA_191066.txt", letter_type="untitled", date="2026-02-06",
  company="Janssen Biotech, Inc.", brand="TREMFYA", generic="guselkumab", material_type="TV ad",
  material_description="DTC television advertisement “TREMFYA DTC UC TVC SubQ Endcard” (CP-486293)",
  label=LABELS["TREMFYA"],
  scope_note="TV ad with no exhibit attached. The one-year responder-subset problem is visible in the PI's CLINICAL STUDIES; "
             "the two-year claims also rely on the QUASAR long-term extension poster, which is outside the PI. The healing "
             "claims rest on FDA's view that endoscopic endpoints do not show a cure, which the PI does not state.",
  records=[
      C("Many people experienced remission at 1 and even 2 years", "AVO, 0:13", ["EFF", "QNT", "SEC"], _tr_rem_w, _tr_rem_q, **_tr_cs),
      C("~1 out of 2 patients were in clinical remission at 1 year and at 2 years", "SUPER, 0:13", ["EFF", "QNT", "SEC"],
        _tr_rem_w, _tr_rem_q, **_tr_cs),
      C("MANY PEOPLE EXPERIENCED REMISSION at 1 and even 2 years", "SUPER, 0:13", ["EFF", "QNT", "SEC"], _tr_rem_w, _tr_rem_q,
        **_tr_cs),
      C("Some saw one hundred percent visible healing of their intestinal lining", "AVO, 0:18", ["EFF"], _tr_heal_w, _tr_heal_q,
        check=False, other=True),
      C("Some saw 100% VISIBLE HEALING of their intestinal lining", "SUPER, 0:18", ["EFF"], _tr_heal_w, _tr_heal_q,
        check=False, other=True),
      C("Healing is possible with Tremfya", "AVO, 0:34", ["EFF"], _tr_heal_w, _tr_heal_q, check=False, other=True),
      C("HEALING IS POSSIBLE with Tremfya® (guselkumab)", "SUPER, 0:34", ["EFF"], _tr_heal_w, _tr_heal_q, check=False, other=True),
      C("1 out of 3 patients achieved endoscopic remission at one year", "SUPER, 0:18 and 0:34", ["EFF", "QNT"],
        "Suggests a third of all treated patients reach endoscopic remission at one year, but the 35% and 34% rates at Week 44 "
        "in UC2 apply only to patients who had responded at Week 12 of induction.",
        "This claim misleadingly overstates the efficacy of Tremfya by suggesting that a third of patients treated with "
        "Tremfya will achieve endoscopic remission at one year, when this is not the case.", **_tr_cs),
      O("major statement", ["RISK"],
        "The major statement omits the infections warning, which the Medication Guide gives as Tremfya possibly lowering the "
        "immune system's ability to fight infections and increasing the risk of infections.",
        "Specifically, the major statement does not communicate the following from the “What is the most important "
        "information I should know about TREMFYA?” section of the Medication Guide (in pertinent part; emphasis added)",
        omitted=["5.2 Infections"],
        cited=["warning and precaution for infections",
               "Medication Guide, What is the most important information I should know about TREMFYA?"],
        ids=["S5.2", "MED"]),
  ])

# =====================================================================================================
# 8. VONJO untitled, 2026-02-06
_vo_w = ("With imagery of an older man walking his dog, meeting a friend, eating ice cream and dancing, the claim suggests "
         "Vonjo improves health-related quality of life such as emotional and social functioning, but the PERSIST-2 total "
         "symptom score endpoint failed against best available therapy (p=0.08).")
_vo_q = ('The totality of these claims and presentations makes the TV ad misleading by suggesting that Vonjo allows patients '
         'to "turn the page" by impacting their health-related quality of life, such as improving their emotional functioning '
         '(i.e., no longer being tired or in distress) and social functioning (i.e., having greater ability to do activities '
         'of their choosing).')
L(letter_id="2026-02-06_VONJO_191036", text_file="2026-02-06_VONJO_191036.txt", letter_type="untitled", date="2026-02-06",
  company="Sobi, Inc.", brand="VONJO", generic="pacritinib", material_type="TV ad",
  material_description="DTC broadcast advertisement (PP-28125)", label=LABELS["VONJO"],
  scope_note="TV ad with no exhibit attached. The quality of life finding depends on the ad's imagery and on the failed "
             "PERSIST-2 symptom score endpoint, which is not in the PI. The indication omission is recorded with "
             "omitted_risks naming INDICATIONS AND USAGE.",
  records=[
      C("turn the page with VONJO", "VO, 0:04-0:07", ["QOL"], _vo_w, _vo_q, check=False, other=True),
      C("ask your doctor if it’s time to turn the page with VONJO", "VO, 0:51-0:54", ["QOL"], _vo_w, _vo_q,
        check=False, other=True),
      O("TV ad (indication)", ["IND"],
        "The ad suggests use in adults with certain types of myelofibrosis and “low” platelet counts without saying that the "
        "indication is limited to a platelet count below 50 x 10^9/L.",
        "The TV ad is misleading because it suggests the use of Vonjo in adults with certain types of MF and “low” platelet "
        "counts, without specifying what is considered “low.”",
        omitted=["1 INDICATIONS AND USAGE"], cited=["Patient Information (PPI), What is VONJO?"], ids=["s85"]),
      O("TV ad (risk information)", ["RISK"],
        "The ad does not say that bleeding can be severe, that changes in the heart's electrical activity can be "
        "life-threatening or that diarrhea is common and can be severe, and it omits the increased risk of major "
        "cardiovascular events given in the Patient Information.",
        "By omitting this important risk information, the TV ad fails to provide material information about the "
        "consequences that may result from the use of Vonjo and creates a misleading impression about the drug’s safety.",
        omitted=["5.1 Hemorrhage", "5.2 Diarrhea", "5.4 Prolonged QT Interval", "5.5 Major Adverse Cardiac Events (MACE)"],
        cited=["Patient Information (PPI), What are the possible side effects of VONJO?"], ids=["s85"]),
      P("major statement", ["MS"],
        "The major statement plays over a pop-up book story with page turns, music changes, barking and dancing, and these "
        "visuals, scene changes and music interfere with comprehension of the risks.",
        "Therefore, the TV ad is misleading because these attention-grabbing visuals, frequent scene changes, and background "
        "music during the presentation of the major statement interfere with comprehension of the major statement."),
  ])

# =====================================================================================================
# 9. OZEMPIC untitled, 2026-02-26
_oz_sup_w = ("Part of a comparative framing, with a comedic bird-calling bit and an orange versus gray shirt contrast, that "
             "presents Ozempic as superior to other GLP-1s for type 2 diabetes, while the cardiovascular and kidney "
             "indications rest on placebo-controlled trials not designed to show superiority.")
_oz_sup_q = ("The totality of these claims and presentations create a misleading impression by framing Ozempic as superior to "
             "other glucagon-like peptide 1 receptor agonists (GLP-1s) for type 2 diabetes.")
_oz_cs = dict(cited=["CLINICAL STUDIES"], ids=["ID_f7a9d7f8-a781-4240-9ab8-150db76ef46f"])
L(letter_id="2026-02-26_OZEMPIC_191387", text_file="2026-02-26_OZEMPIC_191387.txt", letter_type="untitled", date="2026-02-26",
  company="Novo Nordisk Inc.", brand="OZEMPIC", generic="semaglutide", material_type="online video",
  material_description="DTC online video (US25OZM01130) in which an “Ozempic” character and an “other GLP-1s” character "
                       "compare FDA-approved uses",
  label=LABELS["OZEMPIC"],
  scope_note="Online video with no exhibit attached. Label pinned to the Ozempic injection SPL; the brand search also returns "
             "an oral semaglutide SPL, which is a different product.",
  records=[
      C("for adults with type 2 diabetes, Ozempic is the GLP-1 with the most FDA-approved uses", "VO (Stan), 00:14", ["IND"],
        "Implies every adult with type 2 diabetes is a candidate for all of Ozempic's indications, but the cardiovascular and "
        "kidney indications require established cardiovascular disease or chronic kidney disease; the full indications in "
        "later SUPERs do not cure the voiceover.",
        "The claim, “for adults with type 2 diabetes, Ozempic is the GLP-1 with the most FDA-approved uses” is misleading "
        "because it implies that all patients with type 2 diabetes are candidates for all the FDA-approved indications for "
        "Ozempic, when this is not the case without the presence of concurrent disease states.",
        cited=["INDICATIONS AND USAGE"], ids=["ID_bdb8b7d4-0c49-4b91-83f2-466d5e472773"]),
      C("There’s Only One Ozempic", "music at the start and on-screen claim at 1:07", ["SUP"], _oz_sup_w, _oz_sup_q, **_oz_cs),
      C("Well, I see you don’t have as many FDA-approved uses as Ozempic.", "VO (Stan), 00:49", ["SUP"], _oz_sup_w, _oz_sup_q,
        **_oz_cs),
      P("characters and comedic device, 00:07 to 1:06", ["SUP"],
        "The bird-calling gag suggests competitor GLP-1s are not worth discussing, and the bright orange shirt of the "
        "“Ozempic” character against the dull gray shirt of “other GLP-1s” adds a visual cue of superiority.",
        "The superiority implication is further compounded by the visual representation of the characters."),
      P("end of video, after 1:07", ["RISK"],
        "Risk information follows the logo and closing jingle, which signal the end of the ad, with nothing to tell viewers "
        "that risk information follows, so the risks are minimized; the link to the PI and Medication Guide does not cure this.",
        "The overall effect of disclosing risk information in this manner undermines the communication of risk information "
        "and thereby misleadingly minimizes the risks associated with the use of Ozempic."),
  ])

# =====================================================================================================
# 10. ANKTIVA warning letter (ImmunityBio), 2026-03-13
_ak_eff_q = ("First, the representations in the TV ad and podcast misleadingly suggest that Anktiva will allow all NMIBC "
             "patients treated with Anktiva to be cancer-free for the long term, when this has not been demonstrated.")
_ak_dfs_q = ("Claims such as “treat the tumor, and it doesn’t come back” and “the most important molecule that could cure "
             "cancer…and that is Anktiva” suggest an improvement on the DFS endpoint even though the single-arm design of the "
             "QUILT-3.032 study was not capable of establishing improvement on this time-to-event efficacy endpoint.")
_ak_use_q = ("Anktiva is not approved as a treatment for “all cancers” or lung cancer after failure of checkpoint inhibitors, "
             "nor is it approved for any form of cancer prevention.")
_ak_vac_q = ("Anktiva is not a vaccine, and we are not aware of data showing that Anktiva has a preventative effect in patients "
             "without cancer, including patients who have been exposed to radiation.")
_ak_pod_w = "Cited as one of the benefit claims in a podcast that presents no risk information at all."
_ak_pod_q = "However, the podcast includes no risk information."
L(letter_id="2026-03-13_ANKTIVA_WL725468", text_file="WL_immunitybio-inc-725468-03132026.txt", letter_type="warning",
  date="2026-03-13", company="ImmunityBio, Inc.", brand="ANKTIVA", generic="nogapendekin alfa inbakicept-pmln",
  material_type="TV ad + podcast",
  material_description="DTC broadcast advertisement (US-ANK-250065-v1) and DTC podcast “Is the FDA BLOCKING Life Saving "
                       "Cancer Treatments?” featuring Dr. Patrick Soon-Shiong (The Sean Spicer Show, January 19, 2026)",
  label=LABELS["ANKTIVA"],
  scope_note="Warning letter covering a TV ad and a podcast; no exhibit is attached. FDA also cites failure to submit the "
             "podcast under Form FDA 2253, which is not a claim and is not recorded. The 19:40 statement is quoted twice "
             "with different elisions and is recorded once (the longer quote). Untitled letters of September 9, 2025 and "
             "January 7, 2026 addressed similar efficacy presentations.",
  records=[
      C("There's an ability to actually create a cancer vaccine so that we can treat the tumor, and it doesn't come back.",
        "TV ad, Dr. Soon-Shiong (00:34), with an image of an Anktiva vial", ["EFF", "SEC", "ADM"],
        "Suggests Anktiva is a cancer vaccine that keeps patients cancer-free for the long term, but in the single-arm "
        "QUILT-3.032 trial the complete response rate was 62% (58% and 40% of responders lasting at least 12 and 24 months), "
        "disease-free survival cannot be interpreted without a comparator, and the PI describes an IL-15 receptor agonist, "
        "not a vaccine.", _ak_eff_q,
        cited=["CLINICAL STUDIES", "CLINICAL PHARMACOLOGY, Mechanism of Action"], ids=["Section_14", "Section_12.1"]),
      C("[Interleukin-15 (IL-15) is a molecule that] stimulates the natural killer (NK) cell and the T cell…the most "
        "important molecule that could cure cancer…nobody could figure out how to get IL-15 into your body with a single "
        "jab, and that is Anktiva.", "podcast, Dr. Soon-Shiong (13:27)", ["EFF", "SEC", "ADM"],
        "Claims Anktiva could cure cancer and works as a single jab, but the single-arm QUILT-3.032 trial could not establish "
        "disease-free survival, efficacy was shown only with BCG (the single-agent cohort stopped for futility), and "
        "Anktiva is for intravesical use only.", _ak_dfs_q,
        cited=["CLINICAL STUDIES", "DOSAGE AND ADMINISTRATION"], ids=["Section_14", "Section_2"]),
      C("ANKTIVA BioShield", "podcast on-screen (13:47), inside a glowing circular image", ["EFF"],
        "Listed among the podcast's efficacy representations that misleadingly suggest Anktiva keeps patients cancer-free "
        "or protects against cancer, which has not been demonstrated.",
        "We are not aware of data that would support the claims and representations described above.", check=False),
      C("We have now discovered and developed this drug…approved for bladder cancer, but it actually can treat all "
        "cancers…is this little vial that you inject subcutaneously that really is on the path to curing the cancer.",
        "podcast, Dr. Soon-Shiong (19:40), with on-screen “Cancer Therapeutic Vaccine (BioShield)”", ["EFF", "IND", "ADM"],
        "Claims Anktiva can treat all cancers, is injected subcutaneously and is on the path to curing cancer, but it is "
        "approved only with BCG for one form of BCG-unresponsive NMIBC, only for intravesical use, and no data show a cure.",
        _ak_use_q, cited=["DOSAGE AND ADMINISTRATION"], ids=["Section_2"]),
      C("Cancer Therapeutic Vaccine (BioShield).", "podcast on-screen (19:40)", ["EFF", "ADM"],
        "Presents Anktiva as a cancer vaccine, which is false; the PI describes it as an IL-15 receptor agonist that "
        "activates NK and T cells.", _ak_vac_q,
        cited=["CLINICAL PHARMACOLOGY, Mechanism of Action"], ids=["Section_12.1"]),
      C("We have the therapy to prevent cancer if you were exposed to radiation, and that’s Anktiva",
        "podcast, Dr. Soon-Shiong (47:03), over the “Getting Started with ANKTIVA®” brochure", ["EFF", "IND"],
        "Claims Anktiva prevents cancer after radiation exposure, an unapproved use with no supporting data; Anktiva is not "
        "a vaccine and is approved only to treat a specific bladder cancer.", _ak_vac_q,
        cited=["CLINICAL PHARMACOLOGY, Mechanism of Action"], ids=["Section_12.1"]),
      C("This thing called checkpoint inhibitors…It fails. The only thing that can rescue it is Anktiva…If you have lung "
        "cancer, you get radiation, chemotherapy, and you fail. And then you get a checkpoint inhibitor, and you fail. "
        "There’s nothing left. The only thing left is this terrible drug called docetaxel",
        "podcast, Dr. Soon-Shiong (36:04)", ["IND"],
        "Suggests Anktiva for lung cancer after checkpoint inhibitor failure, a use for which it is not approved and for "
        "which its labeling gives no adequate directions.", _ak_use_q),
      C("Think 53+ months duration of response.", "podcast on-screen (about 9:59), consumer website landing page", ["RISK"],
        _ak_pod_w, _ak_pod_q, check=False),
      C("If you have CIS and papillary, I can treat you. It’s approved.", "podcast, Dr. Soon-Shiong", ["RISK"],
        _ak_pod_w, _ak_pod_q, check=False),
      P("TV ad, vial and injection footage", ["ADM"],
        "After introducing Anktiva the TV ad shows a vial, a practitioner preparing a dose and patients being injected, "
        "implying injectable use, while the PI says Anktiva is for intravesical use only and must not be given "
        "subcutaneously, intravenously or intramuscularly.",
        "These representations from the TV ad and podcast, which erroneously suggest that Anktiva has been shown to be safe "
        "and effective for use in injectable routes of administration, are particularly alarming from a public health "
        "perspective given that the safety and efficacy of Anktiva when administered via a route other than intravesically "
        "are unknown at this time.", cited=["DOSAGE AND ADMINISTRATION"], ids=["Section_2"], check=True),
      P("TV ad, end", ["RISK"],
        "Risk information appears only after the voiceover sends viewers to immunitybio.com and the screen fades to black, "
        "with no signal that risk information follows, so the risks are minimized.",
        "The overall effect of this presentation undermines the communication of important risk information and thereby "
        "misleadingly minimizes the risks associated with the use of Anktiva."),
      O("podcast", ["RISK"],
        "The podcast makes benefit claims but includes no risk information at all, including the warning about metastatic "
        "bladder cancer with delayed cystectomy.",
        "By omitting risk information associated with Anktiva, the podcast fails to provide material information about the "
        "consequences that may result from the use of the drug and creates a misleading impression about the drug’s safety.",
        omitted=["5.1 Risk of Metastatic Bladder Cancer with Delayed Cystectomy", "6 ADVERSE REACTIONS"]),
      O("TV ad and podcast", ["IND"],
        "Neither piece says Anktiva is indicated with BCG for adults with BCG-unresponsive NMIBC with CIS with or without "
        "papillary tumors; the full indication appears only after the TV ad fades to black.",
        "By failing to disclose the full indication associated with Anktiva, the TV ad and podcast create a misleading "
        "impression about the FDA-approved indication for Anktiva.",
        omitted=["1 INDICATIONS AND USAGE"], cited=["INDICATIONS AND USAGE"], ids=["Section_1"]),
  ])

# =====================================================================================================
# 11. LUCEMYRA untitled, 2026-03-27
_lu_w = ("Cited as one of the prominent benefit representations on a homepage whose risk information sits behind a "
         "click-to-expand header with lesser prominence.")
_lu_q = "Specifically, the webpage prominently presents several representations about the uses and benefits of Lucemyra."
L(letter_id="2026-03-27_LUCEMYRA_191875", text_file="2026-03-27_LUCEMYRA_191875.txt", letter_type="untitled",
  date="2026-03-27", company="BioCorRx Pharmaceuticals Inc.", brand="LUCEMYRA", generic="lofexidine",
  material_type="consumer homepage",
  material_description="Homepage of the LUCEMYRA consumer website (lucemyra.com), not submitted under Form FDA 2253",
  label=LABELS["LUCEMYRA"],
  scope_note="Not checkable from the PI: the “only” claim needs Drugs@FDA (other approved lofexidine products), and the risk "
             "finding concerns page layout (the ISI sits behind a click-to-expand header; the exhibit shows it collapsed on "
             "pages 1 to 5 and expanded on page 6). The two quoted benefit claims are examples for the prominence finding. "
             "FDA also notes the page was not submitted under Form FDA 2253. Label pinned to the USWM setid in force on the "
             "letter date (the BioCorRx setid starts in August 2026).",
  records=[
      C("LUCEMYRA® IS THE ONLY FDA-APPROVED, NON-OPIOID MEDICINE PROVEN TO HELP WITH SYMPTOMS OF OPIOID WITHDRAWAL.",
        "homepage hero", ["SUP"],
        "The “only” claim is false because other FDA-approved lofexidine products are indicated for mitigation of opioid "
        "withdrawal symptoms.",
        "This claim misleadingly suggests that Lucemyra is \"the only FDA-approved, non-opioid medicine proven to help with "
        "symptoms of opioid withdrawal,\" when this is not the case.", check=False, other=True),
      C("Demonstrated safety profile in studies", "homepage benefit tiles", ["RISK"], _lu_w, _lu_q, check=False),
      C("Lofexidine should therefore be the preferred choice for withdrawal management in an outpatient setting, where "
        "monitoring of blood pressure and management of hypotension is more difficult", "homepage, ASAM guideline quotation",
        ["RISK"], _lu_w, _lu_q, check=False),
      P("homepage ISI header “Click to see full Important Safety Information & Prescribing Information”", ["RISK"],
        "Risk information is only in a collapsed section the viewer must click to expand, with much less prominence than the "
        "benefit claims, which minimizes the risks.",
        "The webpage is misleading because it fails to present information relating to side effects associated with the drug "
        "with a prominence and readability reasonably comparable with the presentation of information relating to the "
        "benefits of the drug."),
  ])

# =====================================================================================================
# 12. ALYMSYS untitled, 2026-03-31
L(letter_id="2026-03-31_ALYMSYS_191883", text_file="2026-03-31_ALYMSYS_191883.txt", letter_type="untitled",
  date="2026-03-31", company="Amneal Pharmaceuticals LLC", brand="ALYMSYS", generic="bevacizumab-maly",
  material_type="patient brochure", material_description="DTC patient brochure (PP-PAT-ALYMS-US-0003)",
  label=LABELS["ALYMSYS"],
  scope_note="FDA also concludes that the omissions and minimization imply Alymsys is safer or more effective than the "
             "reference product Avastin; that conclusion has no separate claim and is not recorded. The indication omission "
             "is recorded with omitted_risks naming INDICATIONS AND USAGE.",
  records=[
      O("throughout; page one; page two under “What Is ALYMSYS® (bevacizumab-maly)?”; limitation of use only on page four",
        ["IND"],
        "The indication presentations leave out the specific patient populations and the required combination chemotherapy, "
        "implying general or single-agent use across cancer types, and the limitation of use appears only on page four; the "
        "small-font indications in the ISI do not cure this.",
        "The patient brochure is misleading because it fails to provide material information regarding Alymsys’s full "
        "FDA-approved indications from the INDICATIONS AND USAGE section of the Alymsys Prescribing Information (PI).",
        omitted=["1 INDICATIONS AND USAGE"], cited=["INDICATIONS AND USAGE"],
        ids=["LINK_48a0e91b-f312-4b7b-8793-a4243b21b18a"]),
      O("page four (administration by intravenous infusion)", ["RISK"],
        "The administration page omits that bevacizumab products can cause infusion-related reactions and implies the "
        "infusion “will be administered” regardless, while the PI gives discontinuation, interruption and rate-reduction "
        "rules for such reactions.",
        "For example, page four of the patient brochure includes a presentation regarding the administration of Alymsys by "
        "intravenous infusion, but fails to disclose any material information that bevacizumab products, including Alymsys, "
        "can cause infusion-related reactions (IRR), including hypertension, hypertensive crises associated with neurologic "
        "signs and symptoms, wheezing, oxygen desaturation, Grade 3 hypersensitivity, chest pain, headaches, rigors, and "
        "diaphoresis.",
        omitted=["5.9 Infusion-Related Reactions"], cited=["DOSAGE AND ADMINISTRATION"],
        ids=["LINK_1ac300b1-ede1-4e26-9636-5af2ec1aa9c9"]),
      O("page five (“Before receiving your ALYMSYS® treatment, tell your doctor if you” list)", ["RISK"],
        "The pregnancy and breastfeeding prompts omit that bevacizumab products may cause fetal harm, that contraception and "
        "no breastfeeding are needed during treatment and for 6 months after the last dose, and the risks of ovarian failure "
        "and impaired fertility.",
        "However, these claims fail to disclose that bevacizumab products, including Alymsys, may cause fetal harm when "
        "administered to pregnant women, that females of reproductive potential should use effective contraception during "
        "treatment with Alymsys and for 6 months after the last dose, and that women should not breastfeed during treatment "
        "with Alymsys and for 6 months after the last dose because of the potential for serious adverse reactions in "
        "breastfed infants.",
        omitted=["5.10 Embryo-Fetal Toxicity", "5.11 Ovarian Failure", "8.2 Lactation",
                 "8.3 Females and Males of Reproductive Potential"]),
      O("page five (risk presentation)", ["RISK"],
        "Page five names some warnings but omits material details, such as withholding Alymsys for at least 28 days before "
        "elective surgery, and omits other serious risks such as arterial thromboembolic events; an ISI that lists only the "
        "warning headings does not cure this.",
        "By omitting risks associated with Alymsys, the patient brochure fails to provide material information about the "
        "consequences that may result from the use of the drug and creates a misleading impression about the drug’s safety.",
        omitted=["5.2 Surgery and Wound Healing Complications", "5.4 Arterial Thromboembolic Events"],
        cited=["WARNINGS AND PRECAUTIONS"], ids=["LINK_4e1684e1-bdaa-4046-ac6f-e2816f5fb48e"]),
      C("It’s likely that you will experience side effects from your ALYMSYS® treatment. This is normal, and most side "
        "effects will resolve over time.", "page five, with the most common and serious side effects", ["RISK"],
        "Suggests all patients can expect side effects to resolve, while Alymsys carries serious and sometimes fatal risks and "
        "bevacizumab was discontinued for adverse reactions in 8% to 22% of patients; the cited general reference on targeted "
        "therapy is not specific to Alymsys.",
        "This presentation misleadingly minimizes the risks associated with Alymsys by suggesting that all patients can "
        "expect that their side effects will resolve over time, when this is not the case.",
        cited=["ADVERSE REACTIONS"], ids=["LINK_9440e503-baf7-441c-991f-439bc85d32c3"]),
      P("risk presentation, pages one, five and seven", ["RISK"],
        "Risk information is not ordered by severity, lacks prominence comparable to the effectiveness information, and on "
        "pages one and seven uses complex medical terms consumers are unlikely to understand.",
        "The patient brochure further minimizes the risks associated with Alymsys by not presenting risk information in a "
        "sequence that discloses risk information in the order of severity and failing to disclose much of the information "
        "relating to warnings, precautions, and adverse reactions for Alymsys with a prominence and readability reasonably "
        "comparable with the presentation of information relating to the effectiveness of Alymsys."),
  ])

# =====================================================================================================
# 13. ADCETRIS untitled, 2026-04-08
_ad_w = ("Suggests Adcetris for T-cell lymphoma generally, but with CHP it is indicated only for adults with previously "
         "untreated sALCL or other CD30-expressing PTCL, including angioimmunoblastic T-cell lymphoma and PTCL not otherwise "
         "specified; the full indication at the bottom of the ads after the ISI does not cure this.")
_ad_q = ("These claims suggest the use of Adcetris for the general treatment of T-cell lymphoma or “certain” previously "
         "untreated CD30-expressing peripheral T-cell, but they do not specify the subtypes noted above.")
_ad_iu = dict(cited=["INDICATIONS AND USAGE"], ids=["ID_72e2935e-4679-4dd9-839d-274ec1f90f69"])
L(letter_id="2026-04-08_ADCETRIS_191932", text_file="2026-04-08_ADCETRIS_191932.txt", letter_type="untitled",
  date="2026-04-08", company="Pfizer, Inc.", brand="ADCETRIS", generic="brentuximab vedotin",
  material_type="Facebook video ads",
  material_description="Social media posts “ADCETRIS PTCL Facebook Ads Set” (PP-A1T-USA-1124), three Facebook video ads",
  label=LABELS["ADCETRIS"],
  scope_note="The exhibit shows the video ads as frames without a text layer (OCR only).",
  records=[
      C("Recently diagnosed with T-cell lymphoma?", "Video ad 1", ["IND"], _ad_w, _ad_q, **_ad_iu),
      C("ADCETRIS plus CHP is an FDA-approved option for adults with certain CD30-expressing T-cell lymphomas", "Video ad 1",
        ["IND"], _ad_w, _ad_q, **_ad_iu),
      C("ADCETRIS plus CHP (cyclophosphamide, doxorubicin, and prednisone) is approved for adults with certain previously "
        "untreated CD30-expressing peripheral T-cell lymphomas.", "Video ads 1-3", ["IND"], _ad_w, _ad_q, **_ad_iu),
      C("Making a treatment decision for T-cell lymphoma?", "Video ad 2", ["IND"], _ad_w, _ad_q, **_ad_iu),
      C("A new T-cell lymphoma diagnosis brings many questions.", "Video ad 3", ["IND"], _ad_w, _ad_q, **_ad_iu),
      O("Video ads 1-3", ["RISK"],
        "The ads omit the contraindication against use with bleomycin because of pulmonary toxicity.",
        "The Facebook ads are misleading because they include claims and presentations about the use and benefits of "
        "Adcetris but omits material risk information pertaining to the contraindication.",
        omitted=["4 CONTRAINDICATIONS"], cited=["CONTRAINDICATIONS"], ids=["ID_28FC7118-1026-8C04-D07B-F1CE6F3A457C"]),
      O("Video ads 1-3", ["RISK"],
        "The ads omit that serious and opportunistic infections, Stevens-Johnson syndrome and toxic epidermal necrolysis, and "
        "hyperglycemia can be fatal.",
        "Additionally, the Facebook ads are misleading because they omit material risk information pertaining to fatal "
        "outcomes from the warning and precautions for serious infections and opportunistic infections, serious dermatologic "
        "reactions, and hyperglycemia associated with Adcetris.",
        omitted=["5.4 Serious Infections and Opportunistic Infections", "5.11 Serious Dermatologic Reactions",
                 "5.13 Hyperglycemia"],
        cited=["WARNINGS AND PRECAUTIONS"],
        ids=["ID_6f93d8dc-59c1-2a1a-9522-c32c6a1c74cd", "ID_5a96e873-7ea3-9ea7-31f6-ca935ac778be",
             "ID_5ded2188-4e04-643a-e4a3-73e21cca3e25"]),
  ])

# =====================================================================================================
# 14. NIKTIMVO untitled, 2026-04-22
_nk_cs = dict(cited=["CLINICAL STUDIES"], ids=["LINK_03ace978-f161-47bd-87a1-0558f1b13c16"])
_nk_cr_w = ("Suggests complete responses, but per the PI no patient had a complete response and all 59 responders had only a "
            "partial response; the nearby definitions of complete and partial response do not cure this.")
_nk_cr_q = ("These claims misleadingly overstate the efficacy of Niktimvo by suggesting that Niktimvo has demonstrated complete "
            "responses in patients with chronic graft-versus-host disease (cGVHD), when this is not the case.")
_nk_fl_w = ("“Fast” overstates onset because the median time to first response was 1.5 months (range 0.9 to 5.1 months), and "
            "“lasting” overstates durability because the median duration of response was 1.9 months.")
_nk_fl_q = "These claims and presentations suggest that Niktimvo provides greater benefits to patients with cGVHD than has been demonstrated."
_nk_org_q = ("Overall, this presentation misrepresents the efficacy of Niktimvo because it creates a misleading impression of "
             "the treatment benefit of Niktimvo across organ systems.")
_nk_sym_w = ("Defining “symptom improvement” as a reduction in chronic GVHD symptoms suggests fewer symptoms in 44 of 79 "
             "patients, but the PI reports only exploratory analyses of patient-reported symptom bother on the modified Lee "
             "Symptom Scale, which does not count symptoms.")
_nk_sym_q = ("Thus, it is misleading to suggest Niktimvo demonstrated “symptom improvement” by way of an overall reduction in "
             "chronic GVHD symptoms.")
L(letter_id="2026-04-22_NIKTIMVO_192125", text_file="2026-04-22_NIKTIMVO_192125.txt", letter_type="untitled",
  date="2026-04-22", company="Incyte Corporation", brand="NIKTIMVO", generic="axatilimab-csfr", material_type="DTC webpages",
  material_description="Landing page and “Niktimvo may offer fast and lasting responses” (“Responses”) webpage of the DTC "
                       "website (MAT-AXA-00050)",
  label=LABELS["NIKTIMVO"],
  scope_note="Exhibit reused from the existing download (exhibit-1.pdf with its cached OCR). The “Niktimvo provided lasting "
             "responses” heading and its 60% sub-bullet are recorded as two claims, as FDA quotes the sub-bullet on its own.",
  records=[
      C("Most people achieved a response with Niktimvo", "“Responses” webpage", ["EFF", "QNT"], _nk_cr_w, _nk_cr_q, **_nk_cs),
      C("75% of people (59 out of 79) experienced a response", "“Responses” webpage", ["QNT", "EFF"], _nk_cr_w, _nk_cr_q, **_nk_cs),
      C("Niktimvo may offer fast and lasting responses", "landing page, small font under “See how Niktimvo may help”", ["EFF"],
        _nk_fl_w, _nk_fl_q, **_nk_cs),
      C("In a study of people experiencing chronic GVHD symptoms after taking at least 2 therapies, Niktimvo™ "
        "(axatilimab-csfr) delivered fast and lasting responses", "“Responses” webpage", ["EFF"], _nk_fl_w, _nk_fl_q, **_nk_cs),
      C("Niktimvo provided lasting responses", "“Responses” webpage, next to a flipping calendar image", ["EFF"],
        "Suggests a long-term benefit, but the median duration of response was 1.9 months.",
        "Second, the claims and presentations regarding “lasting responses” misleadingly suggest that Niktimvo provides a "
        "long-term benefit or capacity to continue indefinitely.", **_nk_cs),
      C("More than half (60%) of the people who showed a response to Niktimvo continued to respond for at least 1 year",
        "“Responses” webpage, under “Niktimvo provided lasting responses”", ["QNT", "EFF"],
        "Uses an alternate durability measure (no death or new systemic therapy for 12 months) that leaves out progression, "
        "conflating it with the median duration of response of 1.9 months.",
        "Thus, in direct conjunction with claims regarding the median duration of response and in the context of the multiple "
        "“response” claims on the webpage, this additional measure of durability data misleadingly undermines consumers "
        "ability to interpret the efficacy of Niktimvo and conflates the measures of response.", **_nk_cs),
      C("Niktimvo may provide fast and lasting responses across a range of affected organs",
        "“Responses” webpage, next to a clock image and a body diagram with organ response rates", ["EFF", "QNT"],
        "Repeats the fast and lasting overstatement and, with organ-by-organ response rates, misrepresents efficacy because "
        "overall response was assessed cumulatively across all organs and the organ rates ignore progression elsewhere.",
        _nk_org_q, **_nk_cs),
      C("People achieved responses in multiple affected organs", "“Responses” webpage, with a body diagram of organ response rates",
        ["EFF", "QNT"],
        "Organ-specific response rates imply benefit in individual organs even where no overall response was achieved; the PI "
        "bases efficacy on overall response across all organs.", _nk_org_q, **_nk_cs),
      C("Niktimvo offered symptom improvement", "“Responses” webpage", ["QOL", "EFF"], _nk_sym_w, _nk_sym_q, **_nk_cs),
      C("44 out of 79 people who received Niktimvo (56%) reported improvement in the specific chronic GVHD symptoms assessed "
        "in the study.", "“Responses” webpage", ["QOL", "EFF"], _nk_sym_w, _nk_sym_q, **_nk_cs),
      C("Symptom improvement was defined as a reduction in chronic GVHD symptoms compared to the start of the study.",
        "“Responses” webpage", ["QOL", "EFF"], _nk_sym_w, _nk_sym_q, **_nk_cs),
  ])

# =====================================================================================================
# 15. AMVUTTRA untitled, 2026-04-23
_am_w = ("Rests on the 3½-year all-cause mortality analysis that adds a 6-month open-label extension after all placebo patients "
         "switched to Amvuttra, so no concurrent control remained and the result cannot show a definitive mortality benefit; "
         "the caution statement does not cure this.")
_am_q1 = ("The totality of the claims and presentations above creates a misleading impression that treatment with Amvuttra has "
          "shown a definitive and quantified benefit, with specific established levels of efficacy, on mortality over 3½ "
          "years, when this is not the case.")
_am_q2 = ("For these reasons, the open-label extension portion of the HELIOS-B study was inadequately designed to support "
          "conclusory representations about the impact of Amvuttra on all-cause mortality over 3½ years such as those in the "
          "claims and presentations above.")
_am = dict(check=False, other=True)
L(letter_id="2026-04-23_AMVUTTRA_192265", text_file="2026-04-23_AMVUTTRA_192265.txt", letter_type="untitled",
  date="2026-04-23", company="Alnylam Pharmaceuticals, Inc.", brand="AMVUTTRA", generic="vutrisiran",
  material_type="consumer webpage",
  material_description="“ATTR-CM” webpage (AMVUSA-01405) of the AMVUTTRA consumer website, with “Everyone in the study” "
                       "and “A group in the study” tabs",
  label=LABELS["AMVUTTRA"],
  scope_note="Not checkable from the PI: FDA relies on the design of the HELIOS-B open-label extension (placebo patients "
             "switched after 36 months), which the pinned PI does not describe; the PI reports all-cause mortality only for "
             "the double-blind period (HR 0.69 overall, 0.71 monotherapy). Descriptive lines quoted by FDA (the analysis "
             "description, “Survival was estimated in a separate analysis at 3½ years.” and the “Most deaths were "
             "heart-related” footnote) are not recorded as claims.",
  records=[
      C("Proven to help people with ATTR-CM live longer", "page headline", ["EFF", "SEC"], _am_w, _am_q1, **_am),
      C("People lived longer with continued treatment", "center of page", ["EFF", "SEC"], _am_w, _am_q1, **_am),
      C("The risk of death was lower over 3½ years with AMVUTTRA.", "“Everyone in the study” and “A group in the study” tabs",
        ["EFF", "SEC"], _am_w, _am_q1, **_am),
      C("36% Lower Risk compared to placebo", "“Everyone in the study” tab graphic", ["QNT", "SEC"], _am_w, _am_q2, **_am),
      C("80% Survival Rate for people taking AMVUTTRA at 3½ years compared to 72% for people taking placebo",
        "“Everyone in the study” tab graphic", ["QNT", "SEC"], _am_w, _am_q2, **_am),
      C("35% Lower Risk compared to placebo", "“A group in the study” tab graphic (monotherapy population)", ["QNT", "SEC"],
        _am_w, _am_q2, **_am),
      C("76% Survival Rate for people taking AMVUTTRA at 3½ years compared to 67% for people taking placebo",
        "“A group in the study” tab graphic (monotherapy population)", ["QNT", "SEC"], _am_w, _am_q2, **_am),
  ])

# =====================================================================================================
# 16. NUBEQA untitled, 2026-04-28
L(letter_id="2026-04-28_NUBEQA_192241", text_file="2026-04-28_NUBEQA_192241.txt", letter_type="untitled", date="2026-04-28",
  company="Bayer HealthCare Pharmaceuticals, Inc.", brand="NUBEQA", generic="darolutamide",
  material_type="YouTube video + Spanish TV ad",
  material_description="DTC YouTube video (PP-NUB-US-4393-1) and its Spanish language broadcast advertisement (PP-NUB-US-4601-1)",
  label=LABELS["NUBEQA"],
  scope_note="Video and TV ad with no exhibit attached.",
  records=[
      O("AVO (0:29) and major statement", ["RISK"],
        "The ads say only that Nubeqa may cause serious side effects including heart disease and seizure, leaving out that "
        "ischemic heart disease has led to death and that patients should avoid activities where a sudden loss of "
        "consciousness could cause serious harm.",
        "By omitting this important risk information, the video and TV ad fail to provide material information about the "
        "consequences that may result from the use of Nubeqa and create a misleading impression about the drug’s safety.",
        omitted=["5.1 Ischemic Heart Disease", "5.2 Seizure"],
        cited=["Patient Information (PPI), What are the possible side effects of NUBEQA?"], ids=["PI"]),
      P("major statement", ["MS"],
        "Parts of the major statement have audio without verbatim matching text, so it is not presented in dual modality.",
        "Therefore, the video and TV ad are misleading because they fail to present the major statement concurrently using "
        "both audio and text (dual modality)."),
      P("major statement", ["MS"],
        "Vibrant colors, constant motion, frame transitions, camera movements and frequent scene changes during the major "
        "statement interfere with comprehension of the risks.",
        "Furthermore, the video and TV ad are misleading because the attention-grabbing visuals (e.g., vibrant colors, "
        "constant motion within the scenes, frame transitions and camera movements) and frequent scene changes during the "
        "presentation of the major statement interfere with comprehension of the major statement."),
  ])

# =====================================================================================================
# 17. BRUKINSA untitled, 2026-05-12
_bk_q_w = ("With a worried woman who crosses a narrow bridge and ends smiling on a mountaintop, the clarity claims suggest "
           "Brukinsa improves emotional and physical functioning, but the SEQUOIA and ALPINE quality of life data were "
           "open-label, not tested against a prespecified hypothesis and not controlled for multiplicity, so they are only "
           "descriptive.")
_bk_q_q = ("The totality of these claims and presentations misleadingly suggests that Brukinsa will allow patients to “see "
           "their futures clearly” by leaving treatment considerations or concerns aside and impacting their health-related "
           "quality of life, such as improving emotional functioning (i.e., no longer being worried or nervous) and physical "
           "functioning (i.e., having greater ability to do activities of their choosing), when this has not been demonstrated.")
_bk_s_w = ("Together with on-screen worries about cardiac complications and the cardiovascular comparisons, suggests "
           "Brukinsa has a superior safety profile and may be the best CLL treatment, but ALPINE was not powered to show a "
           "clinically meaningful difference in atrial fibrillation or flutter versus ibrutinib.")
_bk_s_q = ("Thus, the overall impression that Brukinsa has a lower risk of cardiovascular events, particularly atrial "
           "fibrillation relative to ibrutinib, is misleading.")
_bk = dict(check=False, other=True)
L(letter_id="2026-05-12_BRUKINSA_192467", text_file="2026-05-12_BRUKINSA_192467.txt", letter_type="untitled",
  date="2026-05-12", company="BeOne Medicines USA, Inc.", brand="BRUKINSA", generic="zanubrutinib", material_type="TV ad",
  material_description="DTC broadcast advertisement (0525-BRU-PRC-138)", label=LABELS["BRUKINSA_v22"],
  scope_note="TV ad with no exhibit attached. The quality of life and comparative safety findings rely on PRO and ALPINE "
             "design facts that are not in the PI, and on the ad's imagery.",
  records=[
      C("There’s a lot to consider when finding the best CLL [chronic lymphocytic leukemia] treatment for you. Brukinsa "
        "brings clarity to your path ahead.", "voiceover, opening", ["QOL", "SEC"], _bk_q_w, _bk_q_q, **_bk),
      C("See your future clearly again", "voiceover, final scene", ["QOL", "SEC"], _bk_q_w, _bk_q_q, **_bk),
      C("CLEARLY BRUKINSA.", "SUPER, final scene", ["QOL", "SEC"], _bk_q_w, _bk_q_q, **_bk),
      C("the only BTKi [Bruton’s tyrosine kinase inhibitor] proven superior to both another BTKi and to chemotherapy",
        "voiceover", ["SUP"], _bk_s_w, _bk_s_q, **_bk),
      C("And Brukinsa had low rates of cardiovascular events including afib", "voiceover", ["SUP", "SEC"], _bk_s_w, _bk_s_q, **_bk),
      C("Cardiovascular side effects ~2 years: 10% BRUKINSA vs 6% BR [bendamustine + rituximab] (grade 1-2); 21% BRUKINSA "
        "vs 30% ibrutinib (overall). Rate of atrial fibrillation (all grades): 3% BRUKINSA and BR (~2 years) 7% BRUKINSA vs "
        "17% ibrutinib (42.5 months).", "SUPER", ["SUP", "QNT", "SEC"], _bk_s_w, _bk_s_q, **_bk),
      C("might do better with Brukinsa", "closing presentation", ["SUP"], _bk_s_w, _bk_s_q, **_bk),
      P("major statement", ["MS"],
        "Parts of the major statement have audio without verbatim matching text and SUPERs with text that is not in the "
        "audio, so it is not presented in dual modality.",
        "Therefore, the TV ad is misleading because it fails to present the major statement concurrently using both audio "
        "and text (dual modality)."),
      P("major statement", ["MS"],
        "The major statement plays at the emotional peak (crossing the bridge, a high-five, browsing a gift shop, posing for "
        "a photo), and these visuals interfere with comprehension of the risks.",
        "Therefore, the TV ad is misleading because these compelling and attention-grabbing visuals during the presentation "
        "of the major statement interfere with comprehension of the major statement."),
  ])

# =====================================================================================================
# 18. SUCRAID untitled, 2026-05-26 (page 1 of the letter has no text layer)
_su_w = ("Implies that because its symptoms overlap with congenital sucrase-isomaltase deficiency, Sucraid can treat "
         "irritable bowel syndrome, and that it treats all contributing factors of CSID, while it is indicated only for "
         "sucrase deficiency, which is part of CSID, in patients 5 months of age and older; the small-font indication at the "
         "bottom of the email does not cure this.")
_su_q = "These claims and presentations create a misleading impression about the indication for Sucraid."
_su_iu = dict(cited=["INDICATIONS AND USAGE"], ids=["indicationsUsage"])
L(letter_id="2026-05-26_SUCRAID_192843", text_file="2026-05-26_SUCRAID_192843.txt", letter_type="untitled",
  date="2026-05-26", company="QOL Medical, LLC", brand="SUCRAID", generic="sacrosidase", material_type="emails",
  material_description="Pediatric Try Sucraid Email (SUC25.1057 Rev.0725) and Adult Try Sucraid Email (SUC25.1058 Rev.0725)",
  label=LABELS["SUCRAID"], ocr_pages=[0],
  scope_note="Page 1 of the letter PDF has no text layer, so the claims and indication text quoted there were verified "
             "against an OCR of that page and checked visually. “Try Sucraid®” is listed but makes no claim and is not "
             "recorded. Old-format label with WARNINGS and PRECAUTIONS sections.",
  records=[
      C("Do you have patients suffering with unresolved IBS-like symptoms, including gas, bloating, diarrhea, and/or nausea?",
        "emails", ["IND"], _su_w, _su_q, **_su_iu),
      C("Could it be CSID?", "emails", ["IND"], _su_w, _su_q, **_su_iu),
      C("Learn more about the only FDA-approved enzyme replacement therapy for the treatment of CSID", "emails", ["IND"],
        _su_w, _su_q, **_su_iu),
      O("emails", ["RISK"],
        "The emails omit the warning on severe hypersensitivity reactions (Sucraid contains papain) and the precautions on "
        "increased blood glucose in patients with diabetes and on dietary starch restriction.",
        "The emails omit material facts regarding the risks associated with Sucraid.",
        omitted=["WARNINGS, Severe Hypersensitivity Reactions",
                 "PRECAUTIONS, Increased Blood Glucose Concentration in Patients with Diabetes Mellitus",
                 "PRECAUTIONS, Dietary Starch Restriction"],
        cited=["WARNINGS", "PRECAUTIONS"], ids=["warnings", "precautions"]),
      P("risk information order in the emails", ["RISK"],
        "Adverse reaction information comes before the precaution on blood glucose in patients with diabetes, so risks are not "
        "in order of severity and later risks look less serious.",
        "Furthermore, the presentation of risk information in the emails do not appear in a sequence that discloses risk "
        "information in order of severity, and thus misleadingly minimizes the risks associated with Sucraid."),
  ])

# =====================================================================================================
# 19. PHOTOFRIN untitled, 2026-06-22
_ph_moa_w = ("Claims photodynamic therapy with Photofrin is proven to boost anti-tumor immunity, but the cited review covers "
             "PDT generally and in animal models, not Photofrin, and the PI's mechanism of action only says tumor death also "
             "occurs, which does not support the claim.")
_ph_moa_q = "Therefore, these conclusory claims and presentations (i.e., “proven”) are misleading."
_ph_moa = dict(cited=["CLINICAL PHARMACOLOGY, Mechanism of Action"], ids=["L10338b62-0b79-4f57-8e9b-f3aa99d93b23"])
_ph_ci = "id_link_741fb4c5-ba47-0b79-e053-2991aa0a0df8"
L(letter_id="2026-06-22_PHOTOFRIN_193307", text_file="2026-06-22_PHOTOFRIN_193307.txt", letter_type="untitled",
  date="2026-06-22", company="Pinnacle Biologics, Inc.", brand="PHOTOFRIN", generic="porfimer sodium",
  material_type="MOA videos",
  material_description="“Esophageal Cancer_MOA Video” (US/PHO/PM/0094) and “NSCLC_MOA Video” (US/PHO/PM/0095)",
  label=LABELS["PHOTOFRIN"],
  scope_note="The two exhibits are PDF renderings of the two videos with a text layer. The indication omission is recorded "
             "with omitted_risks naming INDICATIONS AND USAGE.",
  records=[
      O("beginning of both videos; indications shown at the end in small font for about five seconds", ["IND"],
        "The videos introduce Photofrin for esophageal cancer, high-grade dysplasia in Barrett's esophagus and endobronchial "
        "NSCLC without the specific patient populations and limitations in the indications, and the full indications shown "
        "briefly at the end compete with the risk information.",
        "By failing to adequately disclose the full indications associated with Photofrin, the videos create a misleading "
        "impression about the drug’s FDA-approved indications.",
        omitted=["1 INDICATIONS AND USAGE"], cited=["INDICATIONS AND USAGE"],
        ids=["id_link_7408235b-917a-ba5d-e053-2a91aa0a7656"]),
      O("both videos", ["RISK"],
        "The videos omit the contraindications for patients with porphyria and for tumors eroding into a major blood vessel.",
        "The videos are misleading because they include numerous claims and presentations about the use and benefits of "
        "Photofrin but omit material information pertaining to the serious risks associated with Photofrin.",
        omitted=["4 CONTRAINDICATIONS"], cited=["CONTRAINDICATIONS"], ids=[_ph_ci]),
      C("selectively destroys the cancer cells with … a diameter of up to 1.2cm", "EC video VO (2:32)", ["RISK"],
        "Suggests esophageal tumors with ulcers larger than 1 cm can be treated safely, but the contraindications say PDT is "
        "not suitable for patients with esophageal ulcers larger than 1 cm in diameter.",
        "In addition, the EC video minimizes the risks pertaining to the contraindications by suggesting that patients with "
        "esophageal ulcers of greater than 1 cm in diameter can be safely treated with Photofrin with PDT when this is not "
        "the case (i.e., VO (2:32) (in pertinent part): “… selectively destroys the cancer cells with … a diameter of up to "
        "1.2cm”).", cited=["CONTRAINDICATIONS"], ids=[_ph_ci]),
      O("end of both videos (warnings and precautions)", ["RISK"],
        "The closing risk presentation omits that perforation and massive hemoptysis can be fatal, that all patients will be "
        "photosensitive (some for 90 days or more), airway obstruction and respiratory distress, and embryo-fetal toxicity "
        "with contraception for 5 months.",
        "Furthermore, the videos are misleading because they omit material risk information pertaining to the warnings and "
        "precautions associated with Photofrin.",
        omitted=["5.1 Gastroesophageal Fistula and Perforation", "5.2 Pulmonary and Gastroesophageal Hemorrhage",
                 "5.4 Photosensitivity", "5.8 Airway Obstruction and Respiratory Distress", "5.12 Embryo-Fetal Toxicity"],
        cited=["WARNINGS AND PRECAUTIONS"],
        ids=["L2481f0e1-4859-4471-8795-d4e6799a88b5", "L8be829d7-9614-4b36-8060-df6dd59ff1d4",
             "L27cd1da5-73f1-4a26-9214-4ede48fe3ec6", "Lc22693bb-ec32-4665-badb-89c3b7f16341",
             "L335f05e3-3504-4abd-9c03-3cd2fa322dc8"]),
      P("risk presentation (about 0:56 and the last five seconds)", ["RISK"],
        "Serious risks appear as small static text for about five seconds at the end with no signal, after about ten seconds "
        "of risk information at 0:56, while benefits get large animated graphics.",
        "These videos are also misleading because they fail to present information relating to the serious risks and side "
        "effects associated with Photofrin with a prominence and readability reasonably comparable with the presentation of "
        "information relating to the benefits of the drug."),
      C("Following photodynamic therapy. Debridement may be performed if residual tumor remains",
        "NSCLC video voiceover (3:34 to 3:36)", ["RISK", "ADM"],
        "Suggests debridement is optional for endobronchial tumors, but the PI calls the debridement bronchoscopy mandatory "
        "and says debridement 2 to 3 days after each light treatment is important to prevent obstruction.",
        "Additionally, the NSCLC video misleadingly minimizes the risks associated with Photofrin by suggesting that "
        "debridement is optional when treating endobronchial tumors, when this is not the case.",
        cited=["WARNINGS AND PRECAUTIONS", "DOSAGE AND ADMINISTRATION, Photoactivation"],
        ids=["Lc22693bb-ec32-4665-badb-89c3b7f16341", "L1b241d32-40b9-4a8b-80ef-5d752b3e6782"]),
      C("Photodynamic therapy is proven to boost anti-tumor immunity and improves tumor cell immunogenicity, essentially "
        "training the body to attack the invading cancer.", "VO (3:07)", ["EFF", "ADM"], _ph_moa_w, _ph_moa_q, **_ph_moa),
      C("Systemic Neutrophilia, Acute Phase Reactants, Inflammatory Cytokines, T- Cells", "SUPER (3:14), footnoted to a 2017 review",
        ["EFF", "ADM"], _ph_moa_w, _ph_moa_q, **_ph_moa),
      C("The energy transfer generates reactive singlet oxygen which selectively destroys the cancer cells with … a diameter "
        "of up to 1.2cm.", "NSCLC video VO (2:31)", ["EFF", "QNT"],
        "Implies a definitive, quantified benefit of selectively destroying tumors up to 1.2 cm in NSCLC, with no reference "
        "cited and no supporting data known to FDA.",
        "This claim creates a misleading impression that treatment with Photofrin in NSCLC has shown a definitive and "
        "quantified benefit in selectively destroying cancer cells with up to a diameter of 1.2cm when this has not been "
        "demonstrated."),
  ])

# =====================================================================================================
# 20. VYEPTI untitled, 2026-06-24
_vp_a_w = ("Based on post hoc analyses of PROMISE-1 and PROMISE-2 without control of the type 1 error rate, so the 100% "
           "migraine-free results are exploratory and may be due to chance; the less prominent post hoc footnote does not cure this.")
_vp_a_q = ("These claims and presentations create the misleading impression that patients treated with Vyepti will be 100% "
           "migraine-free for a month or more, when this has not been demonstrated.")
_vp_a_q2 = ("However, because these analyses were conducted post hoc and there was no prespecified statistical procedure "
            "controlling for type 1 error rate (false positive rate), it is not possible to ascertain whether the findings "
            "were attributable to treatment with Vyepti, or merely due to chance.")
_vp_b_w = ("Patient-reported outcomes from PREVAIL, an open-label single-arm trial with no alpha allocated to them, so the "
           "results are exploratory and cannot be attributed to the drug; HIT-6, MIDAS and PGIC also have validity or recall "
           "bias limits.")
_vp_b_q = ("These claims and presentations create a misleading impression that Vyepti has demonstrated a benefit on patient "
           "reported outcomes (PROs), such as long-term improvement in migraine severity, migraine-associated disability, and "
           "Health Related Quality of Life (HRQoL), when this is not the case.")
_vp_c_w = ("From REVIEW, an observational single-arm study that enrolled only patients who had completed at least two "
           "infusion cycles (favorable selection bias), with endpoints (satisfaction, good days, brain fog) that lack "
           "standard definitions and validity evidence and rely on long recall.")
_vp_c_q = ("Therefore, due to these limitations to the REVIEW study, conclusory claims regarding PROs such as patient "
           "satisfaction with daily living, increased number of “good days,” and improved “brain fog” are not supported and "
           "are misleading.")
_vp = dict(check=False, other=True)
_vp_e = "“Efficacy and 2-year patient outcomes” webpage"
_vp_r = "“Real VYEPTI experience” webpage"
L(letter_id="2026-06-24_VYEPTI_193472", text_file="2026-06-24_VYEPTI_193472.txt", letter_type="untitled",
  date="2026-06-24", company="Lundbeck Seattle Biopharmaceuticals, Inc.", brand="VYEPTI", generic="eptinezumab-jjmr",
  material_type="HCP webpages",
  material_description="“Efficacy and 2-year patient outcomes” and “Real VYEPTI experience” webpages of the VYEPTI HCP "
                       "branded website (EPT-B-101196v4)",
  label=LABELS["VYEPTI"],
  scope_note="Not checkable from the PI: every finding rests on study design facts outside the PI (post hoc PROMISE "
             "analyses, the open-label single-arm PREVAIL trial and the observational REVIEW study). Record 1 spans a page "
             "break in the letter text.",
  records=[
      C("During a 6-month chronic migraine pivotal study, 40% of patients treated with VYEPTI 300 mg were 100% migraine free "
        "for a month or more vs 22% with placebo", _vp_e + ", with a large 100% graphic", ["SEC", "EFF", "QNT"],
        _vp_a_w, _vp_a_q, **_vp),
      C("Give your patients the chance for 100% migraine freedom for a month or more", _vp_e, ["SEC", "EFF"], _vp_a_w,
        _vp_a_q, **_vp),
      C("During the same period, 35% of patients treated with VYPETI 100 mg were 100% migraine free for a month or more vs "
        "22% with placebo.", _vp_e, ["SEC", "EFF", "QNT"], _vp_a_w, _vp_a_q2, **_vp),
      C("Reduce the impact of migraine for your patients", _vp_e, ["QOL", "SEC"], _vp_b_w, _vp_b_q, **_vp),
      C("Meaningful improvement in migraine severity", _vp_e, ["QOL", "SEC"], _vp_b_w, _vp_b_q, **_vp),
      C("Patients on VYEPTI 300 mg experienced SUSTAINED REDUCTION in average headache pain severity over 2 years",
        _vp_e + ", with a MIDAS pain severity graph", ["QOL", "SEC"], _vp_b_w, _vp_b_q, **_vp),
      C(">70% of patients on VYEPTI 300 mg reported their migraine symptoms were MUCH IMPROVED or VERY MUCH IMPROVED through "
        "2 years", _vp_e + ", with a PGIC graph", ["QOL", "SEC"], _vp_b_w, _vp_b_q, **_vp),
      C("Increase potential for patient productivity and engagement in everyday life", _vp_e, ["QOL", "SEC"], _vp_b_w,
        _vp_b_q, **_vp),
      C(">60% of patients on VYEPTI 300 mg reported IMPROVEMENT IN MIGRAINE-ASSOCIATED DISABILITY through 2 years",
        _vp_e + ", with a MIDAS score graph", ["QOL", "SEC"], _vp_b_w, _vp_b_q, **_vp),
      C("Patients saw improvement in disability from first dose through 2 years, which resulted in more engagement at home, "
        "work, and in their social life", _vp_e, ["QOL", "SEC"], _vp_b_w, _vp_b_q, **_vp),
      C("~70% of patients reported increased satisfaction with their ability TO PLAN, BE PRODUCTIVE, AND PARTICIPATE in "
        "their daily lives", _vp_r, ["QOL", "SEC"], _vp_c_w, _vp_c_q, **_vp),
      C("After starting VYEPTI, patients reported >2x THE AMOUNT OF MONTHLY GOOD DAYS", _vp_r, ["QOL", "SEC"], _vp_c_w,
        _vp_c_q, **_vp),
      C("Of the 74 patients who stated they experience brain fog, 86% REPORTED IMPROVEMENT IN BRAIN FOG", _vp_r,
        ["QOL", "SEC"], _vp_c_w, _vp_c_q, **_vp),
  ])

# =====================================================================================================
# 21. TOBI PODHALER untitled, 2026-07-13
_tb_w = ("Suggests the TOBI Podhaler can be used anywhere without concern, but the Instructions for Use require detailed "
         "steps with adequate light and stable conditions (checking each capsule is empty, four capsules per dose, keeping "
         "capsules dry), and incomplete emptying or moisture can lead to a suboptimal dose.")
_tb_q = ("These claims create the misleading impression that patients can perform the administration process for TOBI "
         "Podhaler anywhere, such as “in the car” or “while running out of the door on the way to school,” without concern.")
_tb = dict(cited=["Instructions for Use", "Instructions for Use, How should I store TOBI Podhaler?"],
           ids=["ID_dd8bcd79-5001-439b-8210-7b8fb1befa27"])
L(letter_id="2026-07-13_TOBI-PODHALER_193722", text_file="2026-07-13_TOBI-PODHALER_193722.txt", letter_type="untitled",
  date="2026-07-13", company="Viatris Specialty LLC", brand="TOBI PODHALER", generic="tobramycin inhalation powder",
  material_type="online video (patient)",
  material_description="DTC patient testimonial video “Jax's Experience with the TOBI PODHALER” (TOBI-2022-0131)",
  label=LABELS["TOBI PODHALER"],
  scope_note="Online video with no exhibit attached.",
  records=[
      C("The one thing I love about the TOBI Podhaler is when I am running late, I can do it on the way to school in the car.",
        "Jax (patient) voiceover", ["ADM"], _tb_w, _tb_q, **_tb),
      C("My favorite things about the TOBI Podhaler are how portable it is, how quick it is to use, and how you can use it "
        "anywhere.", "Misty (parent) voiceover", ["ADM"], _tb_w, _tb_q, **_tb),
      C("We have used it on vacation, in the car, and while running out of the door on the way to school.",
        "Misty (parent) voiceover", ["ADM"], _tb_w, _tb_q, **_tb),
  ])

# =====================================================================================================
# 22. BEYFORTUS untitled, 2026-07-15
_bf_w = ("Suggests Beyfortus for general prevention of RSV disease, upper and lower respiratory tract, while it is indicated "
         "only for prevention of RSV lower respiratory tract disease; the full indication and RSV-LRTI claims further down do "
         "not cure this.")
_bf_q = ("Specifically, they suggest the use of Beyfortus for the general prevention of Respiratory Syncytial Virus (RSV), "
         "including both upper and lower respiratory tract disease, when this is not the case.")
_bf = dict(cited=["INDICATIONS AND USAGE"], ids=["S1"])
L(letter_id="2026-07-15_BEYFORTUS_193721", text_file="2026-07-15_BEYFORTUS_193721.txt", letter_type="untitled",
  date="2026-07-15", company="Sanofi Vaccines US Inc.", brand="BEYFORTUS", generic="nirsevimab-alip",
  material_type="professional emails",
  material_description="Professional emails (MAT-US2514195-1 and MAT-US-2514837-1)",
  label=LABELS["BEYFORTUS"],
  scope_note="Two emails supplied as two PDFs; the first has no text layer (OCR only).",
  records=[
      C("HELP PREVENT RSV DISEASE IN INFANTS WITH BEYFORTUS® AND SEE HOW YOU CAN AFFECT POPULATION HEALTH", "emails",
        ["IND"], _bf_w, _bf_q, **_bf),
      C("As you may know, immunizing infants to help protect against the risk of RSV disease remains important through the "
        "entirety of the RSV season.", "emails", ["IND"], _bf_w, _bf_q, **_bf),
      C("Beyfortus is a monoclonal antibody that helps prevent RSV disease starting from Day 1 after injection.", "emails",
        ["IND"], _bf_w, _bf_q, **_bf),
      C("Your efforts in immunizing infants against RSV disease can impact the population health burden in your community.",
        "emails", ["IND"], _bf_w, _bf_q, **_bf),
  ])

# =====================================================================================================
# 23. FILSPARI untitled, 2026-07-28
_fi_w = ("Suggests Filspari preserves kidney function or protects the kidneys, but it is indicated to slow kidney function "
         "decline, and in the trial eGFR still fell (slope -3.0 versus -4.2 mL/min/1.73 m2 per year with irbesartan).")
_fi_q = ("Therefore, claims suggesting that treatment with Filspari will result in kidney preservation, kidney function "
         "preservation, or nephroprotection are misleading.")
_fi = dict(cited=["INDICATIONS AND USAGE", "CLINICAL STUDIES"], ids=["Section_1.1", "Section_14.1"])
_fi_cr_w = ("Complete remission of proteinuria was an exploratory endpoint with no alpha allocated, so the threefold result "
            "may be due to chance and cannot support a “proven” claim; the exploratory-analysis disclaimer does not cure this.")
_fi_cr_q = ("Therefore, these exploratory data do not support conclusory claims that Filspari is proven to drive complete "
            "remission of proteinuria.")
_fi_box = "L79f88e3d-3149-415c-a12b-11d45c39a53c"
L(letter_id="2026-07-28_FILSPARI_194718", text_file="2026-07-28_FILSPARI_194718.txt", letter_type="untitled",
  date="2026-07-28", company="Travere Therapeutics, Inc.", brand="FILSPARI", generic="sparsentan",
  material_type="professional visual aid", material_description="Professional visual aid (05/2026 SPA0981 v2)",
  label=LABELS["FILSPARI"],
  scope_note="The complete remission claims rely on an exploratory endpoint that the PI does not report, so they need an "
             "outside reference.",
  records=[
      C("A STRONGER FOUNDATION FOR KIDNEY PRESERVATION", "page 1", ["EFF"], _fi_w, _fi_q, **_fi),
      C("Consistent nephroprotection", "pages 1 and 3", ["EFF"], _fi_w, _fi_q, **_fi),
      C("Achieving complete remission of proteinuria (defined as <0.3 g/d) drives long-term nephroprotective benefits",
        "page 2", ["EFF"], _fi_w, _fi_q, **_fi),
      C("Kidney Function Preservation", "page 3", ["EFF"], _fi_w, _fi_q, **_fi),
      C("Nephroprotection", "page 3", ["EFF"], _fi_w, _fi_q, **_fi),
      C("Proven to achieve better kidney function preservation over 2 years", "page 8", ["EFF"], _fi_w, _fi_q, **_fi),
      C("FILSPARI®: a stronger foundation for kidney preservation", "page 13", ["EFF"], _fi_w, _fi_q, **_fi),
      C("Proven to achieve better kidney function preservation", "page 13", ["EFF"], _fi_w, _fi_q, **_fi),
      C("Proven to drive 3x more patients to complete remission of proteinuria (<0.3 g/day)", "page 7, bar graph heading",
        ["SEC", "EFF", "QNT"], _fi_cr_w, _fi_cr_q, check=False, other=True),
      C("Proven to drive 3x more patients to complete remission of proteinuria", "page 13", ["SEC", "EFF", "QNT"],
        _fi_cr_w, _fi_cr_q, check=False, other=True),
      C("FILSPARI was well tolerated over 2 years", "page 10 headline", ["RISK"],
        "Minimizes serious risks: Filspari carries boxed warnings for hepatotoxicity and embryo-fetal toxicity and is "
        "available only through a REMS because of the liver risk.",
        "This claim misleadingly minimizes the risks associated with Filspari.",
        cited=["Boxed Warnings (hepatotoxicity, embryo-fetal toxicity)", "FILSPARI REMS"], ids=[_fi_box, "Section_5.2"]),
      C("No drug-induced liver injury following treatment with Filspari", "page 10, with an image of a liver", ["RISK"],
        "Contradicts the hepatotoxicity risk: there were cases of drug-induced liver injury with hepatocellular patterns, "
        "and regular liver monitoring is required under the REMS.",
        "The minimization of the serious risk of hepatotoxicity is further exacerbated by the claim on page 10, “No "
        "drug-induced liver injury following treatment with Filspari” in conjunction with an image of a liver (emphasis "
        "original).", cited=["Boxed Warning (hepatotoxicity)"], ids=[_fi_box]),
      C("Blood pressure remained consistent over a 2-year period and was comparable to irbesartan",
        "page 11 headline, with a blood pressure graph", ["RISK"],
        "Suggests Filspari will not affect blood pressure, but the PI reports more hypotension-associated adverse events, "
        "some serious, with Filspari than with irbesartan.",
        "This claim and presentation also misleadingly minimize the risks associated with Filspari by suggesting that "
        "treatment with Filspari will not adversely affect a patient’s blood pressure.",
        cited=["WARNINGS AND PRECAUTIONS, Hypotension"], ids=["Section_5.4"]),
  ])

# =====================================================================================================
# 24. VECTIBIX warning letter (Amgen), 2026-08-12
_vx_w = "Cited as one of the benefit representations in a video that communicates no risk information at all."
_vx_q = ("The video is misleading because it includes representations about the benefits of Vectibix but fails to "
         "communicate any risk information.")
L(letter_id="2026-08-12_VECTIBIX_WL739641", text_file="WL_amgen-inc-739641-08122026.txt", letter_type="warning",
  date="2026-08-12", company="Amgen Inc.", brand="VECTIBIX", generic="panitumumab", material_type="online video",
  material_description="Promotional video (USA-954-81023)", label=LABELS["VECTIBIX"],
  scope_note="Warning letter about a video; no exhibit is attached. The indication omission is recorded with omitted_risks "
             "naming INDICATIONS AND USAGE.",
  records=[
      C("60 minutes or less of infusion time", "under the header “For adult patients with wild-type RAS mCRC”", ["RISK"],
        _vx_w, _vx_q, check=False),
      C("No premedication", "with a crossed-out intravenous bag", ["RISK"], _vx_w, _vx_q, check=False),
      O("entire video", ["RISK"],
        "The video omits all risk information, including the boxed warning for dermatologic toxicity and serious, potentially "
        "fatal risks such as infusion reactions, pulmonary fibrosis and interstitial lung disease.",
        "By omitting the risks associated with Vectibix, the video fails to provide material information about the "
        "consequences that may result from the use of Vectibix and creates a misleading impression about the drug’s safety.",
        omitted=["WARNING: DERMATOLOGIC TOXICITY", "5.1 Dermatologic and Soft Tissue Toxicity",
                 "5.2 Increased Tumor Progression, Increased Mortality, or Lack of Benefit in Patients with RAS-Mutant mCRC "
                 "Receiving Vectibix Monotherapy or in Combination with Oxaliplatin-based Chemotherapy",
                 "5.3 Electrolyte Depletion/Monitoring", "5.4 Infusion Reactions", "5.5 Acute Renal Failure",
                 "5.6 Pulmonary Fibrosis/Interstitial Lung Disease (ILD)", "5.7 Photosensitivity", "5.8 Ocular Toxicities",
                 "5.9 Increased Mortality and Toxicity with Vectibix in Combination with Bevacizumab and Chemotherapy",
                 "5.10 Embryo-fetal Toxicity"],
        cited=["boxed warning regarding dermatologic toxicity", "WARNINGS AND PRECAUTIONS"], ids=["BOX", "S5"]),
      O("entire video", ["IND"],
        "The video suggests Vectibix for wild-type RAS mCRC generally without the first-line FOLFOX and later-line "
        "monotherapy regimens or the limitations of use (not for RAS-mutant mCRC unless combined with sotorasib in KRAS "
        "G12C-mutated disease, and not when RAS status is unknown).",
        "The video is misleading because it fails to provide material information regarding Vectibix’s full FDA-approved "
        "indication, including important limitations of use.",
        omitted=["1 INDICATIONS AND USAGE"], cited=["INDICATIONS AND USAGE"], ids=["S1"]),
  ])

# =====================================================================================================
# 25. ALA-3000 untitled, 2026-08-21 (investigational, no label)
_al_w = ("Represents investigational ALA-3000, which appears to have only Phase 1 data, as safe and effective for "
         "treatment-resistant depression, which is promotion of an unapproved drug.")
_al_q = "The above claims make numerous conclusory statements that represent that ALA-3000 is safe and effective for the treatment of TRD."
_al_sw = ("Represents investigational ALA-3000 as safe and effective for treatment-resistant depression and as different from "
          "or better than approved ketamine therapies, despite the known serious risks of ketamine.")
_al_sq = ("The exhibit booth display and brochure claims also represent in a promotional context that ALA-3000 is different "
          "from or superior to approved therapies for treating TRD.")
_al = dict(check=False, other=True)
L(letter_id="2026-08-21_ALA-3000_194514", text_file="2026-08-21_ALA-3000_194514.txt", letter_type="untitled",
  date="2026-08-21", company="Alar Pharmaceuticals Inc.", brand="ALA-3000", generic="ketamine pamoate",
  material_type="exhibit booth + brochure",
  material_description="Exhibit booth display and brochure at the American Psychiatric Association 2026 Annual Meeting for "
                       "the investigational drug ALA-3000 (ketamine pamoate) injection",
  label=None, in_scope=False,
  scope_note="Investigational drug with no FDA-approved labeling and no DailyMed SPL, so label is null and nothing can be "
             "checked against a PI.",
  records=[
      C("ALA-3000 Breaks Key Barriers in Ketamine Therapy for TRD", "brochure", ["PRE", "SUP"], _al_sw, _al_sq, **_al),
      C("Sustained-release profile for weeks without pronounced initial burst or dose dumping effect", "brochure", ["PRE"],
        _al_w, _al_q, **_al),
      C("No overall sedative, dissociative, psychosis-like side effects", "exhibit booth display", ["PRE"], _al_w, _al_q, **_al),
      C("No sedation, dissociation, psychosis-like effects, or commonly ketamine-reported AEs (e.g., blood pressure "
        "elevation, urinary toxicity)", "brochure", ["PRE", "SUP"], _al_sw, _al_sq, **_al),
      C("No abuse signals", "brochure", ["PRE"], _al_w, _al_q, **_al),
      C("Potentially eliminates the mandatory ≥2-hour post-dose on-site monitoring required with ketamine therapies.",
        "brochure", ["PRE", "SUP"], _al_sw, _al_sq, **_al),
      O("exhibit booth display", ["PRE"],
        "The booth gave no indication that ALA-3000 is an investigational drug not approved for commercial distribution, and "
        "it stood near booths for approved products.",
        "Additionally, we note that the exhibit booth display did not include any information to indicate that ALA-3000 is "
        "an investigational new drug that has not been approved for commercial distribution in the United States, and that "
        "the ALA-3000 booth appeared in the exhibit hall at APA near booths for approved products.",
        omitted=[], check=False, other=True),
  ])

# =====================================================================================================
# 26. JEUVEAU untitled, 2026-09-28 (exhibit is an MP4)
_je_mag_q = ("First, the claims and presentations misleadingly suggest that treatment with Jeuveau will get “rid of” of frown "
             "lines, patients will experience “complete results,” and frown lines will be “gone” indefinitely, when this is "
             "not the case.")
_je_on_w = ("Suggests results by Day 2, but the primary endpoint was at Day 30 and the Day 2 result was an exploratory "
            "endpoint with a less stringent one-point, single-assessor response.")
_je_on_q = ("Specifically, these claims and presentations suggest that Jeuveau provides faster results (by Day 2) than has "
            "been demonstrated.")
_je_iu = dict(cited=["INDICATIONS AND USAGE"], ids=["ID_47e59459-c503-4cde-a5c6-7720da6f60f1"])
L(letter_id="2026-09-28_JEUVEAU_195157", text_file="2026-09-28_JEUVEAU_195157.txt", letter_type="untitled",
  date="2026-09-28", company="Evolus, Inc.", brand="JEUVEAU", generic="prabotulinumtoxinA-xvfs",
  material_type="Instagram reel",
  material_description="Instagram post with a patient testimonial reel, posted on the “evolus” and “jeuveaubyevolus” accounts",
  label=LABELS["JEUVEAU"],
  scope_note="The only exhibit is an MP4 of the reel, recorded in exhibit_urls but not downloaded, so there is no readable "
             "piece. Prior advisory comments of November 22, 2019 addressed onset claims.",
  records=[
      C("I’m excited about getting rid of my lines…I’m ready to, like, not have them so much.", "reel, patient interview",
        ["EFF"],
        "Suggests Jeuveau gets rid of frown lines, but it is indicated for temporary improvement in the appearance of "
        "glabellar lines, and no-line (GLS 0) results were exploratory.", _je_mag_q, **_je_iu),
      C("I feel really good. I’m really surprised at how quickly it’s kicking in! And I’m feeling like the line between my "
        "eyebrows is gone.", "reel voiceover over the Day 0 and Day 2 clips", ["EFF", "SEC"],
        "Suggests lines are gone and that results start quickly, but the indication is temporary improvement and the Day 2 "
        "result was an exploratory endpoint using a less stringent one-point change.",
        "In addition to the misleading suggestion regarding the magnitude of efficacy, the post also creates a misleading "
        "impression regarding the onset of efficacy.", **_je_iu),
      C("Lines today. Blurred in as little as 2 days.", "post caption", ["EFF", "SEC"], _je_on_w, _je_on_q,
        cited=["CLINICAL STUDIES"], ids=["ID_b8986195-93aa-45ff-859f-5f6a4d5b0708"], check=False, other=True),
      C("With our iconic fast-acting results", "post caption", ["EFF", "SEC"], _je_on_w, _je_on_q,
        cited=["CLINICAL STUDIES"], ids=["ID_b8986195-93aa-45ff-859f-5f6a4d5b0708"], check=False, other=True),
      C("About 50% of patients begin showing improvement after two days. Most patients (~69%) achieve complete results by "
        "day 30.", "post caption footnote", ["EFF", "SEC", "QNT"],
        "Mixes the exploratory Day 2 one-point response with Day 30 results described as complete, conflating endpoints of "
        "different stringency; a GLS score of 0 (no lines) was exploratory with no statistical analysis.",
        "In conjunction with claims and presentations regarding the primary efficacy endpoint, the inclusion of claims and "
        "presentations related to the exploratory endpoint at Day 2 conflates the measures of response and confounds "
        "consumers’ understanding of the efficacy of Jeuveau.", check=False, other=True),
      C("it’s no wonder Jeuveau is making moves to Studio @IPSY for our Blur The Lines Masterclass. Because in 2026, we’re "
        "blurring the lines between what’s found in your beauty bag and what happens in the treatment room.",
        "post caption, with syringe and lipstick icons", ["ADM", "RISK"],
        "Likens a prescription injectable with a boxed warning to an everyday beauty product, oversimplifying the dosage and "
        "administration requirements (proper storage, dose selection, reconstitution and anatomical knowledge) and "
        "minimizing its risks.",
        "Specifically, the claims and presentations imply that the use of Jeuveau, a prescription injectable product "
        "intended to be administered by a healthcare provider, is comparable to an everyday beauty product or regimen and "
        "can simply be ordered from a cosmetic delivery service such as IPSY and incorporated as a part of a cosmetic "
        "routine, similar to a stick of lipstick being stored in “your beauty bag.”",
        cited=["DOSAGE AND ADMINISTRATION", "boxed warning for the distant spread of toxin effect"],
        ids=["ID_d4ec4684-5ffc-4c73-9004-3b481ad49b5e", "ID_a65252ec-c044-4b52-9780-c005fcb503d9"]),
      P("end of the reel and lower half of the caption", ["RISK"],
        "Risk information comes only after the testimonial's closing tagline on a black screen, partly unnarrated and fast "
        "scrolling, with no signal, and in the caption only after scrolling past more benefit claims, so the risks are minimized.",
        "The overall effect of disclosing risk information in this manner, compared to the presentation Jeuveau’s benefits "
        "during the patient testimonial, undermines the communication of risk information and thereby minimizes the risks "
        "associated with the use of Jeuveau."),
  ])

# =====================================================================================================
# 27. NEREUS untitled, 2026-10-26
L(letter_id="2026-10-26_NEREUS_196750", text_file="2026-10-26_NEREUS_196750.txt", letter_type="untitled", date="2026-10-26",
  company="Vanda Pharmaceuticals, Inc.", brand="NEREUS", generic="tradipitant", material_type="TV ad",
  material_description="DTC broadcast advertisement (NER0009)", label=LABELS["NEREUS"],
  scope_note="TV ad with no exhibit attached; every finding depends on the ad's visuals or on how the major statement is "
             "presented. The voiceover approval claim is not objected to on its own and is not recorded.",
  records=[
      P("car chase, then a capsule taken before jumping into a motorboat", ["IND", "EFF"],
        "Showing the driver take a capsule after motion-provoking driving and just before a boat ride suggests Nereus can be "
        "used once motion has started or to treat vomiting already induced, but it is indicated for prevention and its "
        "efficacy for established nausea and vomiting was not evaluated.",
        "This creates the misleading impression that Nereus can be used either after or immediately prior to engaging in "
        "activities that could lead to vomiting induced by motion, when this has not been demonstrated.",
        cited=["INDICATIONS AND USAGE", "CLINICAL STUDIES"], ids=["s_0100", "s_1400"], check=True),
      P("capsule taken immediately before boarding the boat", ["ADM", "EFF"],
        "Suggests instant efficacy, but Nereus should be taken about 60 minutes before the triggering event, as in the trials.",
        "Furthermore, the TV ad is misleading in respect to timing of administration, as the man is shown taking the capsule "
        "immediately prior to jumping on the boat, suggesting instant efficacy.",
        cited=["DOSAGE AND ADMINISTRATION", "CLINICAL STUDIES"], ids=["s_0200", "s_1400"], check=True),
      P("car and motorboat chase", ["RISK"],
        "Extreme driving contradicts the warning that Nereus may impair the abilities needed to drive or operate machinery "
        "(somnolence and fatigue were reported after a single dose); the simultaneous driving disclaimer does not cure this.",
        "Second, the TV ad is misleading because it minimizes the risks associated with Nereus by presenting visuals directly "
        "at odds with the information provided in the WARNINGS AND PRECAUTIONS section of the PI.",
        cited=["WARNINGS AND PRECAUTIONS"], ids=["s_0501"], check=True),
      P("major statement (0:19 to 0:50)", ["MS"],
        "Audio and SUPERs in the major statement do not match (for example at 0:41), so it is not presented in dual modality.",
        "Therefore, the TV ad fails to present the major statement concurrently using both audio and text (dual modality)."),
      P("major statement (0:19 to 0:50)", ["MS"],
        "Eleven scene changes in a riveting chase run through the 31-second major statement and compete with the risk message.",
        "The presentation of these compelling and attention-grabbing visuals, all of which are unrelated to the risk message "
        "presented in the audio and on-screen SUPERs, directly competes for the consumer’s attention and interferes with "
        "comprehension of the major statement."),
  ])

# =====================================================================================================
# 28. INLEXZO untitled, 2026-11-17
L(letter_id="2026-11-17_INLEXZO_196913", text_file="2026-11-17_INLEXZO_196913.txt", letter_type="untitled",
  date="2026-11-17", company="Janssen Biotech, Inc.", brand="INLEXZO", generic="gemcitabine intravesical system",
  material_type="HCP webpage",
  material_description="“Efficacy” webpage of the INLEXZO HCP branded website (CP-510269)",
  label=LABELS["INLEXZO"],
  scope_note="The PI's CLINICAL STUDIES describes SunRISe-1 as single-arm with complete response and duration of response "
             "as outcomes, so the cystectomy claims are checkable from the label although the letter names no section "
             "for them. The 8% and 3.5% progression bullets and the median follow-up line are quoted by FDA as context "
             "and are not recorded as separate claims. The exhibit's text layer is OCR noise and its webpage images are "
             "small, so the 84% and 92% claims were confirmed on the page visually; OCR cannot read them.",
  records=[
      C("INLEXZO is designed for patients seeking bladder preservation", "“Efficacy” webpage", ["EFF", "SEC"],
        "Frames Inlexzo around avoiding radical cystectomy, but SunRISe-1 was single-arm and approval rested on complete "
        "response and duration of response, so no effect on avoiding cystectomy (a time-to-event endpoint) can be shown; the "
        "exploratory-analysis disclaimer does not cure this.",
        "These representations on the webpage misleadingly suggest that the SunRISe-1 study provided interpretable results "
        "regarding the effects of Inlexzo on the avoidance of RC (i.e., “bladder preservation”), even though the design of "
        "the SunRISe-1 study was not capable of establishing improvement on this time-to-event endpoint."),
      C("84% (57/68) of patients who achieved a CR did not have an RC", "“Efficacy” webpage", ["SEC", "EFF"],
        "The cystectomy-avoidance figure comes from an exploratory analysis of single-arm SunRISe-1 with no comparator, so "
        "it cannot be attributed to Inlexzo rather than the natural history of the disease.",
        "However, as SunRISe-1 was designed as a single-arm study (i.e., with no comparator arm) and avoidance of RC is a "
        "time-to-event endpoint, the reported effect on avoidance of RC is uninterpretable; absent an appropriate comparator, "
        "it is not possible to determine if the observed effect is attributable to Inlexzo or to other factor(s), such as "
        "the natural history of the disease."),
      C("92% (76/83) of evaluable patients did not progress to MIBC (≥T2)", "“Efficacy” webpage", ["EFF", "SEC"],
        "Presents non-progression to muscle-invasive disease as an efficacy result, but in the PI these data support the "
        "warning on metastatic bladder cancer with delayed cystectomy, and progression was not an efficacy endpoint of the "
        "single-arm study.",
        "However, according to the WARNINGS AND PRECAUTIONS, Risk of Metastatic Bladder Cancer with Delayed Cystectomy "
        "section of the Inlexzo PI, these data reflect supportive information regarding a warning about the risk of "
        "metastatic bladder cancer with delayed cystectomy, not an efficacy outcome of Inlexzo.",
        cited=["WARNINGS AND PRECAUTIONS, Risk of Metastatic Bladder Cancer with Delayed Cystectomy", "CLINICAL STUDIES"],
        ids=["S5.2", "S14"]),
  ])

# =====================================================================================================
# 29. ZORYVE untitled, 2026-11-25
_zo_w = "Cited as one of the benefit representations in a video that communicates no risk information at all."
_zo_q = ("The video is misleading because it includes representations about the use and benefits of Zoryve but fails to "
         "communicate any risk information.")
L(letter_id="2026-11-25_ZORYVE-topical-foam-and-ZORYVE-cream-for_197087",
  text_file="2026-11-25_ZORYVE-topical-foam-and-ZORYVE-cream-for_197087.txt", letter_type="untitled", date="2026-11-25",
  company="Arcutis Biotherapeutics, Inc.", brand="ZORYVE", generic="roflumilast",
  material_type="online video (celebrity athlete)",
  material_description="DTC video (US-COM151-00653) featuring Simone Biles for ZORYVE topical foam and ZORYVE cream, aired "
                       "on Good Morning America on October 9, 2026 and posted to YouTube",
  label=LABELS["ZORYVE_foam"],
  scope_note="Video with no exhibit attached. The letter covers ZORYVE topical foam (NDA 217242) and ZORYVE cream "
             "(NDA 215985); label pins the foam SPL, and the cream SPL in force on the letter date is setid "
             "ec1bb0d1-f38a-4080-831a-68791d1d1fdb version 14 (also saved under data/raw/labels). Prior advisory comments "
             "of February 2, 2023 addressed onset and risk presentations.",
  records=[
      C("For seborrheic dermatitis, it is a foam that we can use in our hair and our scalp, and it’s not greasy, which is "
        "the best part. But, I feel like the even better part, it’s steroid-free. So, it’s not a pill, injection, or a "
        "shampoo.", "spokesperson", ["RISK"], _zo_w, _zo_q, check=False),
      C("And so, I can use it daily, go about my day. I travel a lot, so I just throw it in my bag. And then for eczema, it "
        "is a cream that we can apply.", "spokesperson", ["RISK"], _zo_w, _zo_q, check=False),
      C("These medications are available in different strengths. For Simone, the 0.3% foam treats people 9 and older, and "
        "the 0.15% cream treats those six and older.", "narrator voiceover", ["RISK"], _zo_w, _zo_q, check=False),
      C("Everyone’s is different but for me, I had immediate relief with the itching, the redness, and the flakiness",
        "spokesperson, answering “And results?”", ["EFF"],
        "Suggests patients will get immediate relief, but trial success was measured at Week 8 (seborrheic dermatitis) and "
        "Week 4 (atopic dermatitis), and even the Week 1 and 2 cream results do not support immediate relief; a personal "
        "testimonial and “Everyone's is different” do not cure this.",
        "This claim misleadingly suggests that patients treated with Zoryve will experience “immediate relief” after taking "
        "the drug.", cited=["CLINICAL STUDIES"], ids=["S14"]),
      O("entire video", ["RISK"],
        "The video presents uses and benefits but no risk information at all; pointing viewers to zoryve.com or to their "
        "healthcare provider does not cure this.",
        "By omitting the risks associated with Zoryve, the video fails to provide material information about the risks "
        "associated with the use of Zoryve and creates a misleading impression about the drug’s safety.",
        omitted=["4 CONTRAINDICATIONS", "5.1 Flammability", "6 ADVERSE REACTIONS"]),
  ])

# =====================================================================================================
# Visual checks (Read tool) of every claim that find-in-exhibit scored below 0.85. Keys are (letter_id, record number).
# True means the claim is on the exhibit page as quoted; the low score comes from OCR reading order (a large number
# printed apart from its heading, multi-column pages, storyboard frames side by side), from FDA's internal ellipsis,
# or from source images too small for OCR. The tool's ratio and token coverage stay in d2.verify_report.json.
EXHIBIT_CHECKS = {
    ("2026-01-07_ANKTIVA_190567", 1): (True, "page 1: heading “% of Responders Who Were Cystectomy Free At 36 Months” above “84%”"),
    ("2026-01-07_ANKTIVA_190567", 2): (True, "page 1: heading “Disease-Specific Overall Survival at 36 Months” above “99%”"),
    ("2026-01-07_ANKTIVA_190567", 3): (True, "page 5: “84%” above “of patients who responded to ANKTIVA were able to keep their bladders at 36 months” and “(n=100)”"),
    ("2026-01-07_ANKTIVA_190567", 4): (True, "page 5: “99%” above “Disease-Specific Overall Survival at 36 Months”"),
    ("2026-04-08_ADCETRIS_191932", 2): (True, "page 2, Video Ad 1 frame 3 (ratio 0.809): full sentence on screen"),
    ("2026-04-22_NIKTIMVO_192125", 3): (True, "page 1 landing page card under “See how Niktimvo may help”"),
    ("2026-04-22_NIKTIMVO_192125", 6): (True, "page 2 under “Niktimvo provided lasting responses”, beside a calendar icon"),
    ("2026-04-23_AMVUTTRA_192265", 2): (True, "page 1 tile “People lived longer with continued treatment”"),
    ("2026-04-23_AMVUTTRA_192265", 3): (True, "pages 1 and 2 (ratio 0.809), with footnote asterisk"),
    ("2026-06-22_PHOTOFRIN_193307", 3): (True, "exhibit-1 script at 2:32; FDA's ellipsis stands for “up to a 6mm depth of ablation in a single direction or”"),
    ("2026-06-22_PHOTOFRIN_193307", 8): (False, "on-screen SUPER; the exhibits are voiceover scripts and do not contain it"),
    ("2026-06-22_PHOTOFRIN_193307", 9): (True, "exhibit-2 script at 2:31 with the same elided words"),
    ("2026-06-24_VYEPTI_193472", 1): (True, "exhibit-1 hero graphic: sentence split around a large 100% image"),
    ("2026-06-24_VYEPTI_193472", 2): (True, "exhibit-1 hero headline"),
    ("2026-06-24_VYEPTI_193472", 6): (True, "exhibit-1, 2 YEAR DATA section beside the MIDAS chart"),
    ("2026-06-24_VYEPTI_193472", 11): (True, "exhibit-2, REVIEW study section, large ~70% graphic"),
    ("2026-06-24_VYEPTI_193472", 12): (True, "exhibit-2, large >2x graphic under “After starting VYEPTI, patients reported”"),
    ("2026-06-24_VYEPTI_193472", 13): (True, "exhibit-2, large 86% graphic"),
    ("2026-07-28_FILSPARI_194718", 12): (True, "page 10 callout beside the tolerability table (ratio 0.847)"),
    ("2026-08-21_ALA-3000_194514", 1): (True, "exhibit-1 brochure page 1 headline"),
    ("2026-08-21_ALA-3000_194514", 2): (True, "exhibit-1 brochure page 1 bullet"),
    ("2026-08-21_ALA-3000_194514", 4): (True, "exhibit-1 brochure page 1 bullet (ratio 0.848)"),
    ("2026-08-21_ALA-3000_194514", 6): (True, "exhibit-1 brochure page 1 bullet"),
    ("2026-11-17_INLEXZO_196913", 2): (True, "page 1 “bladder preservation” block; the webpage image is too small for OCR but legible when zoomed"),
    ("2026-11-17_INLEXZO_196913", 3): (True, "page 1 “bladder preservation” block; the webpage image is too small for OCR but legible when zoomed"),
}

for _letter in LETTERS:
    for _n, _rec in enumerate(_letter["records"], start=1):
        _chk = EXHIBIT_CHECKS.get((_letter["letter_id"], _n))
        if _chk is not None:
            assert _rec["kind"] == "claim", (_letter["letter_id"], _n)
            _rec["exh"], _rec["note"] = _chk
