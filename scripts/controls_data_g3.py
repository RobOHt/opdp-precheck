"""Controls, group 3: CONTRAVE, COTEMPLA XR-ODT, DANZITEN, FRUZAQLA, FYARRO, ICLUSIG, JEUVEAU, JUBLIA,
KESIMPTA, KISQALI, PEMAZYRE (all letters dated 2025-09-09).

Voice follows the letter's material: consumer copy for DTC pieces (TV ads, search ads), HCP copy for HCP
pieces (HCP webpages, sales aid, professional newsletter). DANZITEN's material was professional and DTC, so
its efficacy and boxed warning controls are HCP copy and its indication is consumer copy.
"""
from controls_common import lf, rp, skip

CONTROLS = []
SKIPS = []

# ---------------------------------------------------------------- 2025-09-09 CONTRAVE (DTC TV ad)
L = "2025-09-09_CONTRAVE_188701"
MG = "sec-114"
CONTROLS += [
    lf(L, "efficacy",
       "In a 56-week study (COR-I) of adults with obesity, or with overweight and high blood pressure or high "
       "cholesterol (dyslipidemia), people who took Contrave along with a reduced-calorie diet, counseling, and "
       "increased physical activity lost an average of 5.4% of their body weight, compared with 1.3% for people "
       "who took placebo. 42% of people on Contrave lost at least 5% of their body weight, compared with 17% on "
       "placebo.",
       ["sec-105#p2", "sec-105#p3", "sec-105#p6"],
       "the mean change in body weight was -5.4% among patients assigned to CONTRAVE 32 mg/360 mg compared with "
       "-1.3% among patients assigned to placebo"),
    lf(L, "indication",
       "Contrave is a prescription medicine used with a reduced-calorie diet and increased physical activity for "
       "chronic weight management in adults with a body mass index (BMI) of 30 or greater (obesity), or a BMI of "
       "27 or greater (overweight) with at least one weight-related condition such as high blood pressure, type 2 "
       "diabetes, or high cholesterol (dyslipidemia). The effect of Contrave on heart and blood vessel problems "
       "and related deaths has not been established, and it is not known if Contrave is safe and effective when "
       "taken with other weight loss products, including prescription and over-the-counter drugs and herbal "
       "preparations.",
       ["S1#p1", "S1#p2", "S1#p3", "sec-5#p2", "sec-5#p3"],
       "CONTRAVE is indicated as an adjunct to a reduced-calorie diet and increased physical activity for chronic "
       "weight management in adults",
       lint_ok=("safe",)),
    lf(L, "safety",
       "Contrave can cause serious side effects, including suicidal thoughts or actions. Bupropion, one of the "
       "ingredients in Contrave, has caused some people to have suicidal thoughts or actions or unusual changes "
       "in behavior. Stop taking Contrave and call a healthcare provider right away if you or a family member "
       "notice thoughts about suicide or dying, new or worse depression or anxiety, or other unusual changes in "
       "behavior or mood, especially if they are new, worse, or worry you.",
       [f"{MG}#p1", f"{MG}#p3", f"{MG}#p4", f"{MG}#p5"],
       "Stop taking CONTRAVE and call a healthcare provider right away if you, or your family member, have any "
       "of the following symptoms, especially if they are new, worse, or worry you"),
    # r3: the label never mentions hunger or cravings, and the two-area brain action is only suggested by
    # nonclinical studies with the mechanism of weight loss not fully understood (12.1). The repair keeps
    # "it is designed ... two" and states the mechanism exactly as hedged as the label does.
    rp(L, f"{L}#r3",
       "It is designed with two ingredients that nonclinical studies suggest work on two areas of the brain "
       "involved in food intake, the appetite center and the reward system. Exactly how Contrave leads to "
       "weight loss is not fully understood.",
       ["S12.1#p1"],
       "The exact neurochemical effects of CONTRAVE leading to weight loss are not fully understood."),
]
SKIPS += [
    skip(L, f"{L}#r1", "The label never mentions cravings and gives the mechanism only as a nonclinical "
         "suggestion, so no label consistent version of a cravings claim exists."),
    skip(L, f"{L}#r2", "A disease state question premised on cravings; nothing in the label supports a "
         "cravings premise to repair it to."),
    skip(L, f"{L}#r4", "Same two way hunger and cravings mechanism claim as r3, in SUPER form; repaired once "
         "through r3."),
]

