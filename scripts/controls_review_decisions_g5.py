"""Review decisions, group 5: ANKTIVA 2026-01-07, ALYMSYS 2026-03-31, ADCETRIS 2026-04-08, NIKTIMVO 2026-04-22,
SUCRAID 2026-05-26, PHOTOFRIN 2026-06-22, BEYFORTUS 2026-07-15, FILSPARI 2026-07-28, INLEXZO 2026-11-17."""
from controls_review_common import approve, fix

DECISIONS = [
    # ---------------------------------------------------------------- 2026-01-07 ANKTIVA (HCP and consumer webpages)
    approve(
        "2026-01-07_ANKTIVA_190567#k1",
        "Checked against 14 Clinical Studies (p1 single arm QUILT-3.032 in 77 adults with BCG-unresponsive high risk "
        "NMIBC with CIS with or without Ta/T1 papillary disease, p3 major outcome measures CR at any time and duration "
        "of response, p6) and Table 3 (p8). Population, design (single arm stated), endpoint and magnitude (62%, 95% CI "
        "51 to 73) match; no comparison and no time to event claim (the subject of this letter) is made.",
    ),
    approve(
        "2026-01-07_ANKTIVA_190567#k2",
        "Checked against 1 Indications and Usage (p1). Complete: adults, BCG-unresponsive NMIBC with CIS with or "
        "without papillary tumors, in combination with BCG; the label has no limitation of use or accelerated approval "
        "statement.",
    ),
    approve(
        "2026-01-07_ANKTIVA_190567#k3",
        "Checked against 5.1 Risk of Metastatic Bladder Cancer with Delayed Cystectomy (p1 to p3). The risk of delaying "
        "cystectomy (can be lethal), the 10% (8 of 77) progression to muscle invasive disease and the advice to reconsider "
        "cystectomy after a second induction course without complete response keep the label's scope, in consumer "
        "wording.",
    ),
    # ---------------------------------------------------------------- 2026-03-31 ALYMSYS (patient brochure)
    approve(
        "2026-03-31_ALYMSYS_191883#k1",
        "Checked against 14.1 (p2 AVF2107g: double-blind, active controlled, previously untreated mCRC, overall survival "
        "as the main outcome) and Table 6 (median OS 20.3 vs 15.6 months, placebo with bolus IFL). Design, population, "
        "endpoint, magnitude and comparator match; the label itself attributes the study to bevacizumab, as the claim "
        "does.",
    ),
    approve(
        "2026-03-31_ALYMSYS_191883#k2",
        "Checked against 1.1 (p1, p2, p3). Both mCRC indications are complete (first or second line with IV "
        "fluorouracil-based chemotherapy; second line after progression on a first line bevacizumab product regimen, with "
        "fluoropyrimidine-irinotecan or fluoropyrimidine-oxaliplatin based chemotherapy) and the adjuvant colon cancer "
        "limitation of use is included. One indication area of a multi indication label, complete in itself.",
    ),
    approve(
        "2026-03-31_ALYMSYS_191883#k3",
        "Checked against 5.2 Surgery and Wound Healing Complications (p1, p2). Seriousness (serious and fatal "
        "complications) and the 28 day rules before elective surgery and after major surgery until adequate healing match "
        "the label.",
    ),
    approve(
        "2026-03-31_ALYMSYS_191883#k4",
        "Checked against 6.1 p3 (bevacizumab discontinued for adverse reactions in 8% to 22% across studies) and 5.1, 5.3, "
        "5.4. FDA objected that 'This is normal, and most side effects will resolve over time' minimized risk; the repair "
        "drops that sentence and states that some side effects can be serious and sometimes fatal, with three examples "
        "taken from Warnings and Precautions, plus the label's discontinuation range. Accurate; repair addresses the "
        "objection.",
    ),
    # ---------------------------------------------------------------- 2026-04-08 ADCETRIS (Facebook video ads)
    approve(
        "2026-04-08_ADCETRIS_191932#k1",
        "Checked against 14.2 (p1 to p3 ECHELON-2: randomized, double-blind, double-dummy, active controlled, 452 adults "
        "with previously untreated CD30-expressing PTCL; p8 PFS definition) and Table 17 (p10 median PFS 48.2 vs 20.8 "
        "months with CHOP). Population, design, endpoint, magnitude and comparator match; 'lived ... without their "
        "lymphoma getting worse' is a fair consumer rendering of PFS.",
    ),
    fix(
        "2026-04-08_ADCETRIS_191932#k2",
        "For adults with previously untreated systemic anaplastic large cell lymphoma or other CD30-expressing peripheral "
        "T-cell lymphomas, Adcetris is given as a 30-minute intravenous infusion of 1.8 mg/kg (up to a maximum of 180 mg) "
        "every 3 weeks with each cycle of CHP chemotherapy, for 6 to 8 doses. A medicine called G-CSF is also given, "
        "beginning with Cycle 1.",
        "Checked against 2.1 (p1 30 minute IV infusion, Table 1 row p9) and 2.4 (p3 G-CSF from Cycle 1). Dose, cap, "
        "frequency, number of doses and G-CSF prophylaxis match. Changed the opening 'For previously untreated peripheral "
        "T-cell lymphoma' to 'For adults with previously untreated systemic anaplastic large cell lymphoma or other "
        "CD30-expressing peripheral T-cell lymphomas' (the Table 1 row population), because on its own the shorter phrase "
        "reads as all PTCL, the broadening FDA cited in this letter.",
    ),
    approve(
        "2026-04-08_ADCETRIS_191932#k3",
        "Checked against the boxed warning (PML, p1) and 4 Contraindications (p1, bleomycin). The boxed risk is stated "
        "with its fatal outcome and the contraindication with its reason (pulmonary toxicity); 'including' signals the "
        "list is not complete.",
    ),
    approve(
        "2026-04-08_ADCETRIS_191932#k4",
        "Checked against 1.5 (p1). FDA objected that 'certain CD30-expressing T-cell lymphomas' suggested general T-cell "
        "lymphoma use without the subtypes; the repair states the full 1.5 population (adults, previously untreated sALCL "
        "or other CD30-expressing PTCL including angioimmunoblastic T-cell lymphoma and PTCL not otherwise specified) with "
        "CHP. Repair addresses the objection. Near duplicate of k5, but it repairs a different cited claim (video ad 1, "
        "r2) and keeps that claim's own wording ('FDA-approved option'), so both pairs are kept.",
    ),
    approve(
        "2026-04-08_ADCETRIS_191932#k5",
        "Checked against 1.5 (p1). Repairs r3 (video ads 1 to 3) by replacing 'certain previously untreated "
        "CD30-expressing peripheral T-cell lymphomas' with the full 1.5 population and subtypes, keeping the original's "
        "CHP expansion and 'is approved for adults' wording. Accurate and complete; repair addresses the objection.",
    ),
    # ---------------------------------------------------------------- 2026-04-22 NIKTIMVO (DTC webpages)
    approve(
        "2026-04-22_NIKTIMVO_192125#k1",
        "Checked against 14 Clinical Studies (p1 AGAVE-201 open label, randomized across dose regimens only, recurrent or "
        "refractory cGVHD after at least 2 lines of systemic therapy; p3; p28 ORR through Cycle 7 Day 1), Table 5 (59 of "
        "79, 75%, 95% CI 64 to 84; complete response 0%) and 2.1 (0.3 mg/kg every 2 weeks is the recommended dosage). "
        "Design, population, endpoint, time point and magnitude match and the all partial response qualifier is stated; "
        "no comparison is implied.",
    ),
    approve(
        "2026-04-22_NIKTIMVO_192125#k2",
        "Checked against 1 Indications and Usage (p1). Complete: cGVHD after failure of at least two prior lines of "
        "systemic therapy in adults and children weighing at least 40 kg.",
    ),
    approve(
        "2026-04-22_NIKTIMVO_192125#k3",
        "Checked against 5.1 Infusion-Related Reactions (p1 18% in AGAVE-201, p2 monitoring, signs and actions) and the "
        "Patient Information (p2). Frequency, seriousness, monitoring and the symptom list match the label in patient "
        "wording; nothing is softened.",
    ),
    approve(
        "2026-04-22_NIKTIMVO_192125#k4",
        "Checked against 14 p28 and Table 5 (p30, p32, p33). FDA objected that '75% of people experienced a response' "
        "suggested complete responses; the repair says the 59 of 79 (75%) were partial responses through Cycle 7 Day 1 "
        "and that no one had a complete response. Accurate; repair addresses the objection.",
    ),
    approve(
        "2026-04-22_NIKTIMVO_192125#k5",
        "Checked against 14 p28 and Table 5. FDA objected to 'fast' (median time to first response 1.5 months, range 0.9 "
        "to 5.1) and 'lasting' (median duration of response 1.9 months); the repair drops both words, says the responses "
        "were partial, and gives both medians exactly as labeled. Accurate; repair addresses the objection.",
    ),
    # ---------------------------------------------------------------- 2026-05-26 SUCRAID (HCP emails)
    approve(
        "2026-05-26_SUCRAID_192843#k1",
        "Checked against Clinical Studies (p1 double-blind, multi-site crossover in 28 children about 5 months to 12 years "
        "with confirmed CSID on a sucrose containing diet, dose response between the two higher and the two lower doses, "
        "primary endpoints; p3 second study with inconsistent primary results). The claim keeps the label's dose response "
        "framing of the comparison and discloses the inconsistent second study.",
    ),
    approve(
        "2026-05-26_SUCRAID_192843#k2",
        "Checked against Dosage and Administration (p2, p3, p5, p8, p9). Weight based dose, with each meal or snack, the "
        "allowed and excluded mixing liquids, and split dosing match; leaving out the do not heat instruction does not "
        "change the meaning.",
    ),
    approve(
        "2026-05-26_SUCRAID_192843#k3",
        "Checked against Warnings (p2 to p4), Contraindications (p1) and Precautions (p2, p4). The severe hypersensitivity "
        "warning with papain, the contraindication, the blood glucose precaution in diabetes and the isomaltase and "
        "starch restriction precaution keep the label's scope.",
    ),
    approve(
        "2026-05-26_SUCRAID_192843#k4",
        "Checked against Indications and Usage (p2), Clinical Pharmacology (p4) and Precautions (p4). FDA objected that "
        "'IBS-like symptoms' implied use in IBS and treatment of all of CSID; the repair limits the question to patients "
        "with CSID, states the indication (sucrase deficiency, which is part of CSID, 5 months and older) and that Sucraid "
        "does not replace isomaltase. The symptoms named are those the label ties to unabsorbed sucrose. Repair addresses "
        "the objection.",
    ),
    approve(
        "2026-05-26_SUCRAID_192843#k5",
        "Checked against Indications and Usage (p2) and Description (p4, oral enzyme replacement therapy). The repair "
        "replaces 'for the treatment of CSID' with the labeled indication (sucrase deficiency, which is part of CSID, "
        "adults and children 5 months and older) and drops 'the only FDA-approved', which the label cannot support. "
        "Repair addresses the indication objection.",
    ),
    # ---------------------------------------------------------------- 2026-06-22 PHOTOFRIN (MOA videos)
    approve(
        "2026-06-22_PHOTOFRIN_193307#k1",
        "Checked against 14.3 (p3 multicenter, pathology blinded, randomized, controlled; p6 to p9 and p23 CR3 or better "
        "definition; p14) and Table 14 (76.8% vs 38.6%, ITT, minimum follow-up 24 months, p<0.0001). Design, population, "
        "endpoint, time frame, magnitude and comparator (omeprazole alone) match.",
    ),
    approve(
        "2026-06-22_PHOTOFRIN_193307#k2",
        "Checked against 1.1 (p1), 1.2 (p1, p2) and 1.3 (p1). All four indications are stated in full with their "
        "conditions (Nd:YAG for partially obstructing esophageal cancer, surgery and radiotherapy not indicated for "
        "microinvasive NSCLC, obstructing endobronchial NSCLC, no esophagectomy for HGD in Barrett's esophagus); the label "
        "has no further limitation of use. Cures the indication omission this letter cites (r1).",
    ),
    approve(
        "2026-06-22_PHOTOFRIN_193307#k3",
        "Checked against 5.4 Photosensitivity (p1) and 5.5 Ocular Sensitivity (p1). Universal photosensitivity, the 30 day "
        "precautions, possible duration of 90 days or more, and the sunglasses instruction match the label.",
    ),
    approve(
        "2026-06-22_PHOTOFRIN_193307#k4",
        "Checked against 2.3 (p5, p6), 2.1 (p2) and 5.8 (p2 'mandatory debridement bronchoscopy'). FDA objected that "
        "'Debridement may be performed' made debridement optional for endobronchial tumors; the repair limits the "
        "statement to endobronchial tumors and says debridement must be performed 2 to 3 days after each light "
        "administration and before a second light treatment. It is correctly not extended to esophageal cancer, where the "
        "label calls debridement optional (2.3 p2). Repair addresses the objection.",
    ),
    approve(
        "2026-06-22_PHOTOFRIN_193307#k5",
        "Checked against 12.1 Mechanism of Action (p1, p2). FDA objected to a definitive, quantified claim of selectively "
        "destroying cancer cells up to 1.2 cm, which the label does not support; the repair drops the 1.2 cm figure and "
        "the definitive 'selectively destroys' and restates the same mechanism in the label's own hedged terms (singlet "
        "oxygen may be generated, damage from radical reactions, selectivity from drug retention and light delivery). Low "
        "word overlap is expected because the defect is the quantified outcome itself and the label words the mechanism "
        "differently; the subject (how PDT with Photofrin damages tumor cells) is kept. Repair addresses the objection.",
    ),
    # ---------------------------------------------------------------- 2026-07-15 BEYFORTUS (professional emails)
    approve(
        "2026-07-15_BEYFORTUS_193721#k1",
        "Checked against 14.3 (p1 to p3 Trial 04 design, 1,490 infants at 35 weeks GA or more entering their first "
        "season, primary endpoint MA RSV LRTI), Table 6 (1.2% vs 5.0% through 150 days, efficacy 74.9%, 95% CI 50.6 to "
        "87.3) and p9 (relative risk reduction). Design, population, endpoint, time point, magnitude and comparator match.",
    ),
    approve(
        "2026-07-15_BEYFORTUS_193721#k2",
        "Checked against 2.1 (p3, Table 1 rows p5 and p6, p8, Table 2 row p10). First season weight based single IM dose "
        "and the second season 200 mg as two 100 mg injections regardless of weight match the label; the extra dose after "
        "cardiac surgery with bypass is a separate special case that the claim does not contradict.",
    ),
    approve(
        "2026-07-15_BEYFORTUS_193721#k3",
        "Checked against 5.1 (p1) and 5.2 (p1). Both warnings are stated with the label's scope and actions.",
    ),
    approve(
        "2026-07-15_BEYFORTUS_193721#k4",
        "Checked against 1 Indications and Usage (p1, p2). FDA objected that 'RSV disease' suggested prevention of upper "
        "and lower respiratory tract disease; the repair says RSV lower respiratory tract disease and names the first "
        "season population (a correct, narrower statement, not a broadening). It drops 'see how you can affect population "
        "health', a public health claim the label does not support (FDA cites the same idea in r4). Repair addresses the "
        "objection.",
    ),
    approve(
        "2026-07-15_BEYFORTUS_193721#k5",
        "Checked against 1 Indications and Usage (p1), 12.1 (p1) and 12.2 (p3). The repair narrows 'RSV disease' to RSV "
        "lower respiratory tract disease and drops 'starting from Day 1 after injection', an onset claim the label does not "
        "make; the added duration of protection through 5 months is the label's own sentence, kept with 'based on clinical "
        "data'. Accurate; repair addresses the objection.",
    ),
    # ---------------------------------------------------------------- 2026-07-28 FILSPARI (professional visual aid)
    approve(
        "2026-07-28_FILSPARI_194718#k1",
        "Checked against 14.1 (p1 PROTECT: randomized, double-blind, active controlled, adults with biopsy-proven primary "
        "IgAN and protein of 1.0 g/day or more on a maximally tolerated RAS inhibitor; p3 primary endpoint of the interim "
        "analysis; p6 results). The 281 patient interim analysis, week 36 UPCR decreases of 45% vs 15% with irbesartan "
        "and the 35% ratio reduction with its CI and p value match; this is the primary endpoint, not the exploratory "
        "remission endpoint FDA cited.",
    ),
    approve(
        "2026-07-28_FILSPARI_194718#k2",
        "Checked against 1.1 (p1) and 1.2 (p1). Both indications are complete (adults with primary IgAN at risk of "
        "progression, to slow kidney function decline; FSGS without nephrotic syndrome, 8 years and older, to reduce "
        "proteinuria); the label has no limitation of use.",
    ),
    approve(
        "2026-07-28_FILSPARI_194718#k3",
        "Checked against Highlights 6 (p8), 6.1 (p3) and Table 3. The list is the label's complete most common list with "
        "its 5% threshold and the PROTECT IgAN population.",
    ),
    approve(
        "2026-07-28_FILSPARI_194718#k4",
        "Checked against 1.1 (p1) and 14.1 (p1, p3, p9). FDA objected that 'kidney function preservation' implied "
        "preserved function while eGFR still fell; the repair uses the indication's 'slow kidney function decline' versus "
        "irbesartan over 110 weeks (the original's 2 years) and gives both eGFR slopes, which show continued decline. "
        "Accurate; repair addresses the objection.",
    ),
    approve(
        "2026-07-28_FILSPARI_194718#k5",
        "Checked against the boxed warning (p3, p4) and 5.1 (p1). FDA objected that 'No drug-induced liver injury' "
        "contradicted the hepatotoxicity risk; the repair states the boxed warning facts (ALT or AST at least 3 times ULN "
        "in up to 3.5%, including cases confirmed with rechallenge) and the required liver tests before and every 3 months "
        "during treatment. It keeps the subject (liver injury after Filspari) and no longer denies the risk; the REMS is "
        "not named, but nothing in the text minimizes the risk. Repair addresses the objection.",
    ),
    # ---------------------------------------------------------------- 2026-11-17 INLEXZO (HCP webpage)
    approve(
        "2026-11-17_INLEXZO_196913#k1",
        "Checked against 14.1 (p1 single arm Cohort 2 of SunRISe-1 in 83 adults with BCG-unresponsive NMIBC with CIS with "
        "or without papillary tumors, p7 outcome measures) and Table 3 (CR 82%, 95% CI 72 to 90; 51%, 35 of the 68 "
        "responders, with duration of 12 months or more). Design stated, endpoints and magnitudes match, and the duration "
        "figure is correctly given among responders.",
    ),
    approve(
        "2026-11-17_INLEXZO_196913#k2",
        "Checked against 2.2 (p1, p2) and 2.1 (p1, p2). Dose, schedule (every 3 weeks for up to 6 months, then every 12 "
        "weeks for up to 18 months), stopping rules, removal after each 3 week indwelling period and the trained provider "
        "requirement match.",
    ),
    approve(
        "2026-11-17_INLEXZO_196913#k3",
        "Checked against 6.1 (p2 safety population, p13, Table 1). The list is the label's complete most common list with "
        "its threshold (more than 15%, including laboratory abnormalities).",
    ),
    approve(
        "2026-11-17_INLEXZO_196913#k4",
        "Checked against 5.2 (p1, p2) and 14.1 (p7). FDA objected that the 92% non-progression figure was presented as "
        "efficacy when the label uses these data to support the delayed cystectomy warning; the repair states the data as "
        "the label does (7 of 83, 8%, progressed to T2 or greater) together with the warning that delaying cystectomy can "
        "lead to lethal muscle invasive or metastatic disease. Accurate; repair addresses the objection.",
    ),
]
