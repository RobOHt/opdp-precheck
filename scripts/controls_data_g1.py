"""Controls, group 1: SLYND, REXULTI, PHEXXI, AUVI-Q, KRAZATI, UBRELVY, HEMADY, LYTGOBI, NEXTSTELLIS,
TEVIMBRA, ALYMSYS, ADCETRIS.

Voice follows the letter's material: consumer copy for DTC pieces, HCP copy for HCP pieces.
"""
from controls_common import lf, rp, skip

CONTROLS = []
SKIPS = []

# ---------------------------------------------------------------- 2023-08-11 SLYND (sponsored post aimed at HCPs:
# "Offer your patients ...", so HCP voice)
L = "2023-08-11_SLYND_171460"
CONTROLS += [
    lf(L, "efficacy",
       "In Study CF111/303, a single-arm, multicenter U.S. trial, 17 of 953 females aged 35 years or younger (1.8%) "
       "reported pregnancy over 5,547 evaluable cycles with SLYND, for a Pearl Index of 4.0 (95% CI: 2.3, 6.4).",
       ["sec-58#p2", "sec-58#p3"],
       "a total of 17 (1.8%) females reported pregnancy, leading to a Pearl Index (95% CI) of 4.0 (2.3, 6.4)"),
    lf(L, "dosing",
       "For females not currently using hormonal contraception, start SLYND on the first day of menses (Day 1 "
       "start). Patients take one tablet daily for 28 consecutive days: one white active tablet (4 mg "
       "drospirenone) daily for the first 24 days, then one green inert tablet daily for the following 4 days, at "
       "about the same time each day so the interval between tablets is always 24 hours.",
       ["S2.1#p1", "S2.1#p3", "S2.2#p1", "S3#p2"],
       "Take one tablet daily for 28 consecutive days; one white active tablet daily during the first 24 days and "
       "one green inert tablet daily during the 4 following days."),
    lf(L, "safety",
       "SLYND contains drospirenone, which has anti-mineralocorticoid activity, including the potential for "
       "hyperkalemia in high-risk females. SLYND is contraindicated in females with conditions that predispose to "
       "hyperkalemia, such as renal impairment, hepatic impairment, and adrenal insufficiency. Check serum potassium "
       "before "
       "starting treatment and during the first treatment cycle in females on daily, long-term medications that may "
       "increase serum potassium.",
       ["S5.1#p1", "S4#p2", "S4#p3", "S4#p5"],
       "should have their serum potassium concentration checked prior to starting treatment and during the first "
       "treatment cycle"),
    # r2: "periods on a schedule" was not shown; replace the schedule promise with the label's bleeding pattern
    # data from Study CF111/303. "Estrogen-free" becomes "progestin-only": the label calls SLYND "a progestin"
    # and never uses "estrogen-free", which can read as an implied safety or suitability claim.
    rp(L, f"{L}#r2",
       "Offer your patients progestin-only birth control, and let them know what to expect: in Study CF111/303, the "
       "share of females with scheduled bleeding or spotting decreased from 81% in Cycle 1 to 26% in Cycle 13, and "
       "unscheduled bleeding or spotting decreased from 61% to 40%.",
       ["S1#p1", "S11#p1", "sec-59#p2", "sec-59#p3"],
       "the percentage of females with scheduled bleeding or spotting decreased from 81% in Cycle 1 to 26% in "
       "Cycle 13",
       lint_ok=("only",)),  # "progestin-only" is the product class, not an exclusivity claim
]