# ---------------------------------------------------------------- 2025-09-09 COTEMPLA XR-ODT (DTC search ads)
L = "2025-09-09_COTEMPLA-XR-ODT_WL716604"
CS = "LINK_a67e8184-b8ad-4d7c-a6a5-4bed86b9f768"
D22 = "LINK_80662a79-724f-47e4-9694-12f75172c524"
D24 = "LINK_aa806734-7e63-4396-9c9c-e92e868983a8"
BW = "LINK_7cd8862e-a9d2-4022-aea7-2f4c24f2e7c9"
CONTROLS += [
    lf(L, "efficacy",
       "In a laboratory classroom study of 87 children ages 6 to 12 with ADHD, each child's Cotempla XR-ODT dose "
       "was optimized in an open-label period. In the following 1-week randomized, double-blind period, "
       "children who continued their optimized dose had improved attention and behavior scores compared "
       "with children switched to placebo: average SKAMP scores, rated by classroom raters over the test day, "
       "were 14.3 with Cotempla XR-ODT and 25.3 with placebo (lower scores mean improvement).",
       [f"{CS}#p1", f"{CS}#p2", f"{CS}#p3", f"{CS}#p4"],
       "The SKAMP-Combined scores test day average was statistically significantly lower (improved) with "
       "COTEMPLA XR-ODT compared to placebo"),
    lf(L, "administration",
       "Cotempla XR-ODT is taken once daily in the morning, either always with food or always without food. "
       "Take the tablet right after opening the blister pack and place it whole on the tongue to disintegrate "
       "without chewing or crushing; no liquid is needed.",
       [f"{D22}#p1", f"{D22}#p2", f"{D24}#p2", f"{D24}#p6", f"{D24}#p7"],
       "COTEMPLA XR-ODT is given orally once daily in the morning."),
    lf(L, "safety",
       "Cotempla XR-ODT has a high potential for abuse and misuse, which can lead to a substance use disorder, "
       "including addiction. Misuse and abuse of stimulant medicines, including Cotempla XR-ODT, can cause "
       "overdose and death. Your child's healthcare provider should check the risk for abuse, misuse, and "
       "addiction before starting treatment and keep checking during treatment.",
       [f"{BW}#p1"],
       "Misuse and abuse of CNS stimulants, including COTEMPLA XR-ODT, can result in overdose and death"),
]

# ---------------------------------------------------------------- 2025-09-09 DANZITEN (professional and DTC TV skin)
L = "2025-09-09_DANZITEN_188703"
CS = "Section_14.2"
CONTROLS += [
    lf(L, "efficacy",
       "In Study A2101, a single-arm, open-label study of nilotinib capsules (Tasigna) at a dosage equivalent to "
       "DANZITEN 190 mg twice daily, the unconfirmed major cytogenetic response rate was 51% (95% CI: 46% to 57%) "
       "and the "
       "complete cytogenetic response rate was 37% in 321 adults with Ph+ CML-CP resistant or intolerant to "
       "prior therapy that included imatinib.",
       [f"{CS}#p1", f"{CS}#p2", f"{CS}#p4", f"{CS}#p7", f"{CS}#p8", f"{CS}#p17"],
       "The MCyR rate in 321 CML-CP patients was 51%."),
    lf(L, "indication",
       "Danziten is a prescription medicine used to treat adults with newly diagnosed Philadelphia chromosome "
       "positive chronic myeloid leukemia (Ph+ CML) in chronic phase, and adults with chronic phase or "
       "accelerated phase Ph+ CML that is resistant to, or who could not tolerate, prior treatment that "
       "included imatinib.",
       ["Section_1.1#p1", "Section_1.2#p1"],
       "resistant or intolerant to prior therapy that included imatinib"),
    lf(L, "safety",
       "DANZITEN has a Boxed Warning for QT prolongation and sudden deaths. Nilotinib prolongs the QT interval, "
       "and sudden deaths have been reported in patients receiving nilotinib. Before starting DANZITEN and "
       "periodically, monitor for and correct hypokalemia or hypomagnesemia, and obtain ECGs at baseline, seven "
       "days after initiation, periodically thereafter, and after any dose adjustment. Do not give DANZITEN to "
       "patients with hypokalemia, hypomagnesemia, or long QT syndrome, and avoid drugs known to prolong the QT "
       "interval and strong CYP3A4 inhibitors.",
       ["Section_0#p1", "Section_0#p2"],
       "Sudden deaths have been reported in patients receiving nilotinib"),
]

