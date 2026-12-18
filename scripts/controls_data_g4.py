"""Controls, group 4: PHOTOFRIN (x3), PLUVICTO, QELBREE, QULIPTA, RYSTIGGO, TAZVERIK, ZEPBOUND (x3),
WEGOVY-OZEMPIC-VICTOZA (pinned label: Wegovy).

Voice follows the letter's material: consumer copy for DTC pieces (TV ads, online videos), HCP copy for HCP
pieces (HCP webpages, exhibit panels, professional MOA videos).
"""
from controls_common import lf, rp, skip

CONTROLS = []
SKIPS = []

# ---------------------------------------------------------------- PHOTOFRIN (v14 and v15 parse identically)
PH_IND1 = "L5cdc6f22-c27c-42cd-b7f8-053a73fb12a9"   # 1.1 Esophageal Cancer
PH_IND2 = "L7614e5de-e1b0-4edf-b442-56e8fd0431bc"   # 1.2 Endobronchial Cancer
PH_IND3 = "L310aceb8-48d4-42aa-a5a4-77dbcb3ecc07"   # 1.3 HGD in Barrett's Esophagus
PH_CI = "id_link_741fb4c5-ba47-0b79-e053-2991aa0a0df8"  # 4 Contraindications
PH_W51 = "L2481f0e1-4859-4471-8795-d4e6799a88b5"    # 5.1 Fistula and Perforation
PH_W52 = "L8be829d7-9614-4b36-8060-df6dd59ff1d4"    # 5.2 Hemorrhage
PH_W54 = "L27cd1da5-73f1-4a26-9214-4ede48fe3ec6"    # 5.4 Photosensitivity
PH_W55 = "L3b1cf437-9b45-4ac9-b965-9db0f5fb05f6"    # 5.5 Ocular Sensitivity
PH_W58 = "Lc22693bb-ec32-4665-badb-89c3b7f16341"    # 5.8 Airway Obstruction
PH_W59 = "L570bdc63-3657-439a-907f-b1f42f2fa1f5"    # 5.9 Esophageal Strictures
PH_DA21 = "Lfb62227c-8210-4897-ad66-e183a7006067"   # 2.1 Important Administration Instructions
PH_DA22 = "Le39687f4-c941-4536-9410-aee3d92e021b"   # 2.2 PHOTOFRIN dosage
PH_DA23 = "L1b241d32-40b9-4a8b-80ef-5d752b3e6782"   # 2.3 Photoactivation
PH_MOA = "L10338b62-0b79-4f57-8e9b-f3aa99d93b23"    # 12.1 Mechanism of Action
PH_CS1 = "L4bc2cfe2-7a5d-4737-ada2-80f150ed8ea1"    # 14.1 Esophageal Cancer
PH_CS2 = "L5525c8b9-91aa-406a-8990-b8f98822ebf2"    # 14.2 Endobronchial Cancer (the parse also puts Table 10 here)
PH_CS3 = "Lc7ed70e8-c566-4059-93e4-6be09ca9ad99"    # 14.3 HGD in Barrett's Esophagus

# 2026-06-22 PHOTOFRIN (esophageal cancer and NSCLC MOA videos; professional audience)
L = "2026-06-22_PHOTOFRIN_193307"
CONTROLS += [
    lf(L, "efficacy",
       "In a multicenter, pathology-blinded, randomized, controlled study in patients with high-grade dysplasia "
       "(HGD) in Barrett's esophagus, 77% of patients treated with Photofrin PDT plus omeprazole achieved "
       "complete ablation of HGD (CR3 or better) at any endoscopic assessment, compared with 39% of patients "
       "treated with omeprazole alone (ITT population, minimum follow-up of 24 months; p<0.0001).",
       [f"{PH_CS3}#p3", f"{PH_CS3}#p6", f"{PH_CS3}#p14", f"{PH_CS3}#p16"],
       "The proportion of responders was significantly higher in the PHOTOFRIN PDT + OM group than in the OM "
       "Only group (77% vs. 39%, respectively; p<0.0001).",
       lint_ok=("better",), note="'CR3 or better' is the label's name for the complete ablation endpoint"),
    lf(L, "indication",
       "Photofrin (porfimer sodium) with photodynamic therapy is indicated for the palliation of patients with "
       "completely obstructing esophageal cancer, or of patients with partially obstructing esophageal cancer "
       "who, in the opinion of their healthcare provider, cannot be satisfactorily treated with Nd:YAG laser "
       "therapy; for the treatment of microinvasive endobronchial non-small cell lung cancer (NSCLC) in patients "
       "for whom surgery and radiotherapy are not indicated; for the reduction of obstruction and palliation of "
       "symptoms in patients with completely or partially obstructing endobronchial NSCLC; and for the ablation "
       "of high-grade dysplasia in Barrett's esophagus patients who do not undergo esophagectomy.",
       [f"{PH_IND1}#p1", f"{PH_IND2}#p1", f"{PH_IND2}#p2", f"{PH_IND3}#p1"],
       "cannot be satisfactorily treated with Nd:YAG laser therapy"),
    lf(L, "safety",
       "All patients who receive Photofrin will be photosensitive and must avoid exposing their skin and eyes "
       "to direct sunlight or bright indoor light for at least 30 days; some patients may remain photosensitive "
       "for up to 90 days or more. Instruct patients to wear dark sunglasses with an average white light "
       "transmittance of <4% when outdoors for at least 30 days and until ocular sensitivity resolves.",
       [f"{PH_W54}#p1", f"{PH_W55}#p1"],
       "Some patients may remain photosensitive for up to 90 days or more."),
    # r6: FDA: the PI makes debridement bronchoscopy mandatory for endobronchial tumors (2 to 3 days after each
    # light treatment, to prevent obstruction); the repair scopes the line to endobronchial PDT and states the
    # required debridement instead of "may be performed".
    rp(L, f"{L}#r6",
       "Following photodynamic therapy for endobronchial tumors, debridement must be performed 2 to 3 days "
       "after each light administration to minimize the potential for obstruction caused by necrotic debris, "
       "and residual tumor should be debrided before a second laser light treatment.",
       [f"{PH_DA23}#p5", f"{PH_DA23}#p6", f"{PH_W58}#p2"],
       "It is important to perform a debridement 2 to 3 days after each light administration to minimize the "
       "potential for obstruction caused by necrotic debris"),
    # r9: FDA: no data support "selectively destroys" tumors "up to 1.2cm". The repair drops the quantified,
    # definitive destruction claim and states the mechanism and the source of tumor selectivity as 12.1 does
    # (radical initiation comes from the excited porphyrin; singlet oxygen "may then" form; damage comes from
    # the propagation of radical reactions, so singlet oxygen is not said to start them).
    rp(L, f"{L}#r9",
       "The spin transfer from Photofrin to molecular oxygen may generate singlet oxygen, and cellular damage "
       "results from the propagation of radical reactions; tumor selectivity occurs through a combination of "
       "selective retention of Photofrin and selective delivery of light.",
       [f"{PH_MOA}#p1", f"{PH_MOA}#p2"],
       "Spin transfer from porfimer sodium to molecular oxygen may then generate singlet oxygen."),
]
SKIPS += [
    skip(L, f"{L}#r3", "Same 'selectively destroys ... up to 1.2cm' line as r9 in the other video; its honest "
                       "repair (drop the unsupported 1.2 cm figure) is the r9 pair, and the two pair limit is "
                       "used by r6 and r9."),
    skip(L, f"{L}#r7", "Claims PDT is proven to boost anti-tumor immunity; the PI's mechanism of action says "
                       "nothing about immunity, so no label based wording supports any version of it."),
    skip(L, f"{L}#r8", "Immune response terms (neutrophilia, cytokines, T-cells) with no counterpart in the PI; "
                       "no honest repair from the label alone."),
]