# ---------------------------------------------------------------- 2023-10-31 REXULTI (DTC TV ad + banner, MDD)
L = "2023-10-31_REXULTI_173730"
MDD = "S14.1"
CONTROLS += [
    lf(L, "efficacy",
       "In two 6-week placebo-controlled studies of adults with depression who still had symptoms after "
       "antidepressant treatment, adding Rexulti to an antidepressant reduced depression symptoms more than adding "
       "placebo at the 2 mg and 3 mg doses. On the 60-point MADRS depression scale, scores fell by an average of "
       "8.4 points with Rexulti 2 mg versus 5.2 points with placebo in one study, and by 8.3 points with Rexulti "
       "3 mg versus 6.3 points with placebo in the other.",
       [f"{MDD}#p1", f"{MDD}#p2", f"{MDD}#p3", f"{MDD}#p4", f"{MDD}#p6", f"{MDD}#p7", f"{MDD}#p9", f"{MDD}#p10"],
       "In Studies 1 and 2, REXULTI (plus ADT) 2 mg once daily and 3 mg once daily were superior to placebo plus "
       "ADT in reducing mean MADRS total scores."),
    lf(L, "indication",
       "Rexulti is a prescription medicine used along with an antidepressant to treat major depressive disorder "
       "(MDD) in adults. It is not known if Rexulti is safe and effective in children with MDD.",
       ["S1#p2", "S1#p8", "sec-4#p2"],
       "Use as an adjunctive therapy to antidepressants for the treatment of major depressive disorder (MDD) in "
       "adults",
       lint_ok=("safe",)),
    lf(L, "safety",
       "Rexulti may cause serious side effects. Elderly people with dementia-related psychosis who take medicines "
       "like Rexulti have an increased risk of death, and Rexulti is not approved for people with dementia-related "
       "psychosis without agitation that may happen with dementia due to Alzheimer's disease. Rexulti and "
       "antidepressant medicines may increase suicidal thoughts and actions in some people 24 years of age and "
       "younger, especially within the first few months of treatment or when the dose is changed.",
       ["sec-3#p2", "sec-4#p2", "sec-137#p2"],
       "Antidepressants increased the risk of suicidal thoughts and behaviors in patients aged 24 years and "
       "younger in short-term studies.",
       # "within the first few months" is the Medication Guide's own time window, not an exclusivity claim.
       lint_ok=("first",)),
    # r1: the 62% is a relative difference; give the absolute MADRS changes, comparator and baseline instead,
    # name the dose the data come from, and drop "proven".
    rp(L, f"{L}#r1",
       "When added to an antidepressant, REXULTI 2 mg was shown to reduce depression symptoms more than the "
       "antidepressant plus placebo. In a 6-week study, MADRS depression scores fell by an average of 8.4 points "
       "with REXULTI 2 mg versus 5.2 points with placebo, from an average starting score of 27 on a 60-point scale.",
       [f"{MDD}#p1", f"{MDD}#p3", f"{MDD}#p4", f"{MDD}#p6", f"{MDD}#p7"],
       "Treatment Group: REXULTI (2 mg/day) + ADT | N: 175 | Mean Baseline Score (SD): 26.9 (5.7) | LS Mean Change "
       "from Baseline (SE): -8.4 (0.6)"),
    # r2: same relative 62% with no comparator; state the comparator and the absolute changes from baseline.
    rp(L, f"{L}#r2",
       "When added to an antidepressant, Rexulti was shown to provide a greater reduction in depression symptoms "
       "than placebo added to an antidepressant: in one 6-week study, MADRS scores fell by an average of 8.4 "
       "points with Rexulti 2 mg versus 5.2 points with placebo, in patients who started at an average score of "
       "27 on a 60-point scale.",
       [f"{MDD}#p1", f"{MDD}#p3", f"{MDD}#p4", f"{MDD}#p6", f"{MDD}#p7"],
       "Treatment Group: Placebo + ADT | N: 178 | Mean Baseline Score (SD): 27.3 (5.6) | LS Mean Change from "
       "Baseline (SE): -5.2 (0.6)"),
]

# ---------------------------------------------------------------- 2023-10-31 PHEXXI (DTC brochure)
L = "2023-10-31_PHEXXI_173696"
CONTROLS += [
    lf(L, "efficacy",
       "In an open-label clinical study with no comparison group, women aged 18 to 35 with regular menstrual cycles "
       "used Phexxi up to one hour before each act of vaginal sex for up to 7 cycles. Among the 1,183 women with "
       "evaluable cycles, the typical-use pregnancy rate over 7 cycles was 13.7%.",
       ["S14#p1", "S14#p2"],
       "The 7-cycle cumulative pregnancy rate was 13.7% (95% CI: 10.0%, 17.5%)"),
    lf(L, "indication",
       "Phexxi is a prescription vaginal gel used by females of reproductive potential to prevent pregnancy as an "
       "on-demand form of birth control. Use one pre-filled applicator (5 grams) in the vagina immediately before "
       "or up to one hour before each act of vaginal sex. Phexxi does not prevent pregnancy if it is used after "
       "sex.",
       ["S1#p1", "sec-3#p2", "S2.1#p1"],
       "PHEXXI is not effective for the prevention of pregnancy when administered after intercourse"),
    lf(L, "safety",
       "In clinical studies, the most common side effects of Phexxi (in 2% or more of women) were vaginal burning, "
       "vaginal itching, vaginal yeast infection, urinary tract infection, discomfort around the vaginal area, "
       "bacterial vaginosis, vaginal discharge, discomfort in the genital area, pain while passing urine, and "
       "vaginal pain. Bladder and kidney infections have also been reported, one of them serious enough to "
       "require hospitalization, so avoid Phexxi if you have a history of repeated urinary tract infections or "
       "urinary tract problems.",
       ["S6#p3", "sec-14#p4", "sec-37#p2", "S5.1#p1"],
       "Most common adverse reactions (≥2%) were vulvovaginal burning sensation, vulvovaginal pruritus, "
       "vulvovaginal mycotic infection, urinary tract infection, vulvovaginal discomfort, bacterial vaginosis, "
       "vaginal discharge, genital discomfort, dysuria, and vulvovaginal pain."),
    # r1: the per act analysis is not in the PI and is not a validated measure; use the PI's 7-cycle pregnancy
    # rate from the same 101 pregnancies.
    rp(L, f"{L}#r1",
       "And in the clinical study, 101 pregnancies occurred among 1,183 women over 4,769 evaluable cycles, a "
       "7-cycle typical use pregnancy rate of 13.7%.",
       ["S14#p1", "S14#p2"],
       "A total of 101 on-treatment pregnancies occurred in 1183 subjects contributing 4769 evaluable natural "
       "cycles."),
    # r2: "99% of the time" restates the per act figure; state the PI's typical use pregnancy rate instead.
    rp(L, f"{L}#r2",
       "This means the pregnancy rate with typical use of Phexxi was 13.7% over 7 cycles.",
       ["S14#p2"],
       "The 7-cycle cumulative pregnancy rate was 13.7%"),
]