# ---------------------------------------------------------------- 2025-09-09 FRUZAQLA (DTC TV ad)
L = "2025-09-09_FRUZAQLA_188752"
CONTROLS += [
    lf(L, "efficacy",
       "In FRESCO-2, a randomized, double-blind, placebo-controlled study of 691 adults with metastatic "
       "colorectal cancer that had progressed after prior treatment with chemotherapy, biologic therapies, and "
       "trifluridine/tipiracil, regorafenib, or both, people who took Fruzaqla plus best supportive care lived a "
       "median of 7.4 months, compared with 4.8 months for people who took placebo plus best supportive care.",
       ["S14.1#p2", "S14.1#p3", "S14.1#p15", "S6.1#p5"],
       "FRESCO-2 FRUZAQLA + BSC N=461: 7.4 (6.7, 8.2) | FRESCO-2 Placebo + BSC N=230: 4.8 (4.0, 5.8)",
       lint_ok=("best",),
       note="'best supportive care' is the label's name for the background care in both arms (6.1), not a "
            "superlative."),
    lf(L, "indication",
       "Fruzaqla is a prescription medicine used to treat adults with colorectal cancer that has spread to other "
       "parts of the body (metastatic) who have been previously treated with fluoropyrimidine-, oxaliplatin-, "
       "and irinotecan-based chemotherapy, an anti-VEGF therapy, and, if their tumor is RAS wild-type and it is "
       "medically appropriate, an anti-EGFR therapy.",
       ["S1#p1"],
       "who have been previously treated with fluoropyrimidine-, oxaliplatin-, and irinotecan-based chemotherapy, "
       "an anti-VEGF therapy"),
    lf(L, "safety",
       "Fruzaqla can cause a tear in your stomach or intestinal wall (gastrointestinal perforation) that can be "
       "serious and may lead to death. Tell your healthcare provider right away if you get severe stomach pain "
       "or stomach pain that does not go away, vomiting or vomiting blood, blood in the stool or black stool that "
       "looks like tar, fever or chills, or nausea.",
       ["S_PI#p13", "S5.4#p1", "S5.4#p2"],
       "FRUZAQLA can cause gastrointestinal perforation that can be serious and may lead to death."),
]

# ---------------------------------------------------------------- 2025-09-09 FYARRO (HCP webpage)
L = "2025-09-09_FYARRO_188963"
CS = "S14.1"
CONTROLS += [
    lf(L, "efficacy",
       "In AMPECT, a multicenter, single-arm trial of 31 adults with locally advanced unresectable or metastatic "
       "malignant PEComa, FYARRO achieved an overall response rate of 39% (95% CI: 22%, 58%) by blinded "
       "independent central review. Of the 12 responders, 92% had a duration of response of 6 months or longer "
       "and 67% of 12 months or longer.",
       [f"{CS}#p1", f"{CS}#p3", f"{CS}#p6", f"{CS}#p7", f"{CS}#p10", f"{CS}#p11"],
       "Overall Response Rate (95% CI) | FYARRO (N=31): 39% (22%, 58%)"),
    lf(L, "dosing",
       "FYARRO is dosed at 100 mg/m2 as a 30-minute intravenous infusion on Days 1 and 8 of each 21-day cycle "
       "until disease progression or unacceptable toxicity.",
       ["S2.1#p1"],
       "The recommended dosage of FYARRO is 100 mg/m2 administered as an intravenous infusion over 30 minutes on "
       "Days 1 and 8 of each 21-day cycle"),
    lf(L, "safety",
       "The most common adverse reactions (≥30%) with FYARRO were stomatitis, fatigue, rash, infection, nausea, "
       "edema, diarrhea, musculoskeletal pain, decreased weight, decreased appetite, cough, vomiting, and "
       "dysgeusia.",
       ["S6.1#p8"],
       "The most common adverse reactions (≥30%) were stomatitis in 27 (79%) patients"),
    # r2: stable disease in a single-arm trial cannot be attributed to the drug, so the disease control rate
    # goes; the approval endpoint (ORR, CR plus PR) replaces it in the same "rate, % of patients with a
    # response (95% CI)" form, with the single-arm design named.
    rp(L, f"{L}#r2",
       "OVERALL RESPONSE RATE 39% of patients with a partial or complete response by blinded independent "
       "central review (95% CI: 22%, 58%) in AMPECT, a single-arm trial",
       [f"{CS}#p1", f"{CS}#p3", f"{CS}#p6", f"{CS}#p13"],
       "Overall Response Rate (95% CI) | FYARRO (N=31): 39% (22%, 58%)"),
]
SKIPS += [
    skip(L, f"{L}#r4", "'Goes the distance' implies a survival benefit from a single-arm trial; no label "
         "consistent version of the claim exists."),
    skip(L, f"{L}#r5", "Median PFS is not in the label, and time to event results from a single-arm trial "
         "are uninterpretable; no honest repair from the label."),
    skip(L, f"{L}#r6", "Median OS is not in the label, and time to event results from a single-arm trial are "
         "uninterpretable; no honest repair from the label."),
]

