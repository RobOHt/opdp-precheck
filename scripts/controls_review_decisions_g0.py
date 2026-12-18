"""Review decisions, group 0 (calibration letters): RECORLEV 2023-06-07, PHEXXI 2023-10-31, REXULTI 2023-10-31."""
from controls_review_common import approve

DECISIONS = [
    # ---------------------------------------------------------------- 2023-06-07 RECORLEV (consumer webpages)
    approve(
        "2023-06-07_RECORLEV_169419#k1",
        "Checked against 14 Clinical Studies, Study 2 (p17 single arm open label design, p18 population, p20 to p22 "
        "phases, p26 primary endpoint, p27 caution). Population (94 adults), endpoint (normal mUFC at end of the "
        "6 month maintenance phase without a dose increase), magnitude (30.9%) and the label's own caution about "
        "51% discontinuation all match; the design is stated as open label with no placebo group, so nothing implies "
        "a controlled comparison. 'Normal cortisol levels' is a fair consumer rendering of mUFC at or below ULN.",
    ),
    approve(
        "2023-06-07_RECORLEV_169419#k2",
        "Checked against 1 Indications and Usage (p1, p3 limitation of use) and Medication Guide p34. Complete: adults, "
        "endogenous hypercortisolemia in Cushing's syndrome, surgery not an option or not curative, and the fungal "
        "infection limitation. Consumer paraphrase follows the Medication Guide wording.",
    ),
    approve(
        "2023-06-07_RECORLEV_169419#k3",
        "Checked against the Medication Guide (p3, p4, p15, p16, p19), which restates the boxed warning on "
        "hepatotoxicity and QT prolongation. Both boxed risks are named with their seriousness (transplant or death "
        "with ketoconazole, life threatening arrhythmia) and the monitoring statement matches; nothing is softened.",
    ),
    approve(
        "2023-06-07_RECORLEV_169419#k4",
        "Checked against Study 2 (p17, p19 to p24, p27). FDA objected that the 67% was presented as an end of study "
        "result; the repair ties 67% (63 of 94) to the end of the dose titration phase, adds the 17% (16 of 94) at the "
        "end of the extended evaluation phase and the label's caution about 51% discontinuation. The 17% omits 'without "
        "a dose increase', which makes it conservative rather than overstated. No comparison is implied for this "
        "single arm study. Repair addresses the time point objection.",
    ),
    approve(
        "2023-06-07_RECORLEV_169419#k5",
        "Checked against Study 1 (p3 design, p6 eligibility for withdrawal: stable therapeutic dose for at least 4 "
        "weeks with normal mUFC, p8, p10 to p12). FDA objected that the 52% from the enriched randomized withdrawal "
        "subset was presented as the general patient experience; the repair names the enriched population (already "
        "normal on a stable dose), the randomized withdrawal design and the placebo rate (52.4% vs 5.6%) at about 8 "
        "weeks. 'Still had normal cortisol levels' describes the end of phase status the label reports (p12). Repair "
        "addresses the objection.",
    ),
    # ---------------------------------------------------------------- 2023-10-31 PHEXXI (DTC brochure)
    approve(
        "2023-10-31_PHEXXI_173696#k1",
        "Checked against 14 Clinical Studies (p1 open label single arm AMP002, ages 18 to 35, regular cycles, dosing up "
        "to one hour before intercourse for up to 7 cycles; p2 primary endpoint). The 13.7% 7 cycle typical use "
        "cumulative pregnancy rate in 1,183 subjects is the primary endpoint and is stated with the design (no "
        "comparison group). Accurate and not misleading.",
    ),
    approve(
        "2023-10-31_PHEXXI_173696#k2",
        "Checked against 1 Indications and Usage (p1), the limitation of use (unclassified p2) and 2.1 Recommended "
        "Dosage (p1). Population, on demand use, dose and timing, and the limitation that it does not work after "
        "intercourse all match; 'before each act' carries the label's one dose per act instruction.",
    ),
    approve(
        "2023-10-31_PHEXXI_173696#k3",
        "Checked against Highlights 6 (p3), Table 1 (all ten reactions at 2% or more) and 5.1 Cystitis and "
        "Pyelonephritis. The list is complete with the label's 2% threshold, rendered with the patient information "
        "wording, and the cystitis and pyelonephritis warning keeps its scope (one serious case requiring "
        "hospitalization; avoid with recurrent UTI or urinary tract abnormalities).",
    ),
    approve(
        "2023-10-31_PHEXXI_173696#k4",
        "Checked against 14 Clinical Studies (p1, p2). FDA objected to the per act of intercourse analysis (99%), which "
        "is not a validated contraceptive efficacy measure; the only honest repair replaces it with the label's measure, "
        "so low word overlap is expected. 101 pregnancies, 1,183 subjects, 4,769 evaluable cycles and the 13.7% 7 cycle "
        "typical use rate are all verbatim facts from p2, and the study is not presented as controlled. Repair "
        "addresses the objection.",
    ),
    approve(
        "2023-10-31_PHEXXI_173696#k5",
        "Checked against 14 Clinical Studies p2. Replaces the per act '99% of the time' with the label's primary "
        "endpoint, a 13.7% 7 cycle typical use pregnancy rate, which is what FDA said the PI supports. Accurate; repair "
        "addresses the objection. Shares the 13.7% figure with k4 but repairs a different cited sentence (r2).",
    ),
    # ---------------------------------------------------------------- 2023-10-31 REXULTI (DTC TV and banner)
    approve(
        "2023-10-31_REXULTI_173730#k1",
        "Checked against 14.1 (p1 population with inadequate response to antidepressants, p2 dose arms, p3 MADRS 0 to "
        "60, p4 superiority of 2 mg and 3 mg) and Table 12 rows (2 mg -8.4 vs placebo -5.2 in Study 1; 3 mg -8.3 vs "
        "placebo -6.3 in Study 2). Design, population, endpoint, week 6 time point, magnitudes and comparators match; "
        "the 1 mg arm is not claimed.",
    ),
    approve(
        "2023-10-31_REXULTI_173730#k2",
        "Checked against 1 Indications and Usage (p2, p8) and the boxed warning statement that safety and effectiveness "
        "are not established in pediatric MDD. Complete for the MDD indication this DTC campaign promotes (adjunct to "
        "an antidepressant, adults).",
    ),
    approve(
        "2023-10-31_REXULTI_173730#k3",
        "Checked against the boxed warning (both paragraphs) and the Medication Guide p2. Both boxed risks are stated "
        "with the label's scope (increased mortality in elderly patients with dementia-related psychosis and the "
        "approval limit; suicidal thoughts and actions in people 24 and younger), in Medication Guide wording.",
    ),
    approve(
        "2023-10-31_REXULTI_173730#k4",
        "Checked against 14.1 (p1, p3, p4) and Table 12 (p6, p7). FDA objected that the relative '62% more' implied a "
        "62% symptom reduction; the repair replaces it with the absolute MADRS changes (8.4 vs 5.2 points, Study 1, "
        "week 6) with the baseline of about 27 on the 0 to 60 scale and the placebo comparator. 2 mg was tested only in "
        "Study 1, so this is not selective. Near duplicate of k5, but it repairs a different cited claim (TV voiceover, "
        "r1) and keeps that claim's own wording, so both pairs are kept.",
    ),
    approve(
        "2023-10-31_REXULTI_173730#k5",
        "Checked against 14.1 (p1, p3, p4) and Table 12 (p6, p7). Repairs the banner claim (r2) the same way as k4: "
        "absolute MADRS changes with comparator and baseline replace the relative 62%, and 'in one 6-week study' "
        "signals that the figures are from one of the two studies. Accurate; repair addresses the objection.",
    ),
]