# ---------------------------------------------------------------- 2024-07-17 AUVI-Q (influencer post, consumer;
# no Clinical Studies section, no checkable claim records)
L = "2024-07-17_AUVI-Q_180350"
PPI = "JB200"
CONTROLS += [
    lf(L, "indication",
       "Auvi-Q is a prescription medicine used to treat life-threatening allergic reactions, including "
       "anaphylaxis, in people who are at risk for or have a history of serious allergic reactions. Auvi-Q is for "
       "immediate self (or caregiver) use and does not take the place of emergency medical care, so get emergency "
       "medical help right away after using it. It is not known if Auvi-Q is safe and effective in children who "
       "weigh less than 16.5 pounds (7.5 kg).",
       ["JB010#p1", "JB010#p4", f"{PPI}#p24", f"{PPI}#p25", f"{PPI}#p26"],
       "AUVI-Q is a prescription medicine used to treat life-threatening allergic reactions including anaphylaxis "
       "in people who are at risk for or have a history of serious allergic reactions.",
       lint_ok=("safe",)),
    lf(L, "dosing",
       "Auvi-Q comes in three dose strengths chosen by body weight: 0.3 mg for people who weigh 66 pounds (30 kg) "
       "or more, 0.15 mg for 33 to 66 pounds (15 to 30 kg), and 0.1 mg for 16.5 to 33 pounds (7.5 to 15 kg). Each "
       "Auvi-Q holds a single dose, injected into the outer thigh, through clothing if needed.",
       ["JB020#p1", "JB020#p2", "JB020#p3", "JB020#p4", "JB020#p5", "JB020#p6", f"{PPI}#p43"],
       "Patients 15 to 30 kg (33 to 66 pounds): AUVI-Q 0.15 mg"),
    lf(L, "safety",
       "Auvi-Q may cause serious side effects. Inject it into the outer thigh; do not inject it into veins, "
       "buttocks, fingers, toes, hands, or feet, and if you accidentally inject it into any other part of your "
       "body, go to the nearest hospital emergency room right away. Rarely, infections can develop at the "
       "injection site within a few days of an injection, and some can be serious. Common side effects include a "
       "fast, irregular, or pounding heartbeat, sweating, shakiness, headache, paleness, feelings of over "
       "excitement, nervousness, or anxiety, weakness, dizziness, nausea and vomiting, and breathing problems.",
       [f"{PPI}#p50", f"{PPI}#p51", f"{PPI}#p52", f"{PPI}#p53", f"{PPI}#p54", f"{PPI}#p55", f"{PPI}#p62",
        f"{PPI}#p63", f"{PPI}#p64", f"{PPI}#p65", f"{PPI}#p66", f"{PPI}#p67", f"{PPI}#p68", f"{PPI}#p69",
        f"{PPI}#p70", f"{PPI}#p71", f"{PPI}#p72"],
       "Rarely, patients who use AUVI-Q may develop infections at the injection site within a few days of an "
       "injection. Some of these infections can be serious."),
]