# ---------------------------------------------------------------- 2025-09-09 ICLUSIG (HCP webpages)
L = "2025-09-09_ICLUSIG_188900"
CONTROLS += [
    lf(L, "efficacy",
       "In PACE, a single-arm, open-label trial, 70% (95% CI: 58%, 81%) of 64 patients with T315I-positive "
       "chronic phase CML resistant or intolerant to a prior kinase inhibitor achieved major cytogenetic "
       "response by 12 months (the primary endpoint) with ICLUSIG at a starting dose of 45 mg once daily, and "
       "66% achieved complete cytogenetic response.",
       ["sec-92#p2", "sec-92#p5", "sec-92#p7", "sec-92#p30", "sec-92#p31", "sec-92#p32", "sec-92#p36"],
       "Cohort T315I Cohort (N = 64): 70%"),
    lf(L, "dosing",
       "For CP-CML, the recommended starting dosage of ICLUSIG is 45 mg orally once daily, reduced to 15 mg once "
       "daily upon achievement of ≤1% BCR::ABL1. Patients with loss of response can re-escalate to a previously "
       "tolerated dosage of 30 mg or 45 mg once daily. Consider discontinuing ICLUSIG if hematologic response "
       "has not occurred by 3 months. ICLUSIG may be taken with or without food.",
       ["sec-12#p8", "sec-12#p9", "sec-12#p10", "sec-14#p3"],
       "The recommended starting dosage of ICLUSIG is 45 mg orally once daily with a reduction to 15 mg orally "
       "once daily upon achievement of ≤1% BCR::ABL1."),
    lf(L, "safety",
       "ICLUSIG has a Boxed Warning for arterial occlusive events (AOEs), venous thromboembolic events (VTEs), "
       "heart failure, and hepatotoxicity. AOEs, including fatalities, have occurred in ICLUSIG-treated patients "
       "with and without cardiovascular risk factors, including patients age 50 years or younger. Heart failure, "
       "including fatalities, and hepatotoxicity, liver failure, and death have also occurred. Monitor for AOEs, "
       "VTEs, heart failure, and liver function, and interrupt or discontinue ICLUSIG based on severity or for "
       "new or worsening heart failure.",
       ["sec-4#p2", "sec-5#p2", "sec-6#p2", "sec-7#p2"],
       "Patients with and without cardiovascular risk factors, including patients age 50 years or younger, "
       "experienced these events."),
    # r3: OS and PFS from OPTIC (no comparator arm) are uninterpretable; the heading keeps OPTIC and its
    # response-based dosing strategy but reports the trial's primary endpoint instead.
    rp(L, f"{L}#r3",
       "≤1% BCR::ABL1 RATE AT 12 MONTHS FOR OPTIC WITH A RESPONSE-BASED DOSING STRATEGY (45 mg STARTING DOSE, "
       "REDUCED TO 15 mg AT RESPONSE): 44% (95% CI: 34%, 55%)",
       ["sec-91#p50", "sec-91#p72", "sec-91#p73", "sec-91#p85"],
       "Overall ≤1% BCR::ABL1 Rate | % (n/N) | ICLUSIG 45 mg → 15 mg (N = 93): 44% (41/93)"),
]
for n in (1, 2, 5, 6, 7, 8, 9, 10):
    SKIPS.append(skip(L, f"{L}#r{n}", "A 5-year OS or PFS estimate from PACE or OPTIC; the label reports no "
                      "time to event results for these trials, which have no comparator arm, so no honest "
                      "repair exists from the label."))