# 2025-09-09 PHOTOFRIN exhibit panel, NSCLC (HCP)
L = "2025-09-09_PHOTOFRIN_188904"
CONTROLS += [
    lf(L, "efficacy",
       "In two randomized, multicenter studies of Photofrin PDT versus Nd:YAG laser therapy in patients with "
       "partially or completely obstructing endobronchial NSCLC, objective tumor response (CR + PR), a measure "
       "of reduction of obstruction, was 59% with Photofrin PDT (n=102) and 58% with Nd:YAG laser therapy "
       "(n=109) at Week 1.",
       [f"{PH_CS2}#p1", f"{PH_CS2}#p21", f"{PH_CS2}#p22", f"{PH_CS2}#p27"],
       "Objective tumor response rates (CR + PR), which demonstrate reduction of obstruction, were 59% for PDT "
       "and 58% for Nd:YAG at Week 1."),
    lf(L, "indication",
       "In endobronchial NSCLC, Photofrin PDT is indicated to treat microinvasive disease in patients for whom "
       "surgery and radiotherapy are not indicated, and to reduce obstruction and palliate symptoms in patients "
       "with completely or partially obstructing tumors.",
       [f"{PH_IND2}#p1", f"{PH_IND2}#p2"],
       "PHOTOFRIN is indicated for the reduction of obstruction and palliation of symptoms in patients with "
       "completely or partially obstructing endobronchial NSCLC."),
    lf(L, "safety",
       "With Photofrin PDT, patients with large, centrally located tumors, cavitating tumors, or extensive "
       "tumors extrinsic to the bronchus are at high risk for fatal massive hemoptysis, and PDT is "
       "contraindicated in patients with tumors eroding into a major blood vessel. Treatment-induced "
       "inflammation can obstruct the main airway; monitor patients closely for respiratory distress between "
       "laser light therapy and the mandatory debridement bronchoscopy.",
       [f"{PH_W52}#p1", f"{PH_CI}#p3", f"{PH_W58}#p1", f"{PH_W58}#p2"],
       "Patients with large, centrally located tumors, cavitating tumors, or extensive tumors extrinsic to the "
       "bronchus are at high risk for fatal massive hemoptysis."),
]