# ---------------------------------------------------------------- 2024-08-01 KRAZATI (HCP webpage, NSCLC)
L = "2024-08-01_KRAZATI_180633"
CS = "S14.1"
CONTROLS += [
    lf(L, "efficacy",
       "In KRYSTAL-1, a multicenter, single-arm, open-label study in 112 patients with KRAS G12C-mutated locally "
       "advanced or metastatic NSCLC previously treated with a platinum-based regimen and an immune checkpoint "
       "inhibitor, KRAZATI 600 mg twice daily produced a confirmed ORR of 43% (95% CI: 34, 53) by BICR (CR 0.9%, "
       "PR 42%), with a median DOR of 8.5 months (95% CI: 6.2, 13.8).",
       [f"{CS}#p1", f"{CS}#p3", f"{CS}#p6"],
       "Objective Response Rate (95% CI) | Adagrasib (n = 112): 43 (34, 53)"),
    lf(L, "indication",
       "KRAZATI, as a single agent, is indicated for adult patients with KRAS G12C-mutated locally advanced or "
       "metastatic NSCLC, as determined by an FDA-approved test, who have received at least one prior systemic "
       "therapy. This indication is approved under accelerated approval based on ORR and DOR; continued approval "
       "may be contingent upon verification and description of a clinical benefit in a confirmatory trial.",
       ["S1.1#p1", "S1.1#p2"],
       "as determined by an FDA-approved test [see Dosage and Administration (2.1)], who have received at least "
       "one prior systemic therapy"),
    lf(L, "safety",
       "In KRYSTAL-1 NSCLC patients treated with KRAZATI (n=116), serious adverse reactions occurred in 57% and "
       "fatal adverse reactions in 11%. The most common adverse reactions (≥20%) were diarrhea, nausea, fatigue, "
       "vomiting, musculoskeletal pain, hepatotoxicity, renal impairment, dyspnea, edema, decreased appetite, "
       "cough, pneumonia, dizziness, constipation, abdominal pain, and QTc interval prolongation.",
       ["sec-21#p2", "sec-21#p4", "sec-21#p8"],
       "The most common adverse reactions (≥ 20%) were diarrhea, nausea, fatigue, vomiting, musculoskeletal pain, "
       "hepatotoxicity, renal impairment, dyspnea, edema, decreased appetite, cough, pneumonia, dizziness, "
       "constipation, abdominal pain, and QTc interval prolongation."),
    # r1: DCR counts stable disease, which a single-arm trial cannot attribute to the drug; replace it with the
    # approval endpoint (confirmed ORR) from the same 112 patients and name the single-arm design.
    rp(L, f"{L}#r1",
       "ORR IN PATIENTS TAKING KRAZATI: 43% (n=112; 95% CI: 34, 53), confirmed by BICR in the single-arm "
       "KRYSTAL-1 trial",
       [f"{CS}#p1", f"{CS}#p7"],
       "Objective Response Rate (95% CI) | Adagrasib (n = 112): 43 (34, 53)"),
    # r6: the 12.5 months is pooled data on file; give the PI's median DOR and its CI.
    rp(L, f"{L}#r6",
       "MEDIAN DOR IN PATIENTS TAKING KRAZATI: 8.5 MONTHS (95% CI: 6.2, 13.8)",
       [f"{CS}#p1", f"{CS}#p10"],
       "Median in months (95% CI) | Adagrasib (n = 112): 8.5 (6.2, 13.8)"),
]

# ---------------------------------------------------------------- 2024-08-29 UBRELVY (DTC TV ad)
L = "2024-08-29_UBRELVY_181754"
CS = "_14_CLINICAL_STUDIES"
IND = "_1_INDICATIONS_AND"
CONTROLS += [
    lf(L, "efficacy",
       "In two placebo-controlled studies of adults treating a migraine with moderate to severe pain, 38.6% and "
       "38.9% of people who took Ubrelvy 50 mg were free of their most bothersome migraine symptom (sensitivity to "
       "light, sensitivity to sound, or nausea) 2 hours after their dose, compared with 27.8% and 27.4% of people "
       "who took placebo.",
       [f"{CS}#p1", f"{CS}#p2", f"{CS}#p11"],
       "Study 1 UBRELVY 50 mg: 38.6 | Study 1 UBRELVY 100 mg: 37.7 | Study 1 Placebo: 27.8 | Study 2 UBRELVY 50 mg: "
       "38.9 | Study 2 Placebo: 27.4"),
    lf(L, "indication",
       "Ubrelvy is a prescription medicine for the acute treatment of migraine, with or without aura, in adults. "
       "Ubrelvy is not for the preventive treatment of migraine.",
       [f"{IND}#p1", f"{IND}#p3"],
       "UBRELVY is indicated for the acute treatment of migraine with or without aura in adults."),
    lf(L, "safety",
       "Do not take Ubrelvy with strong CYP3A4 inhibitors or if you have had a serious allergic reaction to "
       "ubrogepant or any ingredient in Ubrelvy. Allergic reactions, including anaphylaxis, trouble breathing, and "
       "swelling of the face or throat, can happen minutes, hours, or days after taking Ubrelvy. The most common "
       "side effects (at least 2% and more often than with placebo) were nausea and sleepiness (somnolence).",
       ["_4_CONTRAINDICATIONS#p2", "_4_CONTRAINDICATIONS#p5", "_5_1__Hypersensitivity#p1", "sec-11#p3"],
       "Hypersensitivity reactions can occur minutes, hours, or days after administration."),
    # r1: drop "works fast" and replace "eliminate migraine pain" (implied for everyone) with the 2 hour pain
    # freedom rates for the 50 mg dose in both studies and the placebo rates.
    rp(L, f"{L}#r1",
       "One dose of Ubrelvy 50 mg left 19.2% and 21.8% of people free of migraine pain at 2 hours in two studies, "
       "compared with 11.8% and 14.3% of people who took placebo.",
       [f"{CS}#p1", f"{CS}#p2", f"{CS}#p7"],
       "Study 1 UBRELVY 50 mg: 19.2 | Study 1 UBRELVY 100 mg: 21.2 | Study 1 Placebo: 11.8 | Study 2 UBRELVY 50 mg: "
       "21.8 | Study 2 Placebo: 14.3"),
    # r2: drop "quickly" and bound "eliminates migraine pain" to the 2 hour time point with the responder and
    # placebo rates.
    rp(L, f"{L}#r2",
       "UBRELVY® 50 MG ELIMINATED MIGRAINE PAIN AT 2 HOURS FOR 19.2% AND 21.8% OF ADULTS IN TWO STUDIES, VS 11.8% "
       "AND 14.3% WITH PLACEBO",
       [f"{CS}#p1", f"{CS}#p2", f"{CS}#p7"],
       "Pain freedom was defined as a reduction of moderate or severe headache pain to no pain"),
]