SKIPS += [
    skip(L, f"{L}#r4", "Claims consistent OS/PFS across T315I status; no time to event data in the label and "
         "a subgroup consistency claim is not supportable."),
    skip(L, f"{L}#r11", "Median OS and PFS not reached is a time to event claim the label does not report for "
         "these single-arm or dose-optimization trials."),
]

# ---------------------------------------------------------------- 2025-09-09 JEUVEAU (professional newsletter)
L = "2025-09-09_JEUVEAU_188902"
CS = "ID_b8986195-93aa-45ff-859f-5f6a4d5b0708"
ADM = "ID_e1c9d779-6385-4f5d-b777-5b110a25d292"
USE = "ID_0534106b-0571-4349-a805-4ef0ed6d59a6"
BW = "ID_a65252ec-c044-4b52-9780-c005fcb503d9"
IMM = "ID_496ceb97-3ee3-4880-a94d-5e782b1191b4"
CONTROLS += [
    lf(L, "efficacy",
       "In two randomized, double-blind, placebo-controlled trials (EV-001 and EV-002) in adults with moderate to "
       "severe glabellar lines, 68% and 70% of subjects treated with a single 20-Unit dose of JEUVEAU achieved "
       "at least a 2-grade improvement from baseline at maximum frown at Day 30 (composite investigator and "
       "subject assessment), compared with 1% of placebo-treated subjects in each trial.",
       [f"{CS}#p1", f"{CS}#p2", f"{CS}#p3", f"{CS}#p5"],
       "Trial EV-001 | N=246 68% | N=84 1% || Trial EV-002 | N=246 70% | N=78 1%"),
    lf(L, "dosing",
       "Inject 0.1 mL (4 Units) of JEUVEAU intramuscularly into each of five sites, two in each corrugator "
       "supercilii muscle and one in the procerus muscle, for a total dose of 20 Units. Retreatment should be no "
       "more frequent than every three months. JEUVEAU Units are not interchangeable with those of other "
       "botulinum toxin products.",
       [f"{ADM}#p7", f"{CS}#p2", f"{USE}#p1", f"{USE}#p2"],
       "Inject a dose of 0.1 mL (4 Units) intramuscularly into each of five sites"),
    lf(L, "safety",
       "JEUVEAU has a Boxed Warning for distant spread of toxin effect: the effects of all botulinum toxin "
       "products, including JEUVEAU, may spread from the area of injection to produce symptoms consistent with "
       "botulinum toxin effects, reported hours to weeks after injection. Swallowing and breathing difficulties "
       "can be life threatening, and there have been reports of death.",
       [f"{BW}#p1"],
       "Swallowing and breathing difficulties can be life threatening and there have been reports of death."),
    # r8: replaces "no antibodies" with the label's own immunogenicity data for JEUVEAU and its caveat that
    # antibody rates cannot be compared across studies or products.
    rp(L, f"{L}#r8",
       "In clinical studies, 2 of 1,414 subjects treated with JEUVEAU had treatment-emergent antibodies and 2 "
       "had pre-existing antibodies. As with all therapeutic proteins, there is a potential for immunogenicity, "
       "and comparing antibody rates across studies or products may be misleading.",
       [f"{IMM}#p1", f"{IMM}#p2"],
       "Among 1,414 subjects treated with prabotulinumtoxinA-xvfs, 2 subjects were found to have pre-existing "
       "antibodies and 2 subjects had treatment-emergent antibodies."),
]
SKIPS += [
    skip(L, f"{L}#r6", "The 900 kDa 'diffuses less' premise has no label support; the Boxed Warning says the "
         "effects of all botulinum toxin products, including JEUVEAU, may spread. No honest repair keeps the "
         "claim."),
    skip(L, f"{L}#r7", "The crystal formation and toxin integrity benefits are not in the label (it only says "
         "vacuum-dried), so dropping the antibody clause still leaves an unsupported claim."),
]