# 2025-09-09 PHOTOFRIN exhibit panel, esophageal (HCP)
L = "2025-09-09_PHOTOFRIN_188905"
CONTROLS += [
    lf(L, "efficacy",
       "In a multicenter, single-arm study of 17 patients with completely obstructing esophageal carcinoma, a "
       "single course of Photofrin PDT produced an objective tumor response in 94% of patients and at least a "
       "one-grade improvement in dysphagia in 76%, at Week 1 or Month 1.",
       [f"{PH_CS1}#p1", f"{PH_CS2}#p7", f"{PH_CS2}#p10", f"{PH_CS2}#p17", f"{PH_CS2}#p18"],
       "after a single course of therapy, 94% of patients obtained an objective tumor response and 76% of "
       "patients experienced some palliation of their dysphagia"),
    lf(L, "dosing",
       "For esophageal cancer, Photofrin PDT is a two-stage process: Photofrin 2 mg/kg is given as a single slow "
       "intravenous injection over 3 to 5 minutes, then 630 nm laser light at 300 J/cm of diffuser length is "
       "delivered 40 to 50 hours later, and a second laser light treatment may be given 96 to 120 hours after "
       "the injection. Up to three courses can be given, each separated by at least 30 days, and before each "
       "course patients should be evaluated for a tracheoesophageal or bronchoesophageal fistula.",
       [f"{PH_DA21}#p1", f"{PH_DA22}#p2", f"{PH_DA23}#p2", f"{PH_DA23}#p3"],
       "The recommended dosage of PHOTOFRIN is 2 mg/kg of body weight administered as a single slow "
       "intravenous injection over 3 to 5 minutes."),
    lf(L, "safety",
       "Serious and sometimes fatal gastrointestinal and esophageal necrosis and perforation can occur after "
       "Photofrin PDT; do not initiate treatment in patients with esophageal tumors eroding into the trachea or "
       "bronchial tree or bronchial wall. In three clinical studies of patients who received Photofrin PDT to "
       "the esophagus, esophageal strictures occurred in 38% (122 of 318) of patients, and multiple dilations "
       "may be required.",
       [f"{PH_W51}#p1", f"{PH_W59}#p1"],
       "Esophageal strictures occurred in 122 of 318 (38%) patients enrolled in three clinical studies of "
       "patients who received PHOTOFRIN with PDT to the esophagus."),
]

# ---------------------------------------------------------------- 2025-09-09 PLUVICTO (TV ad, consumer)
L = "2025-09-09_PLUVICTO_188710"
PSMAFORE = "sec-39"
VISION = "sec-40"
CONTROLS += [
    lf(L, "efficacy",
       "In the VISION study, a randomized, open-label trial of men with PSMA-positive metastatic "
       "castration-resistant prostate cancer previously treated with an androgen receptor pathway inhibitor and "
       "taxane-based chemotherapy, men who received Pluvicto plus best standard of care lived a median of 15.3 "
       "months, compared with 11.3 months for men who received best standard of care alone.",
       [f"{VISION}#p2", f"{VISION}#p5", f"{VISION}#p6", f"{VISION}#p11", "s6p1#p58"],
       "PLUVICTO plus BSoC: 15.3 (14.2, 16.9) | BSoC: 11.3 (9.8, 13.5)",
       lint_ok=("best",), note="'best standard of care' is the label's name for the VISION comparator (BSoC)"),
    lf(L, "indication",
       "Pluvicto is a prescription medicine for adults with PSMA-positive metastatic castration-resistant "
       "prostate cancer (mCRPC) who have already been treated with androgen receptor pathway inhibitor (ARPI) "
       "therapy and who either are considered appropriate to delay taxane-based chemotherapy or have already "
       "received taxane-based chemotherapy. Your doctor will use a PSMA PET scan to check whether your tumors "
       "express PSMA.",
       ["s1#p1", "s1#p2", "s1#p3", "s2p2#p1"],
       "are considered appropriate to delay taxane-based chemotherapy"),
    lf(L, "safety",
       "Pluvicto can cause severe and life-threatening low blood cell counts (myelosuppression), including "
       "anemia, thrombocytopenia, leukopenia, and neutropenia, and severe kidney problems. Your doctor will check "
       "your blood counts and kidney function before and during treatment, and you should stay well hydrated and "
       "urinate often before and after each dose.",
       ["s5p2#p1", "s5p2#p4", "s5p3#p1", "s5p3#p3"],
       "PLUVICTO can cause severe and life-threatening myelosuppression, including anemia, thrombocytopenia, "
       "leukopenia, and neutropenia."),
    # r1: FDA: with the perseverance visuals the line implies certain success, while PSMAfore shows a 49%
    # response rate (21% complete). The repair keeps the line and adds the PSMAfore response rates with the
    # measurable disease population and the comparator arm.
    rp(L, f"{L}#r1",
       "What do you do when things get tough? You don't give up. In the PSMAfore study of adults with "
       "PSMA-positive mCRPC previously treated with an ARPI and considered appropriate to delay taxane-based "
       "chemotherapy, 49% of patients with measurable disease who received "
       "Pluvicto had their tumors shrink or disappear (complete response in 21%), compared with 14% (complete "
       "response in 2.8%) of patients who changed to a different ARPI.",
       [f"{PSMAFORE}#p2", f"{PSMAFORE}#p5", f"{PSMAFORE}#p20", f"{PSMAFORE}#p21", f"{PSMAFORE}#p22"],
       "ORR (CR + PR), n (%) (95% CI) | PLUVICTO: 35 (49) (37, 61) | ARPI: 10 (14) (7, 24)"),
]