# ---------------------------------------------------------------- 2025-02-03 HEMADY (HCP exhibit panel; no
# Clinical Studies section, no checkable claim records)
L = "2025-02-03_HEMADY_185653"
CONTROLS += [
    lf(L, "indication",
       "HEMADY (dexamethasone) 20 mg tablets are indicated in combination with other anti-myeloma products for the "
       "treatment of adults with multiple myeloma.",
       ["Section_1#p1", "Section_3#p1"],
       "HEMADY is indicated in combination with other anti-myeloma products for the treatment of adults with "
       "multiple myeloma (MM)."),
    lf(L, "dosing",
       "The recommended HEMADY dosage is 20 mg or 40 mg orally once daily, on specific days depending on the "
       "treatment regimen, with or without food. Refer to the Prescribing Information of the anti-myeloma products "
       "used in combination for specific HEMADY dosing; dose reduction is recommended for elderly patients due to "
       "increased toxicity.",
       ["Section_2.1#p1", "Section_2.2#p1"],
       "The recommended dosage of HEMADY is 20 mg or 40 mg, orally, once daily, on specific days depending on the "
       "treatment regimen."),
    lf(L, "safety",
       "Thromboembolism is a known adverse reaction of dexamethasone, including HEMADY, and the risk of venous and "
       "arterial thromboembolism increases significantly when it is given with anti-myeloma products such as "
       "thalidomide, lenalidomide, pomalidomide, and carfilzomib. Consider thromboprophylaxis based on each "
       "patient's underlying risk factors and the anti-myeloma drugs used.",
       ["Section_5.4#p1", "Section_5.4#p2"],
       "The risk for venous and arterial thromboembolism increases significantly when dexamethasone is "
       "administered with anti-myeloma products"),
]

# ---------------------------------------------------------------- 2025-03-21 LYTGOBI (HCP webpage)
L = "2025-03-21_LYTGOBI_185959"
CS = "S14.1"
CONTROLS += [
    lf(L, "efficacy",
       "In TAS-120-101, a multicenter, open-label, single-arm trial of 103 patients with previously treated, "
       "unresectable, locally advanced or metastatic intrahepatic cholangiocarcinoma harboring FGFR2 gene fusions "
       "or other rearrangements, LYTGOBI 20 mg once daily achieved an IRC-assessed ORR of 42% (95% CI: 32, 52; "
       "partial responses 42%), with a median DoR of 9.7 months (95% CI: 7.6, 17.1).",
       [f"{CS}#p1", f"{CS}#p2", f"{CS}#p6"],
       "ORR (95% CI) | LYTGOBI N = 103: 42% (32, 52)"),
    lf(L, "indication",
       "LYTGOBI is indicated for adult patients with previously treated, unresectable, locally advanced or "
       "metastatic intrahepatic cholangiocarcinoma harboring FGFR2 gene fusions or other rearrangements; confirm "
       "the presence of an FGFR2 gene fusion or other rearrangement before starting treatment. This indication is "
       "approved under accelerated approval based on overall response rate and duration of response, and continued "
       "approval may be contingent upon verification and description of clinical benefit in a confirmatory "
       "trial(s).",
       ["S1#p1", "S1#p2", "S2#p1", "S2.1#p1"],
       "This indication is approved under accelerated approval based on overall response rate and duration of "
       "response"),
    lf(L, "safety",
       "In TAS-120-101 (n=103), serious adverse reactions occurred in 39% of patients. The most common adverse "
       "reactions (≥20%) were nail toxicity, musculoskeletal pain, constipation, diarrhea, fatigue, dry mouth, "
       "alopecia, stomatitis, abdominal pain, dry skin, arthralgia, dysgeusia, dry eye, nausea, decreased "
       "appetite, urinary tract infection, palmar-plantar erythrodysesthesia syndrome, and vomiting.",
       ["S6.1#p4", "S6.1#p5", "S6.1#p9"],
       "The most common (≥20%) adverse reactions were nail toxicity, musculoskeletal pain, constipation, diarrhea, "
       "fatigue, dry mouth, alopecia, stomatitis, abdominal pain, dry skin, arthralgia, dysgeusia, dry eye, nausea, "
       "decreased appetite, urinary tract infection, palmar-plantar erythrodysesthesia syndrome, and vomiting."),
    # r5: DCR includes stable disease, which the single-arm trial cannot attribute to the drug; replace it with
    # the approval endpoint (ORR) and its CI, and name the single-arm design.
    rp(L, f"{L}#r5",
       "42% ORR (95% CI: 32, 52) in the single-arm TAS-120-101 trial",
       [f"{CS}#p1", f"{CS}#p7"],
       "ORR (95% CI) | LYTGOBI N = 103: 42% (32, 52)"),
    # r1: median PFS is not interpretable without a control arm; replace it with the other approval endpoint the
    # PI reports, median duration of response, keeping the original layout.
    rp(L, f"{L}#r1",
       "Median DoR, 9.7 mo (95% CI: 7.6, 17.1)",
       [f"{CS}#p2", f"{CS}#p9"],
       "Median DoR (months) (95% CI) | LYTGOBI N = 103: 9.7 (7.6, 17.1)"),
]

