"""Review decisions, group 4: QELBREE, QULIPTA, RYSTIGGO, TAZVERIK (2025-09-09), WEGOVY-OZEMPIC-VICTOZA and
ZEPBOUND-MOUNJARO (2025-09-09 warning letters), the two ZEPBOUND interview letters (WL716462, WL716475),
and TEVIMBRA (2025-12-15)."""
from controls_review_common import approve, fix

DECISIONS = [
    # ---------------------------------------------------------------- 2025-09-09 QELBREE (DTC TV ad)
    approve(
        "2025-09-09_QELBREE_188727#k1",
        "Checked against 14 Study 4 (p3 design: randomized, double-blind, placebo-controlled, flexible dose, 6 weeks, "
        "adults, AISRS primary endpoint; p4 significance) and Table 5 rows p7 and p8. Population, endpoint, time point, "
        "baseline scores (38.5 vs 37.6) and LS mean changes (-15.5 vs -11.7) match, with the placebo comparator. AISRS is "
        "investigator rated, so 'clinician-rated' is accurate.",
    ),
    approve(
        "2025-09-09_QELBREE_188727#k2",
        "Checked against 2.2 adult dosing (start 200 mg once daily, 200 mg weekly increments to a 600 mg maximum, "
        "depending on response and tolerability) and 2.3 (with or without food). Matches; the severe renal impairment "
        "adjustment (2.4) is a special population dose and its omission does not change this general adult statement.",
    ),
    approve(
        "2025-09-09_QELBREE_188727#k3",
        "Checked against the boxed warning (suicidal thoughts and behaviors) and the Medication Guide p2. The risk is "
        "stated with its scope (children and adults with ADHD, first months and dose changes) in Medication Guide "
        "wording, with the label's call to action.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 QULIPTA (DTC TV ad)
    approve(
        "2025-09-09_QULIPTA_188729#k1",
        "Checked against 14.2 (p2, p3 randomized double-blind placebo-controlled Study 3, 60 mg once daily, 12 weeks; "
        "p4 primary endpoint change in mean MMD across 12 weeks; p5 baseline about 19 migraine days) and Table 5 rows "
        "p7, p8 (-6.9 vs -5.1). Population, endpoint, time frame, magnitude and comparator match.",
    ),
    approve(
        "2025-09-09_QULIPTA_188729#k2",
        "Checked against 1 Indications and Usage (p1) and 2.1 (once daily dosing for episodic and chronic migraine). "
        "The indication is complete (preventive treatment of migraine in adults; no limitations of use in the label) "
        "and 'once-daily tablet' matches the dosage form and dosing.",
    ),
    approve(
        "2025-09-09_QULIPTA_188729#k3",
        "Checked against 5.1 Hypersensitivity (with the patient information wording), 5.2 Hypertension, 5.3 Raynaud's "
        "phenomenon (all three warnings present) and 6.1 p6. The most common adverse reactions list is complete with the "
        "label's threshold and comparator qualifier (at least 4% and greater than placebo). 'Have been reported' is the "
        "label's own wording for the postmarketing hypertension and Raynaud's warnings, so nothing is softened.",
    ),
    fix(
        "2025-09-09_QULIPTA_188729#k4",
        "QULIPTA: fewer migraine days possible. In 12-week clinical studies, Qulipta reduced monthly migraine days by "
        "0.7 to 1.7 days more than placebo in adults with episodic migraine and by 1.8 days more than placebo in adults "
        "with chronic migraine.",
        "Changed the tagline 'more zero-migraine days possible' to 'fewer migraine days possible'. FDA objected that "
        "this very tagline implies complete prevention of migraine; keeping 'zero-migraine' and adding numbers leaves "
        "the objected wording in place, and the label never reports zero migraine or migraine free days (searched 14.1 "
        "and 14.2). The placebo subtracted reductions were checked against Table 3 (p9: 1.2, 1.4, 1.7), Table 4 (p47: "
        "1.1, 0.9, 0.7) and Table 5 (p9: 1.8) and are correct; with the fix the repair cures the objection and keeps the "
        "claim's subject (migraine days with Qulipta).",
    ),
    # ---------------------------------------------------------------- 2025-09-09 RYSTIGGO (HCP webpages)
    approve(
        "2025-09-09_RYSTIGGO_188906#k1",
        "Checked against 14 (p1 randomized double-blind placebo-controlled Study 1, p8 200 patients and dose groups, "
        "p15 primary endpoint MG-ADL at day 43) and Table 3 (p21 difference from placebo -2.6 at both dose levels with "
        "the stated CIs, p22 p<0.001). Population (anti-AChR or anti-MuSK positive gMG adults), endpoint, time point, "
        "magnitude and comparator match. The about 10 mg/kg level is within the label's maximum recommended dose of "
        "about 10 mg/kg (12.3, 8.1), so no off label dose is promoted.",
    ),
    approve(
        "2025-09-09_RYSTIGGO_188906#k2",
        "Checked against 2.2 (Table 1 weight tiers 420, 560, 840 mg; subcutaneous infusion pump up to 20 mL/hour once "
        "weekly for 6 weeks; subsequent cycles and the 63 day statement) and 2.3 (prepared and infused by a healthcare "
        "provider). Matches the label; nothing added.",
    ),
    approve(
        "2025-09-09_RYSTIGGO_188906#k3",
        "Checked against 6.1 p8 (most common, at least 10%: headache, infections, diarrhea, pyrexia, hypersensitivity "
        "reactions, nausea; complete) and 5.1 Infections (delay with active infection, monitor). Threshold and "
        "population stated; the infection warning keeps its scope.",
    ),
    approve(
        "2025-09-09_RYSTIGGO_188906#k4",
        "Checked against 14 (p1, p15, p17) and Table 3. FDA objected that 'RAPID' (with animations) implied rapid and "
        "near complete symptom resolution; the repair drops 'RAPID' and gives the day 43 results with placebo "
        "comparators (MG-ADL -3.4 vs -0.8; QMG -5.4 and -6.7 vs -1.9), which are the modest figures FDA cited, and the "
        "label calls both differences statistically significant. Text part cured and accurate on its own; the visual "
        "part cannot be paired. Near duplicate of k5 on the MG-ADL figures, but it repairs a different cited claim (r1) "
        "and keeps that claim's own wording, so both are kept.",
    ),
    approve(
        "2025-09-09_RYSTIGGO_188906#k5",
        "Checked against 14 (p1 design and 6 weekly infusions, p15 primary endpoint at day 43, Table 3 p20). FDA "
        "objected to 'as early as Week 1' because the day 8 separation in Figure 1 was minimal and not significant; the "
        "only honest repair restates the timing at the label's assessed time point (day 43, after 6 weekly infusions) "
        "with the comparator and p value, so the low word overlap with the short original fragment is expected. Keeps "
        "the original's subject (when improvement was observed) and its wording 'with improvements observed'. Repair "
        "addresses the objection.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 TAZVERIK (HCP webpage)
    approve(
        "2025-09-09_TAZVERIK_188907#k1",
        "Checked against 14.2 (p1 open-label single-arm cohorts, IRC assessed ORR and DOR; p5 the 42 EZH2 mutant "
        "patients after at least 2 prior systemic therapies) and Table 9 (p7 ORR 69% with CI, p8 CR 12%, p10 median "
        "DOR 10.9 months). Population, design, endpoints and magnitudes match; ORR and DOR are the label's accelerated "
        "approval endpoints and nothing implies a comparison.",
    ),
    approve(
        "2025-09-09_TAZVERIK_188907#k2",
        "Checked against 1.2 (p1, p2, p3). Both follicular lymphoma indications are complete (EZH2 mutation by an "
        "FDA-approved test with at least 2 prior systemic therapies; no satisfactory alternative options) with the "
        "accelerated approval statement. The epithelioid sarcoma indication is separate and not needed for this FL piece.",
    ),
    approve(
        "2025-09-09_TAZVERIK_188907#k3",
        "Checked against the FL safety subsection of 6.1 (p8, at least 20%: fatigue, URTI, musculoskeletal pain, nausea, "
        "abdominal pain; complete, FL population named) and 5.1 Secondary Malignancies (758 adults on 800 mg twice "
        "daily, 1.7% MDS, AML or B-ALL, long term monitoring). Accurate with the label's scope.",
    ),
    approve(
        "2025-09-09_TAZVERIK_188907#k4",
        "Checked against 14.2 (p1, p5) and Table 9 (p7 ORR 34%, p8 CR 4%, p9 PR 30%, p10 median DOR 13.0 months, EZH2 "
        "wild-type N=53). FDA objected to the any tumor reduction figure because it is a disease control rate that "
        "counts stable disease, which a single arm study cannot attribute to the drug; replacing it with the label's "
        "ORR and DOR for the same cohort is the corresponding endpoint for the same claim topic, and the single arm "
        "open label design is stated. Repair addresses the objection.",
    ),
    approve(
        "2025-09-09_TAZVERIK_188907#k5",
        "Checked against 14.2 (p1, p5) and Table 9 (p7 ORR 69%, p8 CR 12%, p9 PR 57%, EZH2 mutant N=42). Same repair "
        "as k4 for the mutant cohort waterfall claim (r2): the disease control figure is replaced by the label's ORR "
        "with the single arm open label design stated. Accurate; repair addresses the objection.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 WEGOVY-OZEMPIC-VICTOZA (DTC video)
    approve(
        "2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#k1",
        "Checked against 14.1 (p2 placebo-controlled double-blind Study 1 added to standard of care that included "
        "lifestyle counseling on diet and physical activity; p3 age 45 or older, BMI 27 or more, established CV "
        "disease, diabetes excluded; p4 17,604 randomized; p6 median follow-up 41.8 months; p8 significant reduction) "
        "and Table 4 row p15 (6.5% vs 8%). Population, endpoint (three part MACE), magnitude and comparator match.",
    ),
    approve(
        "2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#k2",
        "Checked against 1 Indications and Usage (p1 to p9). Complete: diet and physical activity adjunct, the MACE "
        "indication with its population, the weight indications for adults and pediatric patients 12 and older, the "
        "MASH indication with fibrosis stage and its accelerated approval statement, and the limitation of use.",
    ),
    approve(
        "2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#k3",
        "Checked against the boxed warning (p1) and W&P 5.1 to 5.11 with the Medication Guide wording (p2, p4, p9, "
        "p11). Every warning in the label is named with its scope (hypoglycemia and vision changes in type 2 diabetes, "
        "aspiration with anesthesia or deep sedation); the thyroid statement keeps the rodent finding and unknown "
        "human relevance. Nothing minimized.",
    ),
    approve(
        "2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#k4",
        "Checked against the boxed warning (p1, p2), 4 Contraindications (p2) and 5.1 (p2 postmarketing MTC cases with "
        "liraglutide). FDA objected to calling MTC 'very, very rare' and 'rare, but it's there'; the repair drops both, "
        "states the contraindication (personal or family history of MTC, MEN 2), the rodent finding with unknown human "
        "relevance and the postmarketing cases, and keeps the speaker's screening point. Repair addresses the objection.",
    ),
    approve(
        "2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#k5",
        "Checked against 6.1 p85 (adult weight reduction trials: GI reactions 73% vs 47%, severe 4.1% vs 0.9%) and p87 "
        "(discontinuation for GI reactions 4.3% vs 0.7%). FDA objected to 'overhyped' and 'mild to moderate'; the repair "
        "removes both and states the label's GI frequencies, severity and discontinuations with placebo comparators. "
        "It no longer characterizes side effects overall, so it does not imply other serious risks are absent. Repair "
        "addresses the objection.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 ZEPBOUND-MOUNJARO (DTC video)
    fix(
        "2025-09-09_ZEPBOUND-MOUNJARO_WL716485#k1",
        "In a study in which adults with obesity, or with overweight and at least one weight-related condition, and "
        "without type 2 diabetes, took Zepbound for 36 weeks and were then randomly assigned to continue Zepbound or "
        "switch to placebo for 52 weeks, those who continued Zepbound lost an additional 5.5% of their body weight on "
        "average, while those switched to placebo had an average weight gain of 14.0%. All participants also received "
        "instruction on a reduced-calorie diet and increased physical activity throughout the study.",
        "Added the last sentence (all participants received reduced-calorie diet and physical activity instruction "
        "throughout the study, from 14 Study 4 p2). The weight indication is only 'in combination with a reduced-calorie "
        "diet and increased physical activity', and a consumer weight loss efficacy claim without it suggests the drug "
        "works alone. Otherwise checked against p2 (randomized withdrawal design, 36 week open-label lead-in, "
        "population), p6 (primary endpoint, week 36 to week 88) and Table 6 (p9 arms, p11 -5.5% vs +14.0%): accurate, "
        "and the enriched randomized withdrawal design is named.",
    ),
    approve(
        "2025-09-09_ZEPBOUND-MOUNJARO_WL716485#k2",
        "Checked against 2.4 (p1 training, p4 diet and physical activity, p5 once weekly any time with or without "
        "meals, p6 abdomen, thigh or upper arm, p7 rotate sites). Matches; no convenience claim beyond the label.",
    ),
    approve(
        "2025-09-09_ZEPBOUND-MOUNJARO_WL716485#k3",
        "Checked against the boxed warning (p1) and W&P 5.1 to 5.7 (p1 of each; 5.7 p2 for the sulfonylurea and insulin "
        "risk). Each named risk is accurate and keeps its scope; the list is introduced with 'including' and does not "
        "claim to be complete (5.8 to 5.10 are not named but nothing is said that contradicts them).",
    ),
    approve(
        "2025-09-09_ZEPBOUND-MOUNJARO_WL716485#k4",
        "Checked against the boxed warning (p1, p2) and 4 Contraindications (p2). FDA objected to describing the thyroid "
        "cancer risk as rare 'but it's there'; the repair drops the minimizing words, states the contraindication "
        "(personal or family history of MTC, MEN 2) and the rat finding with unknown human relevance, and keeps the "
        "screening point. Repair addresses the objection.",
    ),
    approve(
        "2025-09-09_ZEPBOUND-MOUNJARO_WL716485#k5",
        "Checked against 5.2 p1 (severe GI reactions 1.7%, 2.5%, 3.1% vs 1%) and 6.1 p2 (GI reactions 56% at each dose "
        "vs 30%; discontinuation 1.9%, 3.3%, 4.3% vs 0.5%), pool of Studies 1 and 2 for weight reduction. FDA objected "
        "to 'overhyped' and 'mild to moderate'; the repair removes both and gives the label's frequencies, severity and "
        "discontinuations with placebo. Repair addresses the objection.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 ZEPBOUND WL716462 (DTC interview)
    approve(
        "2025-09-09_ZEPBOUND_WL716462#k1",
        "Checked against 14 weight reduction studies (p2 randomized double-blind placebo-controlled, lifestyle "
        "intervention for all, 72 weeks; p3 Study 1 population without type 2 diabetes) and Table 2 (p5 arm order, p7: "
        "15 mg -20.9% vs placebo -3.1%). Dose is named, comparator given, diet and physical activity context included.",
    ),
    approve(
        "2025-09-09_ZEPBOUND_WL716462#k2",
        "Checked against 1 Indications and Usage (p1 to p3) and the limitation of use. Complete for both indications "
        "(weight reduction and long term maintenance; moderate to severe OSA in adults with obesity) with the diet and "
        "physical activity adjunct and the coadministration limitation.",
    ),
    approve(
        "2025-09-09_ZEPBOUND_WL716462#k3",
        "Checked against the boxed warning (p1, p2) and 17 Patient Counseling (p2). Rat finding with unknown human "
        "relevance, the MTC and MEN 2 contraindication and the thyroid tumor symptoms all match.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 ZEPBOUND WL716475 (DTC interview)
    approve(
        "2025-09-09_ZEPBOUND_WL716475#k1",
        "Checked against 14 OSA studies (p5 randomized double-blind placebo-controlled, 52 weeks; p6 lifestyle "
        "instruction for all, type 2 diabetes excluded; p7 Study 5 population unable or unwilling to use PAP; p2 primary "
        "endpoint AHI change at week 52) and Table 9 (p4 and p5 column order Study 5 then Study 6; p7 baseline 50.1 vs "
        "52.9; p8 change -5.3 vs -25.3). Population, endpoint, time point, magnitude and comparator match.",
    ),
    approve(
        "2025-09-09_ZEPBOUND_WL716475#k2",
        "Checked against 2.1 (p1, p2, p4 starting dose and escalation) and 2.2 (weight reduction maintenance 5, 10 or "
        "15 mg; OSA maintenance 10 or 15 mg; 15 mg maximum for all indications). Matches the label, including that "
        "2.5 mg is not a maintenance dose.",
    ),
    approve(
        "2025-09-09_ZEPBOUND_WL716475#k3",
        "Checked against Highlights 6 (p12) and the Medication Guide list. All twelve most common adverse reactions "
        "are present in Medication Guide wording with the label's 5% threshold.",
    ),
    # ---------------------------------------------------------------- 2025-12-15 TEVIMBRA (virtual backgrounds)
    approve(
        "2025-12-15_TEVIMBRA_190494#k1",
        "Checked against 14 RATIONALE-302 (p2 design and 512 patients, p3 prior checkpoint inhibitor excluded, p4 "
        "arms, p9 statistically significant OS improvement) and Table 10 (median OS 8.6 vs 6.3 months, HR 0.7 with CI, "
        "p=0.0001). Population matches the previously treated ESCC indication; open label randomized design and "
        "comparator are stated.",
    ),
    approve(
        "2025-12-15_TEVIMBRA_190494#k2",
        "Checked against 2.2 (p1, Table 1 p3, p4): all four regimens for ESCC or first-line gastric cancer, intravenous, "
        "single agent or in combination, until progression or unacceptable toxicity. Matches the label.",
    ),
    approve(
        "2025-12-15_TEVIMBRA_190494#k3",
        "Checked against 5.1 (p2 to p4). Immune-mediated adverse reactions are stated with the label's scope (any organ, "
        "severe or fatal, any time including after discontinuation) and its monitoring and withhold or discontinue "
        "instructions.",
    ),
    approve(
        "2025-12-15_TEVIMBRA_190494#k4",
        "Checked against 1.1 (p2, p4) and 1.2 (p1). FDA objected that 'approved in certain upper GI cancers' omits the "
        "tumor types, PD-L1 expression, lines of therapy and combinations; the repair keeps the heading and follows it "
        "with all three indications verbatim (first-line ESCC PD-L1 1 or more with platinum chemotherapy; previously "
        "treated ESCC single agent; first-line HER2-negative G/GEJ PD-L1 1 or more with platinum and fluoropyrimidine "
        "chemotherapy). Repair addresses the objection.",
    ),
]