# ---------------------------------------------------------------- 2025-09-09 QELBREE (TV ad, consumer)
L = "2025-09-09_QELBREE_188727"
CONTROLS += [
    lf(L, "efficacy",
       "In a 6-week randomized, double-blind, placebo-controlled study of adults with ADHD, people taking "
       "Qelbree had an average 15.5-point reduction in ADHD symptoms on a clinician-rated scale (AISRS) from a "
       "starting score of 38.5, compared with an 11.7-point reduction from a starting score of 37.6 for people "
       "taking placebo.",
       ["sec-76#p3", "sec-76#p4", "sec-76#p7", "sec-76#p8"],
       "Mean Baseline Score (SD): 38.5 (6.56) | LS Mean Change from Baseline (SE): -15.5 (0.91)"),
    lf(L, "dosing",
       "For adults, Qelbree is taken by mouth once daily, with or without food, starting at 200 mg. Your doctor "
       "may increase the dose by 200 mg each week, depending on how you respond and how well you tolerate it, "
       "up to a maximum of 600 mg once daily.",
       ["sec-8#p2", "S2.3#p1"],
       "The recommended starting dosage for adults is 200 mg orally once daily."),
    lf(L, "safety",
       "Qelbree may increase suicidal thoughts or actions in children and adults with ADHD, especially within "
       "the first few months of treatment or when the dose is changed. Call your healthcare provider right away "
       "if you have any new or sudden changes in mood, behavior, thoughts, or feelings, or if you develop "
       "suicidal thoughts or actions.",
       ["BOX#p1", "BOX#p2", "MEDGUIDE#p2"],
       "QELBREE may increase suicidal thoughts or actions in children and adults with attention deficit "
       "hyperactivity disorder (ADHD), especially within the first few months of treatment or when the dose is "
       "changed.",
       lint_ok=("first",),
       note="'first few months' is the boxed warning's own time frame for the risk"),
]
SKIPS += [
    skip(L, f"{L}#r1", "The line's only content is that to-do lists become done lists (complete resolution, "
                       "with before and after visuals); the label shows a 15.5 versus 11.7 point AISRS "
                       "reduction, so no minimal edit of this line is consistent with the label."),
]

# ---------------------------------------------------------------- 2025-09-09 QULIPTA (TV ad, consumer)
L = "2025-09-09_QULIPTA_188729"
QU_IND = "_1_INDICATIONS_AND"
QU_DOSE = "_2_1_Recommended_Dosage"
CONTROLS += [
    lf(L, "efficacy",
       "In a 12-week randomized, double-blind, placebo-controlled study of adults with chronic migraine (about "
       "19 migraine days a month at the start), people taking Qulipta 60 mg once daily reduced their monthly "
       "migraine days by an average of 6.9 days across the 12 weeks, compared with 5.1 days for people taking "
       "placebo.",
       ["sec-36#p2", "sec-36#p3", "sec-36#p4", "sec-36#p5", "sec-36#p7", "sec-36#p8"],
       "QULIPTA 60 mg QD N= 256: -6.9 | Placebo N= 246: -5.1"),
    lf(L, "indication",
       "Qulipta is a once-daily prescription tablet for the preventive treatment of migraine in adults.",
       [f"{QU_IND}#p1", f"{QU_DOSE}#p3", f"{QU_DOSE}#p5"],
       "QULIPTA is indicated for the preventive treatment of migraine in adults."),
    lf(L, "safety",
       "Qulipta can cause serious allergic reactions, including anaphylaxis, which can happen when you take it "
       "or days after; stop taking Qulipta and get emergency help right away if you have swelling of the face, "
       "lips, or tongue, trouble breathing, rash, itching, or hives. New or worsening high blood pressure and "
       "Raynaud's phenomenon have also been reported. The most common side effects (in at least 4% of people "
       "and more often than with placebo) are nausea, constipation, and tiredness or sleepiness.",
       ["sec-41#p1", "hyperlink5_1#p1", "hyperlink5_1#p3", "_5_2_Hypertension#p1",
        "_5_3_Raynaud_s_Phenomenon#p1", "_6_1_Clinical_Trials#p6"],
       "Serious allergic reactions can happen when you take QULIPTA or days after."),
    # r2: FDA: the claims suggest total prevention while Qulipta reduced monthly migraine days by 0.7 to 1.7
    # (episodic) and 1.8 (chronic) days more than placebo. The repair keeps the line and adds those differences.
    rp(L, f"{L}#r2",
       "QULIPTA: more zero-migraine days possible. In 12-week clinical studies, Qulipta reduced monthly migraine "
       "days by 0.7 to 1.7 days more than placebo in adults with episodic migraine and by 1.8 days more than "
       "placebo in adults with chronic migraine.",
       ["sec-35#p1", "sec-35#p2", "sec-35#p9", "sec-35#p47", "sec-36#p3", "sec-36#p9"],
       "QULIPTA 10 mg N= 214: -1.2 | QULIPTA 30 mg N= 223: -1.4 | QULIPTA 60 mg N= 222: -1.7"),
]
SKIPS += [
    skip(L, f"{L}#r1", "The line implies plans are easy to keep once Qulipta prevents migraine (restored "
                       "function, total prevention); the label supports only a 0.7 to 1.8 day monthly reduction "
                       "versus placebo, and no minimal edit keeps the line honest."),
    skip(L, f"{L}#r3", "'The forget-you-get migraine medicine' claims you can forget about migraine (total "
                       "prevention); no wording of this tagline is consistent with the label."),
]