# ---------------------------------------------------------------- 2025-04-28 NEXTSTELLIS (HCP speaker deck)
L = "2025-04-28_NEXTSTELLIS_186470"
CONTROLS += [
    lf(L, "efficacy",
       "In C302, a prospective, multicenter, open-label, single-arm, one-year study in North America in females 16 "
       "to 35 years of age, 26 on-treatment pregnancies occurred in 1,524 females over 12,763 at-risk cycles, for "
       "an overall Pearl Index of 2.65 (95% CI: 1.73, 3.88) per 100 woman-years. A trend of decreasing "
       "effectiveness with increasing BMI was observed.",
       ["sec-86#p2", "sec-86#p3"],
       "The overall Pearl Index was 2.65 (95% CI: 1.73-3.88) per 100 woman-years of use."),
    lf(L, "indication",
       "NEXTSTELLIS (drospirenone and estetrol tablets) is indicated for use by females of reproductive potential "
       "to prevent pregnancy. Limitation of use: NEXTSTELLIS may be less effective in females with a BMI of 30 "
       "kg/m2 or higher, and in these females decreasing effectiveness may be associated with increasing BMI.",
       ["S1#p1", "S1#p2", "sec-5#p2"],
       "NEXTSTELLIS may be less effective in females with a BMI ≥ 30 kg/m2."),
    lf(L, "safety",
       "Boxed warning: cigarette smoking increases the risk of serious cardiovascular events from combined "
       "hormonal contraceptive use. This risk increases with age, particularly in females over 35 years of age, "
       "and with the number of cigarettes smoked, so NEXTSTELLIS is contraindicated in females who are over 35 "
       "years of age and smoke.",
       ["BOX#p1"],
       "CHCs, including NEXTSTELLIS, are contraindicated in females who are over 35 years of age and smoke."),
    # r20: the slide used a narrower definition of unscheduled bleeding; use the PI definition (Day 4 through
    # Day 24) and its Cycle 1 and Cycle 12 rates from C302.
    rp(L, f"{L}#r20",
       "% of Participants with Unscheduled Bleeding/Spotting (Day 4 through Day 24 of each 28-day cycle, Study "
       "C302): 30.3% at Cycle 1 and 17.4% at Cycle 12",
       ["sec-34#p3"],
       "the proportion of subjects reporting unscheduled bleeding or spotting per 28-day cycle decreased over "
       "time: 30.3% at Cycle 1 versus 17.4% at Cycle 12"),
    # r21: same definition problem for the mean number of bleeding days; use the PI's mean unscheduled
    # bleeding/spotting days per cycle at Cycle 1 and Cycle 12.
    rp(L, f"{L}#r21",
       "Mean Number of Unscheduled Bleeding/Spotting Days per Treatment Cycle (Day 4 through Day 24, Study C302): "
       "0.4 at Cycle 1 and 0.2 at Cycle 12",
       ["sec-34#p3"],
       "with a mean of 0.4 (± 1.42) bleeding days at Cycle 1, versus a mean of 0.2 (± 0.98) bleeding days at "
       "Cycle 12"),
]