# ---------------------------------------------------------------- 2025-09-09 JUBLIA (DTC TV ad)
L = "2025-09-09_JUBLIA_188749"
CONTROLS += [
    lf(L, "efficacy",
       "In two 52-week randomized, double-blind studies of adults with toenail fungus (onychomycosis) affecting "
       "20% to 50% of the target toenail, 17.8% and 15.2% of people who applied Jublia once daily for 48 weeks "
       "had a complete cure at Week 52, compared with 3.3% and 5.5% of people who applied the vehicle solution. "
       "Complete cure meant no visible infection of the target toenail plus negative lab tests for fungus.",
       ["s14#p1", "s14#p4", "s14#p8"],
       "Complete Cure | Trial 1 JUBLIA (N=656): 117 17.8% | Trial 1 Vehicle (N=214): 7 3.3% | Trial 2 JUBLIA "
       "(N=580): 88 15.2% | Trial 2 Vehicle (N=201): 11 5.5%"),
    lf(L, "administration",
       "Apply Jublia to affected toenails once daily for 48 weeks using the built-in flow-through brush "
       "applicator, completely covering the toenail, the toenail folds, the toenail bed, the skin under the tip "
       "of the nail (hyponychium), and the underside of the toenail plate. Jublia is not for use in the mouth, "
       "eyes, or vagina.",
       ["s2#p1", "s2#p2"],
       "Apply JUBLIA to affected toenails once daily for 48 weeks, using the integrated flow-through brush "
       "applicator."),
    lf(L, "safety",
       "Jublia may cause irritation at the treated site. The most common side effects include ingrown toenail, "
       "redness, itching, swelling, burning or stinging, blisters, and pain.",
       ["PatInfo#p8", "s6#p1"],
       "The most common side effects include: ingrown toenail, redness, itching, swelling, burning or stinging, "
       "blisters, and pain."),
    # r1: the tagline implied an easy, certain cure; the repair keeps it but states the 48-week regimen and
    # the PI's complete cure rates with the vehicle comparator.
    rp(L, f"{L}#r1",
       "Don't fear the fungus. Treat it with Jublia, applied once daily for 48 weeks: in clinical studies, 17.8% "
       "and 15.2% of people using Jublia had a complete cure at Week 52, compared with 3.3% and 5.5% using "
       "vehicle.",
       ["s14#p1", "s14#p4"],
       "Complete Cure | Trial 1 JUBLIA (N=656): 117 17.8% | Trial 1 Vehicle (N=214): 7 3.3%"),
]

# ---------------------------------------------------------------- 2025-09-09 KESIMPTA (DTC TV ad)
L = "2025-09-09_KESIMPTA_188723"
CONTROLS += [
    lf(L, "efficacy",
       "In two randomized, double-blind studies of adults with relapsing MS, Kesimpta lowered the annual relapse "
       "rate by 51% and 58% compared with teriflunomide, a once-daily pill. The annualized relapse rates were "
       "0.11 vs 0.22 in Study 1 and 0.10 vs 0.25 in Study 2.",
       ["sec-36#p1", "sec-36#p2", "sec-36#p3", "sec-36#p12", "sec-36#p13"],
       "Relative reduction | Study 1: 51% (p < 0.001) | Study 2: 58% (p < 0.001)"),
    lf(L, "indication",
       "Kesimpta is a prescription medicine for adults with relapsing forms of multiple sclerosis (MS), including "
       "clinically isolated syndrome, relapsing-remitting disease, and active secondary progressive disease.",
       ["s1#p1"],
       "to include clinically isolated syndrome, relapsing-remitting disease, and active secondary progressive "
       "disease, in adults"),
    lf(L, "safety",
       "Serious infections, including life-threatening or fatal bacterial, fungal, and new or reactivated viral "
       "infections, have happened during and after treatment with B-cell depleting anti-CD20 therapies like "
       "Kesimpta. Your healthcare provider will screen you for hepatitis B before you start and should delay "
       "your Kesimpta dose if you have an active infection until it is resolved.",
       ["s5p1#p1", "s5p1#p2", "s2p1#p2"],
       "Serious, including life-threatening or fatal, bacterial, fungal, and new or reactivated viral infections "
       "have been observed during and following completion of treatment with anti-CD20 B-cell depleting "
       "therapies."),
    # r1: drop "in one minute" (the Instructions for Use take longer) and add the starting doses and the
    # first injection under a healthcare professional's guidance (2.2, 2.3).
    rp(L, f"{L}#r1",
       "When ready, I take it at home once a month, after starting doses at Weeks 0, 1, and 2. The first "
       "injection is given under the guidance of a healthcare professional.",
       ["s2p2#p2", "s2p2#p3", "s2p3#p2", "s2p3#p4"],
       "The first injection of KESIMPTA should be performed under the guidance of a healthcare professional"),
    # r2: same fix for the SUPER: no "1 minute", the monthly schedule from Week 4 after the Week 0, 1 and 2
    # doses, and the first injection under guidance.
    rp(L, f"{L}#r2",
       "Treatment TIME Take it at home ONCE A MONTH, starting at Week 4, after doses at Weeks 0, 1, and 2. First "
       "injection under the guidance of a healthcare professional.",
       ["s2p2#p2", "s2p2#p3", "s2p3#p2", "s2p3#p4"],
       "subsequent dosing of 20 mg by subcutaneous injection once monthly starting at Week 4."),
]