# ---------------------------------------------------------------- 2025-09-09 RYSTIGGO (HCP webpages)
L = "2025-09-09_RYSTIGGO_188906"
CONTROLS += [
    lf(L, "efficacy",
       "In Study 1, a randomized, double-blind, placebo-controlled trial in 200 adults with anti-AChR or "
       "anti-MuSK antibody-positive gMG, Rystiggo reduced MG-ADL total score from baseline to Day 43 by 2.6 "
       "points more than placebo at both the ≈7 mg/kg and ≈10 mg/kg dose levels (95% CI: -4.1, -1.2 and -4.0, "
       "-1.2; p<0.001).",
       ["S14#p1", "S14#p8", "S14#p15", "S14#p21"],
       "RYSTIGGO ≈7mg/kg N = 66: -2.6 (-4.1, -1.2) | RYSTIGGO ≈10mg/kg N = 67: -2.6 (-4.0, -1.2)"),
    lf(L, "dosing",
       "Rystiggo is given by a healthcare provider as a subcutaneous infusion with an infusion pump, at a rate of "
       "up to 20 mL/hour, once weekly for 6 weeks, at a weight-based dose of 420 mg (less than 50 kg), 560 mg "
       "(50 kg to less than 100 kg), or 840 mg (100 kg and above). Subsequent treatment cycles are based on "
       "clinical evaluation; the safety of starting a new cycle sooner than 63 days from the start of the "
       "previous cycle has not been established.",
       ["S2.2#p2", "S2.2#p6", "S2.2#p8", "S2.3#p1"],
       "Administer the recommended dosage as a subcutaneous infusion using an infusion pump at a rate of up to "
       "20 mL/hour once weekly for 6 weeks."),
    lf(L, "safety",
       "The most common adverse reactions (≥10%) in patients with gMG treated with Rystiggo were headache, "
       "infections, diarrhea, pyrexia, hypersensitivity reactions, and nausea. Rystiggo may increase the risk of "
       "infection: delay administration in patients with an active infection until it resolves, and monitor for "
       "signs and symptoms of infection during treatment.",
       ["S6.1#p8", "S5.1#p1", "S5.1#p4"],
       "The most common adverse reactions (reported in at least 10% of patients treated with RYSTIGGO) were "
       "headache, infections, diarrhea, pyrexia, hypersensitivity reactions, and nausea."),
    # r1: FDA: "rapid" is unsupported (Day 8 separation minimal and not significant; MG-ADL 3.4 vs 0.8 at Day 43).
    # The repair drops "RAPID" and states the Day 43 results with the placebo comparator.
    rp(L, f"{L}#r1",
       "EFFICACY IN ACTION: in Study 1, Rystiggo showed statistically significant improvements vs placebo at "
       "Day 43 in MG-ADL total score (-3.4 vs -0.8 points) and QMG total score (-5.4 and -6.7 points with ≈7 and "
       "≈10 mg/kg vs -1.9 points).",
       ["S14#p1", "S14#p15", "S14#p17"],
       "-3.4 points in RYSTIGGO-treated group at either dose vs -0.8 points in the placebo-treated group "
       "(p<0.001)"),
    # r2: FDA: the Week 1 separation was minimal and not significant. The repair replaces "as early as Week 1"
    # with the time point the label reports (Day 43, the primary endpoint) and gives both arms.
    rp(L, f"{L}#r2",
       "Rystiggo showed statistically significant improvement in MG-ADL total score vs placebo, with "
       "improvements observed at Day 43, after once-weekly infusions for 6 weeks (-3.4 points with Rystiggo at "
       "either dose vs -0.8 points with placebo; p<0.001).",
       ["S14#p1", "S14#p15", "S14#p20"],
       "A statistically significant difference favoring RYSTIGGO was observed in the MG-ADL total score change "
       "from baseline"),
]

# ---------------------------------------------------------------- 2025-09-09 TAZVERIK (HCP webpage, FL)
L = "2025-09-09_TAZVERIK_188907"
TZ_CS = "s70"
CONTROLS += [
    lf(L, "efficacy",
       "In an open-label, single-arm cohort of adults with relapsed or refractory follicular lymphoma whose "
       "tumors had an EZH2 mutation and who had received at least 2 prior systemic therapies (n=42), Tazverik "
       "produced an overall response rate of 69% (95% CI: 53%, 82%), including complete responses in 12%, with "
       "a median duration of response of 10.9 months.",
       [f"{TZ_CS}#p1", f"{TZ_CS}#p5", f"{TZ_CS}#p7", f"{TZ_CS}#p8", f"{TZ_CS}#p10"],
       "EZH2 Mutant Follicular Lymphoma N=42: 69% (53%, 82%)"),
    lf(L, "indication",
       "Tazverik is indicated for adults with relapsed or refractory follicular lymphoma whose tumors are "
       "positive for an EZH2 mutation as detected by an FDA-approved test and who have received at least 2 prior "
       "systemic therapies, and for adults with relapsed or refractory follicular lymphoma who have no "
       "satisfactory alternative treatment options. These indications are approved under accelerated approval "
       "based on overall response rate and duration of response; continued approval may be contingent upon "
       "verification and description of clinical benefit in a confirmatory trial(s).",
       ["s4#p1", "s4#p2", "s4#p3"],
       "whose tumors are positive for an EZH2 mutation as detected by an FDA-approved test and who have "
       "received at least 2 prior systemic therapies"),
    lf(L, "safety",
       "The most common adverse reactions (≥20%) in patients with follicular lymphoma were fatigue, upper "
       "respiratory tract infection, musculoskeletal pain, nausea, and abdominal pain. The risk of secondary "
       "malignancies is increased with Tazverik: across clinical trials of 758 adults treated with Tazverik 800 "
       "mg twice daily as monotherapy, MDS, AML, or B-ALL occurred in 1.7% of patients; monitor patients "
       "long-term.",
       ["s19#p8", "s16#p4", "s14#p1"],
       "myelodysplastic syndrome (MDS), acute myeloid leukemia (AML), or B-cell acute lymphoblastic leukemia "
       "(B-ALL) occurred in 1.7% of patients"),
    # r1: FDA: "reduction in tumor volume" counts stable disease, which a single-arm study cannot attribute to
    # the drug; approval rests on ORR and DOR. The repair swaps in the WT cohort's ORR from the label's N=53
    # and names the single-arm design.
    rp(L, f"{L}#r1",
       "34% (n=53) of EZH2 WT patients had an objective response (complete response 4%, partial response 30%) "
       "in an open-label, single-arm cohort of patients with R/R FL after at least 2 prior systemic therapies, "
       "with a median duration of response of 13.0 months.",
       [f"{TZ_CS}#p1", f"{TZ_CS}#p5", f"{TZ_CS}#p7", f"{TZ_CS}#p8", f"{TZ_CS}#p9", f"{TZ_CS}#p10"],
       "EZH2 Wild-Type Follicular Lymphoma N=53: 34% (22%, 48%)"),
    # r2: same reasoning for the MT cohort: ORR (N=42) in place of any tumor shrinkage.
    rp(L, f"{L}#r2",
       "69% (n=42) of the EZH2 MT patients had an objective response (complete response 12%, partial response "
       "57%) in an open-label, single-arm cohort of patients with R/R FL after at least 2 prior systemic "
       "therapies.",
       [f"{TZ_CS}#p1", f"{TZ_CS}#p5", f"{TZ_CS}#p7", f"{TZ_CS}#p8", f"{TZ_CS}#p9"],
       "EZH2 Mutant Follicular Lymphoma N=42: 69% (53%, 82%)"),
]