# ---------------------------------------------------------------- 2025-12-15 TEVIMBRA (HCP meeting backgrounds)
L = "2025-12-15_TEVIMBRA_190494"
CS = "sec-73"
CONTROLS += [
    lf(L, "efficacy",
       "In RATIONALE-302, a randomized (1:1), open-label trial of 512 adults with unresectable advanced or "
       "metastatic ESCC who progressed on or after prior systemic chemotherapy and had not received an immune "
       "checkpoint inhibitor, TEVIMBRA 200 mg every 3 weeks significantly improved overall survival versus "
       "investigator's choice of chemotherapy: median OS 8.6 vs 6.3 months (HR 0.7; 95% CI: 0.57, 0.85; "
       "p=0.0001).",
       [f"{CS}#p2", f"{CS}#p3", f"{CS}#p4", f"{CS}#p9", f"{CS}#p11"],
       "Overall Survival | Median (months) (95% CI) | TEVIMBRA (N=256): 8.6 (7.5, 10.4) | ICC (N=256): 6.3 (5.3, "
       "7)"),
    lf(L, "dosing",
       "For ESCC or first-line gastric cancer, TEVIMBRA is given intravenously at 150 mg every 2 weeks, 200 mg "
       "every 3 weeks, 300 mg every 4 weeks, or 400 mg every 6 weeks, as a single agent or with other therapeutic "
       "agents, until disease progression or unacceptable toxicity.",
       ["S2.2#p1", "S2.2#p3"],
       "150 mg every 2 weeks OR 200 mg every 3 weeks OR 300 mg every 4 weeks OR 400 mg every 6 weeks"),
    lf(L, "safety",
       "TEVIMBRA can cause immune-mediated adverse reactions, which may be severe or fatal, in any organ system or "
       "tissue and at any time after starting treatment, including after discontinuation. Monitor patients "
       "closely, evaluate liver enzymes, creatinine, and thyroid function at baseline and periodically during "
       "treatment, and withhold or permanently discontinue TEVIMBRA depending on severity.",
       ["S5.1#p2", "S5.1#p3", "S5.1#p4"],
       "Immune-mediated adverse reactions, which may be severe or fatal, can occur in any organ system or tissue."),
    # r3: "certain upper GI cancers" hides the tumor types, PD-L1 selection, lines of therapy and required
    # chemotherapy; keep the headline and spell out the three indications.
    rp(L, f"{L}#r3",
       "APPROVED IN CERTAIN UPPER GI CANCERS: TEVIMBRA is indicated in combination with platinum-containing "
       "chemotherapy for the first-line treatment of adults with unresectable or metastatic esophageal squamous "
       "cell carcinoma (ESCC) whose tumors express PD-L1 (≥1); as a single agent for adults with unresectable or "
       "metastatic ESCC after prior systemic chemotherapy that did not include a PD-(L)1 inhibitor; and in "
       "combination with platinum and fluoropyrimidine-based chemotherapy for the first-line treatment of adults "
       "with unresectable or metastatic HER2-negative gastric or gastroesophageal junction adenocarcinoma whose "
       "tumors express PD-L1 (≥1).",
       ["S1.1#p2", "S1.1#p4", "S1.2#p1"],
       "TEVIMBRA, as a single agent, is indicated for the treatment of adults with unresectable or metastatic "
       "esophageal squamous cell carcinoma (ESCC) after prior systemic chemotherapy that did not include a "
       "PD-(L)1 inhibitor."),
]
SKIPS += [
    skip(L, f"{L}#r2",
         "'Bringing more to the table' implies an advantage over other options that the label does not support; "
         "adding the indications would cure the IND problem FDA cited but not the implied comparison."),
]

# ---------------------------------------------------------------- 2026-03-31 ALYMSYS (DTC patient brochure)
L = "2026-03-31_ALYMSYS_191883"
IND = "LINK_1f680fcc-6c93-4456-a5ec-7b4fda09215f"
CS = "LINK_b4f1ff62-c3d0-418e-8e12-8bfbf40834f4"
WOUND = "LINK_e6da16d9-3c52-4070-acd5-dfbe28cd6600"
AR = "LINK_47de2861-43fb-4aa3-8e91-582bfa07e1dc"
GIP = "LINK_ef0c5543-ca68-43c9-ae60-5118dd024069"
BLEED = "LINK_975f54a0-96a7-4320-b51c-0ee6d516a0c8"
ATE = "LINK_0202684e-5558-4aed-a4be-8b4b00b61b44"
CONTROLS += [
    lf(L, "efficacy",
       "In a double-blind study of people with previously untreated metastatic colorectal cancer, those who "
       "received bevacizumab with IFL chemotherapy (irinotecan, fluorouracil, and leucovorin) lived a median of "
       "20.3 months, compared with 15.6 months for those who received placebo with IFL.",
       [f"{CS}#p2", f"{CS}#p5"],
       "Overall Survival | Median, in months | 20.3 | 15.6"),
    lf(L, "indication",
       "Alymsys is a prescription medicine used with intravenous fluorouracil-based chemotherapy as a first-line "
       "or second-line treatment for metastatic colorectal cancer. It is also used with "
       "fluoropyrimidine-irinotecan- or fluoropyrimidine-oxaliplatin-based chemotherapy as a second-line treatment "
       "for metastatic colorectal cancer that has progressed on first-line treatment that included a bevacizumab "
       "product. Alymsys is not approved for adjuvant treatment of colon cancer.",
       [f"{IND}#p1", f"{IND}#p2", f"{IND}#p3"],
       "Limitations of Use: Alymsys is not indicated for adjuvant treatment of colon cancer"),
    lf(L, "safety",
       "Alymsys can cause wound healing problems, including serious and fatal complications. Treatment should be "
       "stopped at least 28 days before planned surgery and should not be given for at least 28 days after major "
       "surgery and until the wound has healed.",
       [f"{WOUND}#p1", f"{WOUND}#p2"],
       "Withhold for at least 28 days prior to elective surgery. Do not administer for at least 28 days following "
       "major surgery and until adequate wound healing."),
    # r5: "most side effects will resolve" minimizes risk; keep the first sentence and replace the reassurance
    # with the serious, sometimes fatal risks and the discontinuation rate from the PI.
    rp(L, f"{L}#r5",
       "It's likely that you will experience side effects from your ALYMSYS® treatment. Some side effects can be "
       "serious and sometimes fatal, such as gastrointestinal perforation, severe bleeding, and arterial blood "
       "clots, and in clinical studies 8% to 22% of patients stopped bevacizumab because of side effects.",
       [f"{AR}#p3", f"{GIP}#p1", f"{BLEED}#p1", f"{ATE}#p1"],
       "Across clinical studies, bevacizumab was discontinued in 8% to 22% of patients because of adverse "
       "reactions"),
]

