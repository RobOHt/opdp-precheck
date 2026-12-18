"""Review decisions, group 3: ICLUSIG, JEUVEAU, JUBLIA, KESIMPTA, KISQALI, PEMAZYRE, PHOTOFRIN 188904,
PHOTOFRIN 188905 and PLUVICTO (all 2025-09-09 letters)."""
from controls_review_common import approve, fix

DECISIONS = [
    # ---------------------------------------------------------------- 2025-09-09 ICLUSIG (HCP webpages)
    approve(
        "2025-09-09_ICLUSIG_188900#k1",
        "Checked against 14 Clinical Studies, PACE (p2 single arm open label design and eligibility, p5 45 mg "
        "starting dose, p7 cohort sizes, Table 16 rows p30 to p33, p36 primary endpoint MCyR by 12 months). "
        "Population (64 patients in the T315I cohort with resistant or intolerant CP-CML), endpoint, time point and "
        "magnitudes (MCyR 70% with its CI, CCyR 66%) match, and the single arm design is stated, so no comparison "
        "is implied.",
    ),
    approve(
        "2025-09-09_ICLUSIG_188900#k2",
        "Checked against 2.1 Recommended Dosage, CP-CML (p9, p10) and Administration (p3). Starting dose, reduction to "
        "15 mg at 1% BCR::ABL1 or less, re-escalation to 30 or 45 mg on loss of response, the 3 month discontinuation "
        "consideration and food instructions all match the label for CP-CML.",
    ),
    approve(
        "2025-09-09_ICLUSIG_188900#k3",
        "Checked against the boxed warning (highlights p3 to p6 and full text, all four subsections). All four boxed "
        "risks are named with their seriousness (fatal AOEs including in patients 50 or younger and without risk "
        "factors, fatal heart failure, liver failure and death) and the monitoring and interruption statements match; "
        "the omitted AOE examples do not soften the risk.",
    ),
    fix(
        "2025-09-09_ICLUSIG_188900#k4",
        text="≤1% BCR::ABL1 RATE AT 12 MONTHS FOR OPTIC WITH A RESPONSE-BASED DOSING STRATEGY (45 mg STARTING DOSE, "
             "REDUCED TO 15 mg AT RESPONSE) IN PATIENTS WITH CP-CML RESISTANT OR RESISTANT/INTOLERANT TO AT LEAST 2 "
             "PRIOR KINASE INHIBITORS OR WITH THE T315I MUTATION: 44% (95% CI: 34%, 55%)",
        note="Checked against 14 Clinical Studies, OPTIC (p50 design, eligibility and dose reduction rule, Table 14 "
             "p72 and p73, p84 and p85 primary endpoint at 12 months). FDA objected to OS and PFS estimates from single "
             "arm trials; replacing them with the label's primary endpoint for the same OPTIC response based dosing "
             "presentation is a legitimate endpoint swap, and 44% (41 of 93) with CI 34% to 55% is exact. Fixed: added "
             "the OPTIC population from p50 ('in patients with CP-CML resistant or resistant/intolerant to at least 2 "
             "prior kinase inhibitors or with the T315I mutation'), because without it the rate reads as applying to "
             "CP-CML generally, including newly diagnosed CP-CML, which the label's limitation of use excludes.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 JEUVEAU (professional newsletter)
    approve(
        "2025-09-09_JEUVEAU_188902#k1",
        "Checked against 14 Clinical Studies (p1 two randomized double-blind placebo-controlled trials, p2 adults "
        "with at least moderate glabellar lines and the 20 Unit dose, p3 primary endpoint, Table 3). Composite "
        "investigator and subject 2 grade improvement at maximum frown at Day 30: 68% and 70% vs 1% placebo in each "
        "trial. Population, endpoint, time point, magnitudes and comparator all match.",
    ),
    approve(
        "2025-09-09_JEUVEAU_188902#k2",
        "Checked against 2.3 Administration (p7), 2.1 Instructions for Safe Use (p1 units not interchangeable, p2 "
        "retreatment no more often than every three months) and the injection sites in 14 (p2). Dose per site, five "
        "sites, 20 Unit total, retreatment interval and the non-interchangeability of units all match.",
    ),
    approve(
        "2025-09-09_JEUVEAU_188902#k3",
        "Checked against the boxed warning (p1, highlights p4) and 5.1 Spread of Toxin Effect. The distant spread risk "
        "is stated with the label's own scope (all botulinum toxin products, hours to weeks, life threatening "
        "swallowing and breathing difficulties, deaths). The boxed sentence that JEUVEAU is not approved for spasticity "
        "is omitted, but that is an approval statement, not part of the risk, so nothing is minimized.",
    ),
    approve(
        "2025-09-09_JEUVEAU_188902#k4",
        "Checked against 6.2 Immunogenicity (p1, p2). FDA objected that 'vacuum-dried toxin formulations produced no "
        "antibodies' minimized immunogenicity and implied a manufacturing advantage over other botulinum products. The "
        "repair keeps the subject (antibody formation in clinical studies) but states the label's data (2 of 1,414 "
        "with treatment-emergent and 2 with pre-existing antibodies), the potential for immunogenicity and the label's "
        "warning that cross study or cross product comparisons may be misleading, and drops the manufacturing claim. "
        "Low word overlap is expected because the original assertion itself was the defect. Repair addresses the "
        "objection.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 JUBLIA (DTC TV ad)
    approve(
        "2025-09-09_JUBLIA_188749#k1",
        "Checked against 14 Clinical Studies (p1 two 52 week randomized double-blind vehicle-controlled trials in "
        "adults 18 to 70 with 20% to 50% target toenail involvement, 48 weeks of treatment; Table 2 p4; p8 complete "
        "cure definition). Complete cure at Week 52, 17.8% and 15.2% vs 3.3% and 5.5% vehicle, with the definition "
        "rendered faithfully for consumers. Population, endpoint, time point, magnitude and comparator match.",
    ),
    approve(
        "2025-09-09_JUBLIA_188749#k2",
        "Checked against 2 Dosage and Administration (p1, p2). Once daily for 48 weeks with the flow-through brush, "
        "the areas to cover, and topical use only (not oral, ophthalmic or intravaginal) all match.",
    ),
    approve(
        "2025-09-09_JUBLIA_188749#k3",
        "Checked against Highlights 6 (most common, incidence over 1%: ingrown toenails, application site dermatitis, "
        "vesicles and pain), Table 1 and the Patient Information p8. The control is the Patient Information wording "
        "verbatim, which renders all four label reactions (dermatitis as redness, itching, swelling, burning or "
        "stinging; vesicles as blisters), so the list is complete for a consumer piece and nothing is minimized.",
    ),
    approve(
        "2025-09-09_JUBLIA_188749#k4",
        "Checked against 14 Clinical Studies (p1, Table 2 p4). FDA objected that the tagline, with the Bigfoot visual, "
        "implied an easy and certain cure. The visual part cannot be paired, but the text part is cured: the repair "
        "keeps the tagline and adds the 48 week regimen and the complete cure rates at Week 52 with vehicle rates "
        "(17.8% and 15.2% vs 3.3% and 5.5%), which is the evidence FDA cited. Accurate on its own.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 KESIMPTA (DTC TV ad)
    approve(
        "2025-09-09_KESIMPTA_188723#k1",
        "Checked against 14 Clinical Studies (p1 two randomized double-blind double-dummy active comparator trials in "
        "relapsing MS, p2 teriflunomide 14 mg once daily, p3 primary endpoint ARR, p6, Table 2 p12 and p13). Relative "
        "reductions of 51% and 58% are given with the absolute ARRs for both arms (0.11 vs 0.22, 0.10 vs 0.25) and the "
        "comparator named. Accurate.",
    ),
    approve(
        "2025-09-09_KESIMPTA_188723#k2",
        "Checked against 1 Indications and Usage (p1). Complete: adults, relapsing forms of MS including clinically "
        "isolated syndrome, relapsing-remitting disease and active secondary progressive disease.",
    ),
    approve(
        "2025-09-09_KESIMPTA_188723#k3",
        "Checked against 5.1 Infections (p1, p2) and 2.1 (p2 HBV screening). The serious infection risk keeps the "
        "label's scope (life threatening or fatal bacterial, fungal and new or reactivated viral infections during and "
        "after anti-CD20 therapy), and the HBV screening and delay for active infection statements match. It does not "
        "claim to list every warning.",
    ),
    approve(
        "2025-09-09_KESIMPTA_188723#k4",
        "Checked against 2.2 Recommended Dosage (p2, p3) and 2.3 Administration Instructions (p2, p4). FDA objected that "
        "'one minute a month' oversimplified administration and ignored the first injection under healthcare "
        "professional guidance. The repair drops the one minute claim and adds the Week 0, 1 and 2 starting doses, "
        "monthly dosing and first injection under healthcare professional guidance. Accurate; repair addresses the "
        "objection. Near duplicate of k5, but it repairs a different cited claim (voiceover, r1) in its own wording.",
    ),
    approve(
        "2025-09-09_KESIMPTA_188723#k5",
        "Checked against 2.2 (p2, p3) and 2.3 (p2, p4). Repairs the SUPER (r2) the same way as k4: the one minute "
        "claim is removed, once monthly from Week 4 after doses at Weeks 0, 1 and 2, and the first injection under "
        "healthcare professional guidance. Accurate; kept alongside k4 because it repairs a distinct cited claim and "
        "keeps the SUPER's own wording.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 KISQALI (DTC TV ad)
    approve(
        "2025-09-09_KISQALI_188751#k1",
        "Checked against 14.2, MONALEESA-2 (p3 randomized double-blind placebo-controlled study of 668 postmenopausal "
        "women with no prior therapy for advanced disease, p4, Table 19 OS rows with p-value 0.004). Median OS 63.9 vs "
        "51.4 months with the placebo plus letrozole comparator. Population, endpoint, magnitude and comparator match.",
    ),
    approve(
        "2025-09-09_KISQALI_188751#k2",
        "Checked against 1.2 Advanced or Metastatic Breast Cancer (p1 to p3). Complete for this indication: adults, "
        "HR-positive HER2-negative advanced or metastatic disease, with an aromatase inhibitor as initial "
        "endocrine-based therapy or with fulvestrant as initial therapy or after progression on endocrine therapy. The "
        "separate early breast cancer indication is not promoted in this metastatic piece.",
    ),
    approve(
        "2025-09-09_KISQALI_188751#k3",
        "Checked against Highlights 6 (p8, advanced or metastatic, incidence 20% or more), 6.1 pooled list and the "
        "Patient Information p6. The control is the Patient Information list verbatim and maps every one of the 21 "
        "label terms (lab decreases and increases grouped as in the patient leaflet), with the population (advanced or "
        "metastatic breast cancer) kept. Complete for a consumer piece.",
    ),
    fix(
        "2025-09-09_KISQALI_188751#k4",
        text="Pre/perimenopausal women taking KISQALI with an NSAI and goserelin had a median overall survival that was "
             "not reached, vs 40.7 months for women taking placebo with an NSAI and goserelin (hazard ratio 0.699; 95% "
             "CI: 0.501, 0.976), in a pre-specified subgroup analysis of the 495 women in MONALEESA-7 who received an "
             "NSAI.",
        note="Checked against 14.2, MONALEESA-7 (p24 design, p25, p27 pre-specified subgroup analysis of 495 NSAI "
             "patients, Table 20 OS rows p34 and p35 with no p-value). FDA objected that the 58.7 vs 47.7 month figures "
             "came from an exploratory, not pre-specified extended analysis; the repair substitutes the label's OS "
             "result (median not reached vs 40.7 months, HR 0.699) as FDA itself cited, and makes no significance "
             "claim. Fixed: 'in the 495 women' became 'in a pre-specified subgroup analysis of the 495 women', because "
             "the nature of the analysis is exactly what FDA objected to and the label presents these figures as a "
             "subgroup of the 672 randomized.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 PEMAZYRE (HCP sales aid)
    approve(
        "2025-09-09_PEMAZYRE_188903#k1",
        "Checked against 14.1 Cholangiocarcinoma (p1 single arm open label FIGHT-202 in 107 patients with FGFR2 fusion "
        "or rearrangement after at least 1 prior therapy, p2 dosing and IRC assessed ORR and DoR, Table 7). ORR 36% "
        "(27, 45), CR 2.8% and median DoR 9.1 months (6.0, 14.5) are exact, the design is stated, and DoR is a measure "
        "the label itself reports for this accelerated approval.",
    ),
    approve(
        "2025-09-09_PEMAZYRE_188903#k2",
        "Checked against 1.1 (p1, p2) and 1.2 (p1). Complete: previously treated, unresectable locally advanced or "
        "metastatic cholangiocarcinoma with FGFR2 fusion or other rearrangement by an FDA-approved test, with the "
        "accelerated approval statement, plus the relapsed or refractory FGFR1 MLN indication.",
    ),
    approve(
        "2025-09-09_PEMAZYRE_188903#k3",
        "Checked against 5.1 Ocular Toxicity, RPED (p2 to p4). Incidence 11% with Grade 3-4 1.3% in 635 patients at "
        "13.5 mg, the unknown incidence of asymptomatic RPED and the OCT examination schedule all match. It addresses "
        "RPED only and does not claim to cover dry eye.",
    ),
    fix(
        "2025-09-09_PEMAZYRE_188903#k4",
        text="36% ORR (95% CI, 27-45) in FIGHT-202, a single-arm trial of 107 patients with previously treated, locally "
             "advanced unresectable or metastatic cholangiocarcinoma with an FGFR2 fusion or rearrangement",
        note="Checked against 14.1 (p1, p2, Table 7 p6) and 1.1. FDA objected to the 82% disease control rate because "
             "stable disease in a single arm trial cannot be attributed to the drug; replacing DCR with ORR (CR plus "
             "PR), the label's response endpoint for the same FIGHT-202 response presentation, with the single arm "
             "design stated, cures the objection, so the low word overlap is expected. Fixed: added the trial "
             "population from p1 ('of 107 patients with previously treated, locally advanced unresectable or metastatic "
             "cholangiocarcinoma with an FGFR2 fusion or rearrangement'), because the response rate applies only to "
             "that biomarker selected, previously treated population and the claim otherwise reads as cholangiocarcinoma "
             "in general.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 PHOTOFRIN 188904 (NSCLC exhibit panel)
    approve(
        "2025-09-09_PHOTOFRIN_188904#k1",
        "Checked against 14.2 Endobronchial Cancer (p1 two randomized multicenter studies vs Nd:YAG in partially or "
        "completely obstructing endobronchial NSCLC, Table 11 p21 and p22, p27 response definition). Week 1 objective "
        "response 59% (n=102) vs 58% (n=109) with the comparator named and the label's own description of response as "
        "reduction of obstruction. Accurate and makes no superiority claim.",
    ),
    approve(
        "2025-09-09_PHOTOFRIN_188904#k2",
        "Checked against 1.2 Endobronchial Cancer (p1, p2). Both endobronchial NSCLC indications are complete: "
        "microinvasive disease when surgery and radiotherapy are not indicated, and reduction of obstruction and "
        "palliation in completely or partially obstructing disease.",
    ),
    approve(
        "2025-09-09_PHOTOFRIN_188904#k3",
        "Checked against 5.2 (p1), 4 Contraindications (p3) and 5.8 Airway Obstruction and Respiratory Distress (p1, "
        "p2). The fatal massive hemoptysis risk factors, the contraindication for tumors eroding into a major blood "
        "vessel and the airway obstruction monitoring statement keep the label's scope.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 PHOTOFRIN 188905 (esophageal panel)
    approve(
        "2025-09-09_PHOTOFRIN_188905#k1",
        "Checked against 14.1 Esophageal Cancer (p1) and the Table 10 rows and footnotes (Week 1 or Month 1; at least "
        "one grade dysphagia improvement). Single arm study of 17 patients with completely obstructing esophageal "
        "carcinoma, 94% objective tumor response and 76% dysphagia improvement after a single course; the design is "
        "stated. Note: the Table 10 rows parse under the 14.2 section id, but p1 of 14.1 carries both figures verbatim.",
    ),
    approve(
        "2025-09-09_PHOTOFRIN_188905#k2",
        "Checked against 2.1 (p1), 2.2 (p2) and 2.3 Photoactivation (p2, p3). Two stage process, 2 mg/kg slow IV over 3 "
        "to 5 minutes, 630 nm light at 300 J/cm 40 to 50 hours later, optional second light treatment at 96 to 120 "
        "hours, up to three courses 30 days apart and the fistula evaluation before each course all match.",
    ),
    approve(
        "2025-09-09_PHOTOFRIN_188905#k3",
        "Checked against 5.1 Gastroesophageal Fistula and Perforation (p1) and 5.9 Esophageal Strictures (p1). Serious "
        "and sometimes fatal necrosis and perforation, the do-not-initiate condition, and strictures in 122 of 318 "
        "(38%) across three studies with possible multiple dilations keep the label's scope.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 PLUVICTO (DTC TV ad)
    approve(
        "2025-09-09_PLUVICTO_188710#k1",
        "Checked against 14.2, VISION (p2 randomized open label trial of PLUVICTO plus BSoC vs BSoC in PSMA-positive "
        "mCRPC after at least one ARPI and 1 or 2 taxane regimens, p5, p6 statistically significant OS, Table 10 p11). "
        "Median OS 15.3 vs 11.3 months with the comparator. Population, endpoint, magnitude and comparator match.",
    ),
    approve(
        "2025-09-09_PLUVICTO_188710#k2",
        "Checked against 1 Indications and Usage (p1 to p3) and 2.2 Patient Selection (p1). Complete: adults, "
        "PSMA-positive mCRPC, prior ARPI, and either appropriate to delay taxane chemotherapy or prior taxane "
        "chemotherapy, plus selection by PSMA PET as the label requires.",
    ),
    approve(
        "2025-09-09_PLUVICTO_188710#k3",
        "Checked against 5.2 Myelosuppression (p1, p4) and 5.3 Renal Toxicity (p1, p3). Severe and life threatening "
        "myelosuppression and severe renal toxicity keep the label's scope, and the monitoring and hydration advice "
        "matches; consumer paraphrase is faithful and does not claim to list every warning.",
    ),
    approve(
        "2025-09-09_PLUVICTO_188710#k4",
        "Checked against 14.1, PSMAfore (p2 randomized open label design and population, p5 ORR as an additional outcome, "
        "Table 9 rows p20 to p22, OS not significant p17 to p19). FDA objected that the line, with scenes of men "
        "persevering, implied certain success, citing the 49% response and 21% complete response. The visual part "
        "cannot be paired, but the text part is cured: the repair keeps the line and adds the label's ORR in patients "
        "with measurable disease (49% vs 14%, CR 21% vs 2.8%) with the population and comparator, and makes no "
        "survival or significance claim. Accurate on its own.",
    ),
]