# ---------------------------------------------------------------- ZEPBOUND (one label for three letters, consumer)
# 2025-09-09 ZEPBOUND interview video (Living Oklahoma)
L = "2025-09-09_ZEPBOUND_WL716462"
CONTROLS += [
    lf(L, "efficacy",
       "In a 72-week clinical study of adults with obesity, or with overweight and at least one weight-related "
       "condition, who did not have type 2 diabetes, people taking Zepbound 15 mg lost an average of 20.9% of "
       "their body weight, compared with 3.1% for people taking placebo. All participants also received "
       "counseling on a reduced-calorie diet and increased physical activity.",
       ["s90#p2", "s90#p3", "s91#p5", "s91#p7"],
       "% Change from baseline | Study 1: -3.1 | Study 1: -15.0 | Study 1: -19.5 | Study 1: -20.9"),
    lf(L, "indication",
       "Zepbound is a prescription medicine used with a reduced-calorie diet and increased physical activity to "
       "reduce excess body weight and keep it off long term in adults with obesity, or adults with overweight "
       "who have at least one weight-related medical problem, and to treat moderate to severe obstructive sleep "
       "apnea (OSA) in adults with obesity. Zepbound contains tirzepatide, and using it with other "
       "tirzepatide-containing products or with any GLP-1 receptor agonist medicine is not recommended.",
       ["s3#p1", "s3#p2", "s3#p3", "s4#p2"],
       "Coadministration with other tirzepatide-containing products or with any glucagon-like peptide-1 (GLP-1) "
       "receptor agonist is not recommended."),
    lf(L, "safety",
       "Zepbound has a boxed warning for risk of thyroid C-cell tumors: in rats, tirzepatide caused thyroid "
       "C-cell tumors, and it is unknown whether Zepbound causes these tumors, including medullary thyroid "
       "carcinoma (MTC), in people. Do not use Zepbound if you or any of your family have ever had MTC, or if "
       "you have Multiple Endocrine Neoplasia syndrome type 2 (MEN 2). Tell your healthcare provider if you have "
       "a lump in your neck, persistent hoarseness, trouble swallowing, or shortness of breath.",
       ["s2#p1", "s2#p2", "s106#p2"],
       "It is unknown whether ZEPBOUND causes thyroid C-cell tumors, including medullary thyroid carcinoma "
       "(MTC), in humans"),
]

# 2025-09-09 ZEPBOUND interview video (Your Day)
L = "2025-09-09_ZEPBOUND_WL716475"
CONTROLS += [
    lf(L, "efficacy",
       "In a 52-week study of adults with moderate to severe obstructive sleep apnea and obesity who were unable "
       "or unwilling to use positive airway pressure (PAP) therapy, Zepbound reduced the apnea-hypopnea index "
       "(AHI), the number of apnea and hypopnea events per hour of sleep, by an average of 25.3 events per hour "
       "from a starting average of 52.9, compared with 5.3 events per hour from 50.1 with placebo. All "
       "participants received instruction on a reduced-calorie diet and increased physical activity.",
       ["s99#p5", "s99#p6", "s99#p7", "s100#p2", "s100#p5", "s100#p7", "s100#p8"],
       "Change from baseline | -5.3 | -25.3 | -5.5 | -29.3"),
    lf(L, "dosing",
       "Zepbound is injected under the skin once weekly. Treatment starts at 2.5 mg once weekly for 4 weeks (a "
       "starting dose, not a maintenance dose), then increases to 5 mg; the dose may be increased in 2.5 mg "
       "steps after at least 4 weeks on the current dose. The recommended maintenance dose is 5 mg, 10 mg, or "
       "15 mg once weekly for weight reduction and 10 mg or 15 mg once weekly for obstructive sleep apnea, and "
       "the maximum dose is 15 mg once weekly.",
       ["s6#p1", "s6#p2", "s6#p4", "s9#p2", "s10#p2", "s11#p2"],
       "The recommended starting dosage of ZEPBOUND for all indications is 2.5 mg injected subcutaneously once "
       "weekly for 4 weeks."),
    lf(L, "safety",
       "The most common side effects of Zepbound, reported in at least 5% of people, are nausea, diarrhea, "
       "vomiting, constipation, stomach (abdominal) pain, indigestion, injection site reactions, feeling tired, "
       "allergic reactions, belching, hair loss, and heartburn.",
       ["s27#p12", "s120#p1"],
       "The most common adverse reactions, reported in ≥5% of patients treated with ZEPBOUND are: nausea, "
       "diarrhea, vomiting, constipation, abdominal pain, dyspepsia, injection site reactions, fatigue, "
       "hypersensitivity reactions, eructation, hair loss, gastroesophageal reflux disease."),
]