# ---------------------------------------------------------------- 2026-04-08 ADCETRIS (DTC Facebook video ads, PTCL)
L = "2026-04-08_ADCETRIS_191932"
IND = "ID_72e2935e-4679-4dd9-839d-274ec1f90f69"
CS = "ID_83a1bd3d-0cf2-3e62-0361-c33e5500bf5e"
DA = "ID_4f3d2ec8-17ce-4a5b-8d42-0e1baf6cf2a8"
PROPH = "ID_cb4345e8-dca8-4d5a-acce-d3345dfa3e22"
BW = "ID_3ac3ff0e-6f57-4764-a9ca-0aa6f1828588"
CI = "ID_28FC7118-1026-8C04-D07B-F1CE6F3A457C"
CONTROLS += [
    lf(L, "efficacy",
       "In ECHELON-2, a randomized, double-blind study of 452 adults with previously untreated systemic anaplastic "
       "large cell lymphoma or other CD30-expressing peripheral T-cell lymphomas, people who received Adcetris "
       "plus CHP chemotherapy lived a median of 48.2 months without their lymphoma getting worse, compared with "
       "20.8 months for people who received CHOP chemotherapy.",
       [f"{CS}#p1", f"{CS}#p2", f"{CS}#p3", f"{CS}#p8", f"{CS}#p10"],
       "Median PFS, months (95% CI) | ADCETRIS + CHP N=226: 48.2 (35.2, NE) | CHOP N=226: 20.8 (12.7, 47.6)"),
    lf(L, "dosing",
       "For previously untreated peripheral T-cell lymphoma, Adcetris is given as a 30-minute intravenous infusion "
       "of 1.8 mg/kg (up to a maximum of 180 mg) every 3 weeks with each cycle of CHP chemotherapy, for 6 to 8 "
       "doses. A medicine called G-CSF is also given, beginning with Cycle 1.",
       [f"{DA}#p1", f"{DA}#p9", f"{PROPH}#p3"],
       "Recommended Dose: 1.8 mg/kg up to a maximum of 180 mg in combination with chemotherapy | Frequency and "
       "Duration: Administer every 3 weeks with each cycle of chemotherapy for 6 to 8 doses"),
    lf(L, "safety",
       "Adcetris can cause serious side effects, including a brain infection called progressive multifocal "
       "leukoencephalopathy (PML), caused by the JC virus, that can lead to death. Adcetris must not be used with "
       "bleomycin because of lung toxicity.",
       [f"{BW}#p1", f"{CI}#p1"],
       "JC virus infection resulting in PML and death can occur in patients receiving ADCETRIS"),
    # r2: "certain CD30-expressing T-cell lymphomas" broadens the indication; name the previously untreated
    # sALCL and other CD30-expressing PTCL subtypes from the indication.
    rp(L, f"{L}#r2",
       "ADCETRIS plus CHP is an FDA-approved option for adults with previously untreated systemic anaplastic large "
       "cell lymphoma (sALCL) or other CD30-expressing peripheral T-cell lymphomas (PTCL), including "
       "angioimmunoblastic T-cell lymphoma and PTCL not otherwise specified.",
       [f"{IND}#p1"],
       "ADCETRIS is indicated for the treatment of adult patients with previously untreated sALCL or other "
       "CD30-expressing PTCL, including angioimmunoblastic T-cell lymphoma and PTCL not otherwise specified (NOS), "
       "in combination with cyclophosphamide, doxorubicin, and prednisone."),
    # r3: "certain previously untreated CD30-expressing PTCL" hides which ones; name them as the indication does.
    rp(L, f"{L}#r3",
       "ADCETRIS plus CHP (cyclophosphamide, doxorubicin, and prednisone) is approved for adults with previously "
       "untreated systemic anaplastic large cell lymphoma or other CD30-expressing peripheral T-cell lymphomas, "
       "including angioimmunoblastic T-cell lymphoma and peripheral T-cell lymphoma not otherwise specified.",
       [f"{IND}#p1"],
       "including angioimmunoblastic T-cell lymphoma and PTCL not otherwise specified (NOS)"),
]