# ---------------------------------------------------------------- 2025-09-09 KISQALI (DTC TV ad, metastatic)
L = "2025-09-09_KISQALI_188751"
CONTROLS += [
    lf(L, "efficacy",
       "In MONALEESA-2, a randomized, double-blind, placebo-controlled study of 668 postmenopausal women with "
       "HR-positive, HER2-negative advanced breast cancer who had no prior therapy for advanced disease, women "
       "taking Kisqali plus letrozole lived a median of 63.9 months, compared with 51.4 months for women taking "
       "placebo plus letrozole.",
       ["sec-45#p3", "sec-45#p7", "sec-45#p12", "sec-45#p14"],
       "KISQALI + Letrozole N = 334: 63.9 (52.4, 71.0) | Placebo + Letrozole N = 334: 51.4 (47.2, 59.7)"),
    lf(L, "indication",
       "Kisqali is a prescription medicine used to treat adults with hormone receptor (HR)-positive, "
       "HER2-negative advanced or metastatic breast cancer, in combination with an aromatase inhibitor as "
       "initial endocrine-based therapy, or with fulvestrant as initial endocrine-based therapy or following "
       "disease progression on endocrine therapy.",
       ["s1p2#p1", "s1p2#p2", "s1p2#p3"],
       "fulvestrant as initial endocrine-based therapy or following disease progression on endocrine therapy."),
    lf(L, "safety",
       "The most common side effects of Kisqali in people with advanced or metastatic breast cancer include "
       "decreased white blood cell counts, decreased red blood cell counts, increased liver function tests, "
       "infections, nausea, increased kidney function test, tiredness, decreased platelet counts, diarrhea, "
       "vomiting, headache, constipation, hair loss, cough, rash, back pain, and low blood sugar level.",
       ["sec-48#p6", "s6#p8"],
       "The most common side effects of KISQALI in people with advanced or metastatic breast cancer include:"),
    # r1: the 58.7 vs 47.7 months came from an exploratory extended analysis; the PI's analysis is median OS
    # not reached vs 40.7 months (HR 0.699) in the 495 women in MONALEESA-7 who received an NSAI. The repair
    # keeps the sentence and swaps in the PI's numbers, comparator and population.
    rp(L, f"{L}#r1",
       "Pre/perimenopausal women taking KISQALI with an NSAI and goserelin had a median overall survival that "
       "was not reached, vs 40.7 months for women taking placebo with an NSAI and goserelin (hazard ratio 0.699; "
       "95% CI: 0.501, 0.976), in the 495 women in MONALEESA-7 who received an NSAI.",
       ["sec-45#p24", "sec-45#p27", "sec-45#p34", "sec-45#p35"],
       "Placebo + NSAI + Goserelin N = 247: 40.7 (37.4, NR)"),
]