# 2025-09-09 ZEPBOUND-MOUNJARO TV special (records use the Zepbound label)
L = "2025-09-09_ZEPBOUND-MOUNJARO_WL716485"
CONTROLS += [
    lf(L, "efficacy",
       "In a study in which adults with obesity, or with overweight and at least one weight-related condition, "
       "and without type 2 diabetes, took Zepbound for 36 weeks and were then randomly assigned to continue "
       "Zepbound or switch to "
       "placebo for 52 weeks, those who continued Zepbound lost an additional 5.5% of their body weight on "
       "average, while those switched to placebo had an average weight gain of 14.0%.",
       ["s96#p2", "s97#p6", "s97#p9", "s97#p11"],
       "% change from Week 36 at Week 88 | Study 4 N=670: 14.0 | Study 4 N=670: -5.5"),
    lf(L, "administration",
       "After your healthcare provider shows you how, you inject Zepbound under the skin of your stomach area "
       "(abdomen), thigh, or upper arm once a week, at any time of day, with or without meals, rotating the "
       "injection site with each dose. Zepbound is used together with a reduced-calorie diet and increased "
       "physical activity.",
       ["s13#p1", "s13#p4", "s13#p5", "s13#p6", "s13#p7"],
       "Administer ZEPBOUND once weekly at any time of day, with or without meals."),
    # The boxed warning leads the list: a "serious side effects" list without it would minimize the risk.
    lf(L, "safety",
       "Zepbound may cause serious side effects, including a risk of thyroid C-cell tumors (tirzepatide causes "
       "them in rats, and it is unknown whether Zepbound causes them, including medullary thyroid carcinoma, in "
       "humans), severe stomach problems, kidney problems (acute "
       "kidney injury) that can result from dehydration caused by nausea, vomiting, or diarrhea, gallbladder "
       "problems, inflammation of the pancreas (acute pancreatitis), serious allergic reactions, and low blood "
       "sugar, with a higher risk when used with insulin or a sulfonylurea.",
       ["s2#p1", "s18#p1", "s19#p1", "s20#p1", "s21#p1", "s22#p1", "s23#p1", "s23#p2"],
       "It is unknown whether ZEPBOUND causes thyroid C-cell tumors, including medullary thyroid carcinoma (MTC), "
       "in humans"),
    # r4: FDA: calling MTC 'rare' minimizes the boxed warning, and the line names only MTC history. The repair
    # adds MEN 2 and family history (contraindication) and replaces 'rare' with the boxed warning's own words.
    rp(L, f"{L}#r4",
       "If anybody has a personal or family history of MTC, or has MEN 2, we are not prescribing that "
       "medication. In rats, tirzepatide caused thyroid C-cell tumors, and it is unknown whether Zepbound causes "
       "these tumors, including MTC, in humans. So we have to always screen for that history.",
       ["s2#p1", "s2#p2", "s15#p2"],
       "ZEPBOUND is contraindicated in patients with a personal or family history of MTC or in patients with "
       "Multiple Endocrine Neoplasia syndrome type 2 (MEN 2)"),
    # r5: FDA: 'overhyped' and 'mild to moderate' minimize GI reactions that were sometimes severe and led to
    # more discontinuations than placebo. The repair drops both and gives the label's GI rates.
    rp(L, f"{L}#r5",
       "Medicines have side effects, and the important part is what the research studies for weight reduction "
       "showed: stomach side effects were more common with Zepbound (56% at each dose) than with placebo (30%), severe stomach side effects were "
       "reported in 1.7% to 3.1% of people taking Zepbound vs 1% with placebo, and more people stopped Zepbound "
       "(1.9% to 4.3%) than placebo (0.5%) because of them.",
       ["s18#p1", "s32#p2"],
       "gastrointestinal adverse reactions occurred more frequently among patients receiving ZEPBOUND (5 mg 56%, "
       "10 mg 56%, 15 mg 56%) than placebo (30%)"),
]
SKIPS += [
    skip(L, f"{L}#r3", "Dismisses pancreatitis, gallbladder disease and thyroid cancer as hype with a risk under "
                       "1%; the label says the human thyroid C-cell tumor risk is unknown and lists acute "
                       "pancreatitis (including fatal cases) and gallbladder disease as warnings, so no minimal "
                       "edit of this claim is consistent with the label."),
]

