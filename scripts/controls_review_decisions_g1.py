"""Review decisions, group 1: SLYND 2023-08-11, AUVI-Q 2024-07-17, KRAZATI 2024-08-01, UBRELVY 2024-08-29,
HEMADY 2025-02-03, LYTGOBI 2025-03-21, NEXTSTELLIS 2025-04-28, ADZENYS XR-ODT 2025-09-09, ANKTIVA 2025-09-09 (188898)."""
from controls_review_common import approve, fix, reject

DECISIONS = [
    # ---------------------------------------------------------------- 2023-08-11 SLYND (sponsored post, HCP voice)
    approve(
        "2023-08-11_SLYND_171460#k1",
        "Checked against 14 Clinical Studies, Pregnancy Prevention (sec-58 p2, p3, p4 and Table 4). Single arm "
        "multicenter U.S. design, 953 females 35 or younger, 5,547 evaluable cycles, 17 (1.8%) pregnancies and Pearl "
        "Index 4.0 (95% CI 2.3, 6.4) all match; the design is stated, so no comparison is implied.",
    ),
    approve(
        "2023-08-11_SLYND_171460#k2",
        "Checked against 2.1 (p1 Day 1 start, Table 1 row for females with no current hormonal contraception), 2.2 "
        "(p1) and 3 (white tablet 4 mg). Start rule, 24 active plus 4 inert tablets, one daily at about the same time "
        "with a 24 hour interval all match the label.",
    ),
    approve(
        "2023-08-11_SLYND_171460#k3",
        "Checked against 5.1 Hyperkalemia (p1, p3, p4) and 4 Contraindications. Anti-mineralocorticoid activity and "
        "hyperkalemia risk in high risk females, the contraindication for predisposing conditions, and potassium "
        "checks before starting and in the first cycle for females on long term potassium raising drugs keep the "
        "label's scope. Not presented as a complete list of monitoring advice, and nothing is softened.",
    ),
    approve(
        "2023-08-11_SLYND_171460#k4",
        "Checked against 14 Effect on Bleeding Patterns (sec-59 p2, p3, Table 5) and 5.8 Bleeding Irregularities. FDA "
        "objected that 'periods on a schedule' was not demonstrated; the repair drops that promise and gives the label's "
        "CF111/303 figures (scheduled bleeding or spotting 81% at Cycle 1 to 26% at Cycle 13; unscheduled 61% to 40%), "
        "which show that scheduled bleeding becomes uncommon and unscheduled bleeding persists in 40%. 'Progestin-only' "
        "is accurate (the label calls SLYND a progestin). Repair addresses the objection.",
    ),
    # ---------------------------------------------------------------- 2024-07-17 AUVI-Q (influencer post, consumer)
    approve(
        "2024-07-17_AUVI-Q_180350#k1",
        "Checked against 1 Indications and Usage (p1, p2, p4) and the Patient Information (p24 to p26). Consumer "
        "statement follows the PPI: life threatening allergic reactions including anaphylaxis, people at risk or with a "
        "history, immediate self or caregiver use that does not replace emergency care, and the under 16.5 pounds "
        "limit. Complete.",
    ),
    approve(
        "2024-07-17_AUVI-Q_180350#k2",
        "Checked against 2 Dosage and Administration (p1 to p7, highlights p12) and PPI p42, p43. Weight bands and "
        "strengths (0.3, 0.15, 0.1 mg), single dose device, outer thigh injection through clothing all match; nothing "
        "suggests fewer doses or easier use than the label allows.",
    ),
    approve(
        "2024-07-17_AUVI-Q_180350#k3",
        "Checked against the Patient Information side effects section (p50 to p75) and 5.2, 5.3. The injection site "
        "instructions, the rare serious injection site infections and the complete PPI list of common side effects are "
        "stated as the PPI states them. 'Include' and 'may cause serious side effects' keep it from reading as a "
        "complete risk list; nothing is minimized.",
    ),
    # ---------------------------------------------------------------- 2024-08-01 KRAZATI (HCP webpage)
    approve(
        "2024-08-01_KRAZATI_180633#k1",
        "Checked against 14.1 (p1 design and eligibility, p3, p4, Table 9 rows p6 to p11). Single arm open label "
        "KRYSTAL-1, 112 patients with measurable disease after platinum and a checkpoint inhibitor, 600 mg twice daily, "
        "BICR confirmed ORR 43% (34, 53) with CR 0.9% and PR 42%, median DOR 8.5 months (6.2, 13.8) all match. DOR is "
        "given right after the ORR, so it reads as duration among responders.",
    ),
    approve(
        "2024-08-01_KRAZATI_180633#k2",
        "Checked against 1.1 (p1, p2) and highlights. Complete NSCLC indication: single agent, adults, KRAS G12C mutated "
        "locally advanced or metastatic NSCLC by an FDA-approved test, at least one prior systemic therapy, with the "
        "accelerated approval statement. The CRC indication is not claimed, which is fine.",
    ),
    approve(
        "2024-08-01_KRAZATI_180633#k3",
        "Checked against 6.1 NSCLC subsection (sec-21 p2, p4, p8 and Table 3). Population (KRYSTAL-1 NSCLC, n=116), "
        "serious 57% and fatal 11%, and the full most common list at 20% or more match the label verbatim.",
    ),
    approve(
        "2024-08-01_KRAZATI_180633#k4",
        "Checked against 14.1 (p1, Table 9 p7). FDA objected to the DCR because it includes stable disease, which a "
        "single arm trial cannot attribute to the drug; the repair keeps the headline form and swaps DCR for the label's "
        "own response endpoint (ORR, CR plus PR, the accelerated approval basis), with the BICR confirmation and the "
        "single arm design. This is the label's corresponding endpoint for the same response rate claim, so the swap is "
        "a true repair. 43% (34, 53) in 112 patients is accurate.",
    ),
    fix(
        "2024-08-01_KRAZATI_180633#k5",
        "MEDIAN DOR IN PATIENTS WHO RESPONDED TO KRAZATI: 8.5 MONTHS (95% CI: 6.2, 13.8)",
        "Checked against 14.1 (p1, Table 9 p10, footnotes p13 to p15). The repair correctly replaces the unverifiable "
        "12.5 months with the label's median DOR of 8.5 months (6.2, 13.8), which addresses FDA's objection. Changed "
        "'IN PATIENTS TAKING KRAZATI' to 'IN PATIENTS WHO RESPONDED TO KRAZATI': duration of response exists only for "
        "the confirmed responders (43% of 112), and on its own the drafted wording presents a responder measure as if "
        "it described every treated patient.",
    ),
    # ---------------------------------------------------------------- 2024-08-29 UBRELVY (DTC TV ad)
    approve(
        "2024-08-29_UBRELVY_181754#k1",
        "Checked against 14 Clinical Studies (p1 design and arms, p2 endpoints and MBS definition, Table 3 MBS row). Two "
        "randomized double blind placebo controlled trials in adults treating a migraine with moderate to severe pain; "
        "MBS freedom at 2 hours 38.6% and 38.9% with 50 mg vs 27.8% and 27.4% placebo. Co-primary endpoint, time point, "
        "magnitudes and comparators match.",
    ),
    approve(
        "2024-08-29_UBRELVY_181754#k2",
        "Checked against 1 Indications and Usage (p1, p3). Complete: acute treatment of migraine with or without aura in "
        "adults, plus the limitation that it is not for preventive treatment.",
    ),
    approve(
        "2024-08-29_UBRELVY_181754#k3",
        "Checked against 4 Contraindications, 5.1 Hypersensitivity Reactions, highlights 6 and Table 2. Both "
        "contraindications and the hypersensitivity timing (minutes, hours or days) are stated with label scope; the "
        "most common list (nausea and somnolence, at least 2% and greater than placebo) is the label's own most common "
        "statement (dry mouth appears in Table 2 only at 100 mg and is not in that statement).",
    ),
    approve(
        "2024-08-29_UBRELVY_181754#k4",
        "Checked against 14 (p1, p2) and Table 3 pain free row (p7). FDA objected that 'works fast to eliminate migraine "
        "pain' implied every patient becomes pain free quickly after one dose; the repair drops 'fast' and states the "
        "label's 2 hour pain freedom with 50 mg (19.2% and 21.8%) against placebo (11.8% and 14.3%), which shows most "
        "patients were not pain free. Accurate; repair addresses the objection.",
    ),
    approve(
        "2024-08-29_UBRELVY_181754#k5",
        "Checked against 14 (p1, p2 pain freedom defined as moderate or severe pain reduced to no pain) and Table 3 "
        "(p7). Repairs the SUPER 'quickly eliminates migraine pain' (r2): 'quickly' is gone, the 2 hour time point, the "
        "responder rates and the placebo rates are given, so the claim no longer implies pain elimination for all. The "
        "quote carries the definition and p7 carries the numbers. Near duplicate in data with k4 but it repairs a "
        "different cited claim and keeps its own wording.",
    ),
    # ---------------------------------------------------------------- 2025-02-03 HEMADY (exhibit panel, HCP)
    approve(
        "2025-02-03_HEMADY_185653#k1",
        "Checked against 1 Indications and Usage (p1) and 3 Dosage Forms. Complete: in combination with other "
        "anti-myeloma products, adults with multiple myeloma; 20 mg tablet strength is correct.",
    ),
    approve(
        "2025-02-03_HEMADY_185653#k2",
        "Checked against 2.1 Recommended Dosage and 2.2 Dose Modification for Elderly Patients (the whole of section "
        "2). Dose, frequency, regimen dependent days, food, reference to the partner products' labeling and the elderly "
        "dose reduction all match.",
    ),
    approve(
        "2025-02-03_HEMADY_185653#k3",
        "Checked against 5.4 Venous and Arterial Thromboembolism (p1, p2). Risk statement, the named partner drugs and "
        "the thromboprophylaxis advice keep the label's scope and wording; nothing is minimized.",
    ),
    # ---------------------------------------------------------------- 2025-03-21 LYTGOBI (HCP webpage)
    approve(
        "2025-03-21_LYTGOBI_185959#k1",
        "Checked against 14.1 (p1 to p5 and Table 5). Open label single arm TAS-120-101, 103 previously treated "
        "patients with FGFR2 fusions (78%) or other rearrangements (22%), 20 mg daily, IRC ORR 42% (32, 52), all "
        "partial responses (43, 42%), median DoR 9.7 months (7.6, 17.1). Design, population and figures match; DoR "
        "follows the ORR so it reads as duration among responders.",
    ),
    approve(
        "2025-03-21_LYTGOBI_185959#k2",
        "Checked against 1 Indications and Usage (p1, p2) and 2.1 Patient Selection. Complete: adults, previously "
        "treated, unresectable locally advanced or metastatic intrahepatic cholangiocarcinoma with FGFR2 fusions or "
        "other rearrangements, confirmation of the alteration before treatment, and the accelerated approval statement. "
        "It does not claim an FDA-approved test, which the label says is not available.",
    ),
    approve(
        "2025-03-21_LYTGOBI_185959#k3",
        "Checked against 6.1 (p4 population, p5 serious reactions, p9 most common). TAS-120-101 population, serious "
        "adverse reactions 39% and the complete most common list at 20% or more match the label verbatim.",
    ),
    approve(
        "2025-03-21_LYTGOBI_185959#k4",
        "Checked against 14.1 (p1, p2, Table 5 p7). Writer flagged: keeps under 40% of the original words, but the "
        "original is only '83% DCR (95% CI: 74, 89)' and the defect is the endpoint itself. FDA objected that DCR "
        "counts stable disease, which a single arm trial cannot attribute to the drug; the repair keeps the same form "
        "and gives the label's response endpoint, ORR (CR plus PR, the approval basis), 42% (32, 52), with the single "
        "arm design. Label's corresponding endpoint for the same response rate claim, so the swap is a true repair.",
    ),
    reject(
        "2025-03-21_LYTGOBI_185959#k5",
        "Checked against 14.1 (p2, Table 5 p9) and record r1. Writer flagged endpoint swap. The text itself is "
        "accurate, but it is not a repair of r1: FDA objected that PFS from the single arm FOENIX-CCA2 trial is an "
        "uninterpretable time to event result, and the label has no progression endpoint that could cure it. Swapping in "
        "median DoR changes both the endpoint and the population (all 103 treated patients for PFS, only the 43 "
        "responders for DoR), so in the PFS slot it would invite reading a responder measure as an all patient one. "
        "No honest repair of r1 exists from the label (the writer skipped the matching KRAZATI PFS and OS records r4 "
        "and r5 for the same reason), and the DoR figure is already covered by k1.",
    ),
    # ---------------------------------------------------------------- 2025-04-28 NEXTSTELLIS (HCP speaker deck)
    approve(
        "2025-04-28_NEXTSTELLIS_186470#k1",
        "Checked against 14 Clinical Studies (p2 design and population, p3 results and BMI trend). Prospective "
        "multicenter open label single arm one year C302 in females 16 to 35, 26 on-treatment pregnancies in 1,524 "
        "females over 12,763 at-risk cycles, Pearl Index 2.65 (1.73, 3.88), and the decreasing effectiveness with "
        "increasing BMI all match.",
    ),
    approve(
        "2025-04-28_NEXTSTELLIS_186470#k2",
        "Checked against 1 Indications and Usage (p1) and the limitation of use (sec-5 p2). Complete: females of "
        "reproductive potential to prevent pregnancy, with the BMI 30 or higher limitation stated in full.",
    ),
    approve(
        "2025-04-28_NEXTSTELLIS_186470#k3",
        "Checked against the boxed warning (p1). Cigarette smoking and serious cardiovascular events, the rise with age "
        "over 35 and with cigarettes smoked, and the contraindication in smokers over 35 are stated in full.",
    ),
    approve(
        "2025-04-28_NEXTSTELLIS_186470#k4",
        "Checked against 5.11 Unscheduled Bleeding and Spotting (sec-34 p2, p3). FDA objected that the slide's narrow "
        "definition (about 8% and 6%) minimized bleeding irregularities; the repair keeps the graph title and states "
        "the label's Day 4 to Day 24 definition and the label's C302 figures, 30.3% at Cycle 1 and 17.4% at Cycle 12. "
        "The text part of this graph objection is cured and the claim is accurate on its own.",
    ),
    approve(
        "2025-04-28_NEXTSTELLIS_186470#k5",
        "Checked against 5.11 (sec-34 p3). Repairs the slide 25 title (r21) under the same FDA objection about a "
        "minimizing definition: it now names unscheduled bleeding on the label's Day 4 to Day 24 definition and gives "
        "the label's mean days per cycle (0.4 at Cycle 1, 0.2 at Cycle 12) from C302. Accurate; repair addresses the "
        "objection. Related to k4 but a different measure (mean days, not share of participants).",
    ),
    # ---------------------------------------------------------------- 2025-09-09 ADZENYS XR-ODT (search ads)
    approve(
        "2025-09-09_ADZENYS-XR-ODT_WL716599#k1",
        "Checked against 14 Clinical Studies (p1 bridging statement, the pediatric study p2, p3). The claim says up "
        "front that effectiveness rests on MAS ER studies, and the randomized double blind placebo controlled study in "
        "584 children 6 to 12, teacher rated ADHD-RS-IV, all doses better than placebo over three weeks, matches the "
        "label. Omitting the enrolled subtypes (combined or hyperactive-impulsive) does not overstate the result.",
    ),
    approve(
        "2025-09-09_ADZENYS-XR-ODT_WL716599#k2",
        "Checked against 1 Indications and Usage (p1, p3). Complete: CNS stimulant for ADHD in patients 6 years and "
        "older; the label has no limitation of use.",
    ),
    approve(
        "2025-09-09_ADZENYS-XR-ODT_WL716599#k3",
        "Checked against the boxed warning (p1, p2). High potential for abuse and misuse leading to substance use "
        "disorder and addiction, overdose and death with higher risk at higher doses or by snorting or injection, and "
        "risk assessment before and during treatment are stated with the label's scope in consumer wording.",
    ),
    # ---------------------------------------------------------------- 2025-09-09 ANKTIVA 188898 (HCP webpage)
    approve(
        "2025-09-09_ANKTIVA_188898#k1",
        "Checked against 14 Clinical Studies (p1 to p3 design and endpoints, Table 3 p7 to p12). Single arm QUILT-3.032 "
        "in 77 adults with BCG-unresponsive NMIBC with CIS; 48 complete responders (62%); 58% (28) and 40% (19) of "
        "responders with response lasting at least 12 and 24 months, measured from the time of complete response, as "
        "the table footnote states. Responder denominator is named.",
    ),
    approve(
        "2025-09-09_ANKTIVA_188898#k2",
        "Checked against 2.1 Recommended Dosage (p1 to p4). Intravesical 400 mcg with BCG, weekly for 6 weeks with an "
        "optional second induction, maintenance weeks at months 4, 7, 10, 13 and 19, and optional instillations at "
        "months 25, 31 and 37 for ongoing complete response all match.",
    ),
    approve(
        "2025-09-09_ANKTIVA_188898#k3",
        "Checked against 6.1 (p2 Cohort A population, p6 serious reactions, p10 most common, Tables 1 and 2). The most "
        "common list at 15% or more including laboratory abnormalities is complete and verbatim, and serious adverse "
        "reactions in 16% match.",
    ),
]