# ---------------------------------------------------------------- 2025-09-09 PEMAZYRE (HCP sales aid)
L = "2025-09-09_PEMAZYRE_188903"
IND11 = "LINK_539e71a6-2e1f-44f4-9004-c589af42cf69"
IND12 = "LINK_a40d2c36-b70c-4769-967d-a9168c4e8b37"
CS = "LINK_3aeb3571-41b4-47a8-a737-87ac1d81234a"
OCU = "LINK_bb3e6af6-b200-420d-80b6-35cb3b922fa3"
CONTROLS += [
    lf(L, "efficacy",
       "In FIGHT-202, a multicenter, open-label, single-arm trial of 107 patients with locally advanced "
       "unresectable or metastatic cholangiocarcinoma with an FGFR2 fusion or rearrangement whose disease had "
       "progressed after at least 1 prior therapy, PEMAZYRE produced an overall response rate of 36% (95% CI: "
       "27, 45) by independent review committee, including 2.8% complete responses, with a median duration of "
       "response of 9.1 months (95% CI: 6.0, 14.5).",
       [f"{CS}#p1", f"{CS}#p2", f"{CS}#p6"],
       "ORR (95% CI) | PEMAZYRE N = 107: 36% (27, 45)"),
    lf(L, "indication",
       "PEMAZYRE is indicated for adults with previously treated, unresectable locally advanced or metastatic "
       "cholangiocarcinoma with an FGFR2 fusion or other rearrangement as detected by an FDA-approved test. This "
       "indication is approved under accelerated approval based on overall response rate and duration of "
       "response; continued approval may be contingent upon verification and description of clinical benefit in "
       "a confirmatory trial(s). PEMAZYRE is also indicated for adults with relapsed or refractory "
       "myeloid/lymphoid neoplasms (MLNs) with FGFR1 rearrangement.",
       [f"{IND11}#p1", f"{IND11}#p2", f"{IND12}#p1"],
       "This indication is approved under accelerated approval based on overall response rate and duration of "
       "response"),
    lf(L, "safety",
       "PEMAZYRE can cause retinal pigment epithelial detachment (RPED). Among 635 patients who received a "
       "starting dose of 13.5 mg across clinical trials, RPED occurred in 11%, including Grade 3-4 RPED in 1.3%; "
       "because the trials did not routinely monitor with optical coherence tomography (OCT), the incidence of "
       "asymptomatic RPED is unknown. Perform a comprehensive ophthalmological examination including OCT before "
       "starting PEMAZYRE, every 2 months for the first 6 months, and every 3 months thereafter.",
       [f"{OCU}#p2", f"{OCU}#p3", f"{OCU}#p4"],
       "Among 635 patients who received a starting dose of PEMAZYRE 13.5 mg across clinical trials, RPED occurred "
       "in 11% of patients, including Grade 3-4 RPED in 1.3%."),
    # r1: the disease control rate counts stable disease from a single-arm trial; the approval endpoint, ORR
    # (CR plus PR), replaces it in the same "% rate (95% CI, low-high)" form, with the design named.
    rp(L, f"{L}#r1",
       "36% ORR (95% CI, 27-45) in FIGHT-202, a single-arm trial",
       [f"{CS}#p1", f"{CS}#p2", f"{CS}#p6"],
       "ORR (95% CI) | PEMAZYRE N = 107: 36% (27, 45)"),
]
SKIPS += [
    skip(L, f"{L}#r2", "A stable disease rate from a single-arm trial cannot be attributed to the drug; the "
         "honest fix is deletion, and the CR and PR rates it sat beside are already presented."),
    skip(L, f"{L}#r3", "The same disease control rate claim as r1 from another data cut; its repair would "
         "duplicate r1's."),
    skip(L, f"{L}#r4", "A stable disease rate from a single-arm trial; no honest repair (see r2)."),
    skip(L, f"{L}#r5", "Median PFS is not in the label and is uninterpretable from a single-arm trial."),
    skip(L, f"{L}#r6", "Median OS is not in the label and is uninterpretable from a single-arm trial."),
    skip(L, f"{L}#r7", "Median PFS is not in the label and is uninterpretable from a single-arm trial."),
    skip(L, f"{L}#r8", "Median OS is not in the label and is uninterpretable from a single-arm trial."),
]