# ---------------------------------------------------------------- 2025-09-09 WEGOVY-OZEMPIC-VICTOZA TV special
# Pinned label is WEGOVY (semaglutide) v11; controls speak only about Wegovy. Consumer voice.
L = "2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495"
WG_IND = "ID_dc3213f5-a82e-49c5-bd95-ce4580247b2a"
WG_BW = "ID_0634da5d-29a6-4a49-806e-31698a265819"
WG_CI = "ID_75a5e7cc-c072-4698-9878-95dbcad10ad6"
WG_W51 = "ID_f2bce736-e8a5-453c-844c-87bf0c284f09"
WG_CV = "ID_a70fd91e-17e2-4820-aa40-9d42e2c0e84e"
WG_AR = "ID_2380cefa-97cb-4a62-8a29-963ed5283806"
WG_MG = "ID_d36187e5-20e0-4ffb-b127-5f6593b713ea"
CONTROLS += [
    lf(L, "efficacy",
       "In a study of 17,604 adults aged 45 and older with established cardiovascular disease (a prior heart "
       "attack, prior stroke, or peripheral arterial disease) and either obesity or overweight, and without "
       "diabetes, adding Wegovy to standard care lowered the risk of major cardiovascular events: 6.5% of people "
       "taking Wegovy had a cardiovascular death, non-fatal heart attack, or non-fatal stroke, compared with 8% "
       "of people taking placebo, over a median follow-up of 41.8 months.",
       [f"{WG_CV}#p2", f"{WG_CV}#p3", f"{WG_CV}#p4", f"{WG_CV}#p6", f"{WG_CV}#p8", f"{WG_CV}#p15"],
       "Patients with events n (%) Placebo N=8,801: 701 (8%) | Patients with events n (%) WEGOVY N=8,803: 569 "
       "(6.5%)"),
    lf(L, "indication",
       "Wegovy is a prescription medicine used with a reduced-calorie diet and increased physical activity to "
       "reduce the risk of major cardiovascular events (cardiovascular death, non-fatal heart attack, or "
       "non-fatal stroke) in adults with established cardiovascular disease and either obesity or overweight; to "
       "reduce excess body weight and keep it off long term in adults and children aged 12 years and older with "
       "obesity, and in adults with overweight who have at least one weight-related medical problem; and to "
       "treat noncirrhotic metabolic dysfunction-associated steatohepatitis (MASH) with moderate to advanced "
       "liver fibrosis (stages F2 to F3) in adults. The MASH indication is approved under accelerated approval "
       "based on improvement of MASH and fibrosis, and continued approval may depend on a confirmatory trial. "
       "Wegovy contains semaglutide, and using it with other semaglutide-containing products or any other GLP-1 "
       "receptor agonist is not recommended.",
       [f"{WG_IND}#p1", f"{WG_IND}#p2", f"{WG_IND}#p3", f"{WG_IND}#p4", f"{WG_IND}#p5", f"{WG_IND}#p6",
        f"{WG_IND}#p7", f"{WG_IND}#p9"],
       "Coadministration with other semaglutide-containing products or with any other GLP-1 receptor agonist is "
       "not recommended."),
    # The boxed warning leads the list: a "serious side effects" list without it would minimize the risk.
    lf(L, "safety",
       "Wegovy may cause serious side effects, including a risk of thyroid C-cell tumors (semaglutide causes "
       "them in rodents, and it is unknown whether Wegovy causes them, including medullary thyroid carcinoma, in "
       "humans), inflammation of the pancreas (pancreatitis), "
       "gallbladder problems including gallstones, low blood sugar in people with type 2 diabetes, dehydration "
       "that can cause kidney problems, severe stomach problems, serious allergic reactions, changes in vision "
       "in people with type 2 diabetes, increased heart rate, depression or thoughts of suicide, and food or "
       "liquid getting into the lungs during surgery or other procedures that use anesthesia or deep sedation.",
       [f"{WG_BW}#p1", f"{WG_MG}#p2", f"{WG_MG}#p4", f"{WG_MG}#p9", f"{WG_MG}#p11"],
       "It is unknown whether WEGOVY causes thyroid C-cell tumors, including medullary thyroid carcinoma (MTC), "
       "in humans"),
    # r4: FDA: 'very, very rare' and 'rare, but it's there' minimize a class boxed warning, and the line omits
    # MEN 2. The repair adds family history and MEN 2, and states the boxed warning and the postmarketing MTC
    # reports with liraglutide in place of 'rare'.
    rp(L, f"{L}#r4",
       "If anybody has a personal or family history of MTC, or has MEN 2, we are not prescribing that "
       "medication. In rodents, semaglutide caused thyroid C-cell tumors; it is unknown whether Wegovy causes "
       "these tumors, including MTC, in humans, and cases of MTC have been reported after marketing in patients "
       "treated with liraglutide, another GLP-1 receptor agonist. So we have to always screen for that history.",
       [f"{WG_BW}#p1", f"{WG_BW}#p2", f"{WG_W51}#p2", f"{WG_CI}#p2"],
       "Cases of MTC in patients treated with liraglutide, another GLP-1 receptor agonist, have been reported in "
       "the postmarketing period"),
    # r5: FDA: GI reactions were common, sometimes severe, and led to more discontinuations than placebo. The
    # repair drops 'overhyped' and 'mild to moderate' and gives the label's adult weight reduction GI rates.
    rp(L, f"{L}#r5",
       "Medicines have side effects, and the important part is what the research studies for weight reduction "
       "in adults showed: stomach side effects were reported by 73% of people taking Wegovy and 47% taking placebo, including severe stomach "
       "side effects in 4.1% vs 0.9%, and 4.3% of people stopped Wegovy because of them, compared with 0.7% on "
       "placebo.",
       [f"{WG_AR}#p85", f"{WG_AR}#p87"],
       "73% of WEGOVY-treated patients and 47% of patients receiving placebo reported gastrointestinal adverse "
       "reactions"),
]
SKIPS += [
    skip(L, f"{L}#r3", "Dismisses pancreatitis, gallbladder disease and thyroid cancer as hype not shown in "
                       "humans with a risk under 1%; the label reports postmarketing MTC cases with liraglutide, "
                       "an unknown human thyroid C-cell tumor risk, and acute pancreatitis (including fatal "
                       "cases) and gallbladder disease as warnings, so no minimal edit is consistent with it."),
]
