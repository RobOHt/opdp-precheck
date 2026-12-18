"""Controls, group 2: ANKTIVA (x2), NIKTIMVO, SUCRAID, BEYFORTUS, FILSPARI, INLEXZO, ADZENYS XR-ODT,
APRETUDE, ATTRUBY, BIMZELX, CAMZYOS.

Voice follows the letter's material: consumer copy for DTC pieces, HCP copy for HCP pieces.
"""
from controls_common import lf, rp, skip

CONTROLS = []
SKIPS = []

# ---------------------------------------------------------------- ANKTIVA (both letters share eae31db8 v9)
A_IND = "Section_1"
A_DOSE = "Section_2.1"
A_WP = "Section_5.1"
A_AR = "Section_6.1"
A_CS = "Section_14"

# 2026-01-07 ANKTIVA (HCP + consumer webpages)
L = "2026-01-07_ANKTIVA_190567"
CONTROLS += [
    lf(L, "efficacy",
       "In QUILT-3.032, a single-arm, multicenter trial in 77 adults with BCG-unresponsive, high-risk NMIBC with "
       "carcinoma in situ (CIS), with or without Ta/T1 papillary disease, 62% of patients treated with ANKTIVA plus "
       "BCG achieved a complete response at any time (95% CI: 51, 73).",
       [f"{A_CS}#p1", f"{A_CS}#p3", f"{A_CS}#p8"],
       "Complete Response Rate (95% CI) | ANKTIVA with BCG (n=77): 62% (51, 73)"),
    lf(L, "indication",
       "ANKTIVA is used together with BCG to treat adults with BCG-unresponsive non-muscle invasive bladder cancer "
       "(NMIBC) with carcinoma in situ (CIS), with or without papillary tumors.",
       [f"{A_IND}#p1"],
       "BCG-unresponsive nonmuscle invasive bladder cancer (NMIBC) with carcinoma in situ (CIS) with or without "
       "papillary tumors"),
    lf(L, "safety",
       "For people with BCG-unresponsive carcinoma in situ (CIS), delaying bladder removal surgery (cystectomy) "
       "could lead to bladder cancer that invades the bladder muscle or spreads, which can be fatal. In the clinical "
       "trial, 10% of patients (8 of 77) treated with ANKTIVA plus BCG progressed to muscle invasive bladder cancer. "
       "If your cancer does not completely respond after a second induction course, talk with your doctor about "
       "cystectomy.",
       [f"{A_WP}#p1", f"{A_WP}#p2", f"{A_WP}#p3"],
       "10% (n = 8) progressed to muscle invasive (T2 or greater) bladder cancer"),
]
_ANK_SKIP = ("36-month cystectomy-free and disease-specific survival results are not in the PI; QUILT-3.032 is "
             "single-arm with complete response and duration of response as its only efficacy outcomes, so no "
             "label-only wording keeps this claim and makes it accurate.")
SKIPS += [skip(L, f"{L}#r{n}", _ANK_SKIP) for n in (1, 2, 3, 4)]

# 2025-09-09 ANKTIVA (HCP webpage)
L = "2025-09-09_ANKTIVA_188898"
CONTROLS += [
    lf(L, "efficacy",
       "In the single-arm QUILT-3.032 trial, 48 of 77 patients with BCG-unresponsive NMIBC with CIS achieved a "
       "complete response with ANKTIVA plus BCG. Of these 48 complete responders, 58% had a duration of response of "
       "12 months or longer and 40% had a duration of response of 24 months or longer, measured from the time "
       "complete response was achieved.",
       [f"{A_CS}#p1", f"{A_CS}#p10", f"{A_CS}#p11", f"{A_CS}#p12"],
       "% (n) with duration ≥ 12 months | ANKTIVA with BCG (n=77): 58% (28)"),
    lf(L, "dosing",
       "ANKTIVA 400 mcg is given intravesically with BCG once a week for 6 weeks for induction (a second induction "
       "course may be given if complete response is not achieved at month 3), then once a week for 3 weeks at "
       "months 4, 7, 10, 13, and 19 for maintenance. Patients with an ongoing complete response at month 25 and later may "
       "receive additional maintenance instillations once a week for 3 weeks at months 25, 31, and 37.",
       [f"{A_DOSE}#p1", f"{A_DOSE}#p2", f"{A_DOSE}#p3"],
       "ANKTIVA is recommended at a dose of 400 mcg administered intravesically with BCG once a week for 6 weeks"),
    lf(L, "safety",
       "The most common (≥15%) adverse reactions with ANKTIVA plus BCG, including laboratory test abnormalities, "
       "were increased creatinine, dysuria, hematuria, urinary frequency, micturition urgency, urinary tract "
       "infection, increased potassium, musculoskeletal pain, chills, and pyrexia. Serious adverse reactions "
       "occurred in 16% of patients.",
       [f"{A_AR}#p10", f"{A_AR}#p6"],
       "The most common (≥15%) adverse reactions, including laboratory test abnormalities, were increased "
       "creatinine, dysuria, hematuria"),
]
SKIPS += [skip(L, f"{L}#r{n}", _ANK_SKIP) for n in (1, 2)]

# ---------------------------------------------------------------- 2026-04-22 NIKTIMVO (DTC webpages)
L = "2026-04-22_NIKTIMVO_192125"
N_IND = "LINK_9843bae4-580b-4b02-b9e6-2f02e13d35bb"
N_CS = "LINK_03ace978-f161-47bd-87a1-0558f1b13c16"
N_IRR = "LINK_150fe597-0312-4b6c-a287-d83d103e1bf4"
N_PPI = "LINK_7de3c0f1-bc78-4a2d-9b2f-57b783429e1e"
CONTROLS += [
    lf(L, "efficacy",
       "In AGAVE-201, an open-label study, 75% (95% CI: 64, 84) of the 79 people with chronic GVHD treated with the "
       "recommended Niktimvo dose (0.3 mg/kg every 2 weeks), all of whom had received at least 2 prior lines of "
       "systemic therapy, had a response through Cycle 7 Day 1. All of these responses were partial responses; no "
       "one had a complete response.",
       [f"{N_CS}#p1", f"{N_CS}#p3", f"{N_CS}#p28", f"{N_CS}#p30", f"{N_CS}#p31", f"{N_CS}#p32"],
       "Overall response rate, n (%) | NIKTIMVO 0.3 mg/kg every 2 weeks (N = 79): 59 (75%)"),
    lf(L, "indication",
       "Niktimvo is a prescription medicine used to treat chronic graft-versus-host disease (chronic GVHD) in adults "
       "and children who weigh at least 40 kg, after at least two prior lines of systemic therapy have failed.",
       [f"{N_IND}#p1"],
       "after failure of at least two prior lines of systemic therapy in adult and pediatric patients weighing at "
       "least 40 kg"),
    lf(L, "safety",
       "Infusion-related reactions are common with Niktimvo and can be serious; in the clinical trial, 18% of people "
       "had an infusion-related reaction. Your healthcare provider will monitor you for infusion-related reactions "
       "and may temporarily or completely stop Niktimvo if you have one. Tell your healthcare provider right away if "
       "you get fever, chills, rash, flushing, shortness of breath, trouble breathing, nausea, vomiting, or symptoms "
       "of high blood pressure during an infusion.",
       [f"{N_PPI}#p2", f"{N_IRR}#p1", f"{N_IRR}#p2"],
       "Infusion-related reactions are common with NIKTIMVO and can be serious."),
    # r2: every responder was a partial responder; say so and give the time point of the ORR.
    rp(L, f"{L}#r2",
       "75% of people (59 out of 79) experienced a partial response through Cycle 7 Day 1; no one had a complete "
       "response.",
       [f"{N_CS}#p28", f"{N_CS}#p30", f"{N_CS}#p32", f"{N_CS}#p33"],
       "Partial response, n (%) | NIKTIMVO 0.3 mg/kg every 2 weeks (N = 79): 59 (75%)"),
    # r3: "fast and lasting" is contradicted by the median time to response (1.5 months) and the median duration
    # of response (1.9 months); drop both words and state the medians and the range. Every response in the
    # label was partial (r2), so say "partial responses" rather than leave "responses" unqualified.
    rp(L, f"{L}#r3",
       "Niktimvo may offer partial responses: in the study, the median time to first response was 1.5 months "
       "(range, 0.9 to 5.1 months), and the median duration of response was 1.9 months.",
       [f"{N_CS}#p28", f"{N_CS}#p32", f"{N_CS}#p33"],
       "The median time to first response was 1.5 months (range, 0.9 to 5.1 months).",
       lint_ok=("first",)),
]

# ---------------------------------------------------------------- 2026-05-26 SUCRAID (HCP emails)
L = "2026-05-26_SUCRAID_192843"
CONTROLS += [
    lf(L, "efficacy",
       "In a double-blind, multi-site, crossover trial in 28 pediatric patients (approximately 5 months to 12 years "
       "of age) with confirmed CSID who were challenged with an ordinary sucrose-containing diet, a dose-response "
       "relationship was shown: the two higher doses of Sucraid were associated with significantly fewer total "
       "stools and higher proportions of patients with lower total symptom scores, the primary efficacy endpoints. "
       "A second study of similar design had inconsistent results on the primary efficacy parameters.",
       ["clinStudies#p1", "clinStudies#p3"],
       "The two higher doses of sacrosidase were associated with significantly fewer total stools and higher "
       "proportions of patients having lower total symptom scores, the primary efficacy end-points."),
    lf(L, "dosing",
       "Sucraid is dosed by body weight and given orally with each meal or snack: 8,500 International Units (1 mL) "
       "for patients weighing 15 kg or less, and 17,000 International Units (2 mL) for patients weighing more than "
       "15 kg. Mix it with cold or room temperature water, milk, or infant formula (not fruit juice), and give half "
       "the dose at the beginning of the meal or snack and the other half during it.",
       ["dosageAdministration#p2", "dosageAdministration#p3", "dosageAdministration#p5",
        "dosageAdministration#p8", "dosageAdministration#p9"],
       "17,000 International Units (2 mL) administered orally with each meal or snack"),
    lf(L, "safety",
       "Severe hypersensitivity reactions, including wheezing, rash, and pruritus, have been reported with Sucraid, "
       "which contains papain; Sucraid is contraindicated in patients known to be hypersensitive to yeast, yeast "
       "products, glycerin (glycerol), or papain. Sucraid may increase blood glucose concentrations, so monitor "
       "blood glucose in patients with diabetes mellitus. Because Sucraid does not replace isomaltase, patients may "
       "still experience symptoms of CSID; consider dietary starch restriction.",
       ["warnings#p2", "contraindications#p1", "precautions#p2", "precautions#p4"],
       "Severe hypersensitivity reactions, including wheezing, rash, and pruritis, have been reported with "
       "administration of Sucraid."),
    # r1: the IBS-like framing implies Sucraid treats IBS; narrow the population to CSID (where the label
    # describes these symptoms) and state the indicated scope (sucrase deficiency, 5 months and older).
    rp(L, f"{L}#r1",
       "Do you have patients with congenital sucrase-isomaltase deficiency (CSID) suffering with gas, bloating, "
       "diarrhea, and/or nausea? Sucraid is indicated for the treatment of sucrase deficiency, which is part of "
       "CSID, in patients 5 months of age and older; it does not replace isomaltase.",
       ["clinPharm#p4", "indicationsUsage#p2", "precautions#p4"],
       "indicated for the treatment of sucrase deficiency, which is part of congenital sucrase-isomaltase "
       "deficiency (CSID), in adult and pediatric patients 5 months of age and older"),
    # r3: "the only FDA-approved ... for the treatment of CSID" broadens the indication and adds an exclusivity
    # claim the label cannot support; drop "only FDA-approved" and give the indicated scope.
    rp(L, f"{L}#r3",
       "Learn more about Sucraid, an oral enzyme replacement therapy for the treatment of sucrase deficiency, which "
       "is part of CSID, in adult and pediatric patients 5 months of age and older.",
       ["description#p4", "indicationsUsage#p2"],
       "is indicated for the treatment of sucrase deficiency, which is part of congenital sucrase-isomaltase "
       "deficiency (CSID), in adult and pediatric patients 5 months of age and older"),
]

# ---------------------------------------------------------------- 2026-07-15 BEYFORTUS (professional emails)
L = "2026-07-15_BEYFORTUS_193721"
CONTROLS += [
    lf(L, "efficacy",
       "In Trial 04, a randomized, double-blind, placebo-controlled trial in 1,490 term and late preterm infants "
       "(≥35 weeks GA) entering their first RSV season, the incidence of medically attended RSV lower respiratory "
       "tract infection (MA RSV LRTI) through 150 days post dose was 1.2% with BEYFORTUS vs 5.0% with placebo, an "
       "efficacy of 74.9% (95% CI: 50.6, 87.3) based on relative risk reduction.",
       ["S14.3#p1", "S14.3#p2", "S14.3#p3", "S14.3#p6", "S14.3#p7", "S14.3#p9"],
       "BEYFORTUS | N: 994 | Incidence % (n): 1.2% (12) | Efficacy (95% CI): 74.9% (50.6, 87.3)",
       lint_ok=("first",)),
    lf(L, "dosing",
       "BEYFORTUS is a single intramuscular injection for the first RSV season, dosed by body weight: 50 mg for "
       "infants weighing less than 5 kg and 100 mg for infants weighing 5 kg or more. For children up to 24 months "
       "of age who remain at increased risk for severe RSV disease in their second RSV season, the dose is 200 mg "
       "given as two 100 mg IM injections, regardless of body weight.",
       ["S2.1#p3", "S2.1#p5", "S2.1#p6", "S2.1#p8", "S2.1#p10"],
       "Up to 24 months of age | Recommended Dosage: 200 mg administered as two IM injections of (2 × 100 mg)",
       lint_ok=("first",)),
    lf(L, "safety",
       "Serious hypersensitivity reactions, including urticaria, dyspnea, cyanosis, and/or hypotonia, have been "
       "reported following BEYFORTUS administration, and anaphylaxis has been observed with human IgG1 monoclonal "
       "antibodies; if signs of anaphylaxis or other clinically significant hypersensitivity reactions occur, "
       "initiate appropriate treatment. As with other IM injections, give BEYFORTUS with caution to infants and "
       "children with thrombocytopenia, any coagulation disorder, or on anticoagulation therapy.",
       ["S5.1#p1", "S5.2#p1"],
       "These reactions included urticaria, dyspnea, cyanosis, and/or hypotonia."),
    # r1: "RSV disease" broadens the indication (RSV lower respiratory tract disease only), and the population
    # health clause has no support in the label; name the indicated disease and population, drop the clause.
    rp(L, f"{L}#r1",
       "Help prevent RSV lower respiratory tract disease in neonates and infants born during or entering their "
       "first RSV season with BEYFORTUS®.",
       ["S1#p1", "S1#p2"],
       "BEYFORTUS is indicated for the prevention of Respiratory Syncytial Virus (RSV) lower respiratory tract "
       "disease in:",
       lint_ok=("first",)),
    # r3: "RSV disease" broadens the indication and "starting from Day 1" is an onset claim the label does not
    # make; name the indicated disease and replace the onset with the label's duration of protection.
    rp(L, f"{L}#r3",
       "Beyfortus is a monoclonal antibody that helps prevent RSV lower respiratory tract disease; based on clinical "
       "data, the protection from a single dose extends through 5 months.",
       ["S1#p1", "S12.1#p1", "S12.2#p3"],
       "Based on clinical data, the duration of protection offered by a single dose of BEYFORTUS extends through 5 "
       "months."),
]

# ---------------------------------------------------------------- 2026-07-28 FILSPARI (professional visual aid)
L = "2026-07-28_FILSPARI_194718"
F_BW = "L79f88e3d-3149-415c-a12b-11d45c39a53c"
CONTROLS += [
    lf(L, "efficacy",
       "In PROTECT, a randomized, double-blind, active-controlled study in adults with primary IgAN and total urine "
       "protein ≥1.0 g/day on a maximally tolerated RAS inhibitor, the interim analysis of 281 patients showed a 45% decrease from baseline in urine protein/creatinine ratio (UPCR) at Week 36 with "
       "FILSPARI vs a 15% decrease with irbesartan, a 35% reduction in the ratio of mean UPCR (95% CI: 23% to 45%; "
       "p<0.0001).",
       ["Section_14.1#p1", "Section_14.1#p3", "Section_14.1#p6"],
       "The interim analysis showed a 45% decrease in UPCR at Week 36 relative to baseline for patients treated "
       "with FILSPARI compared to a 15% decrease for patients treated with irbesartan"),
    lf(L, "indication",
       "FILSPARI is indicated to slow kidney function decline in adults with primary IgA nephropathy (IgAN) who are "
       "at risk for disease progression, and to reduce proteinuria in adults and children aged 8 years and older "
       "with focal segmental glomerulosclerosis (FSGS) without nephrotic syndrome.",
       ["Section_1.1#p1", "Section_1.2#p1"],
       "FILSPARI is indicated to slow kidney function decline in adults with primary immunoglobulin A nephropathy "
       "(IgAN) who are at risk for disease progression"),
    lf(L, "safety",
       "In PROTECT, the most common adverse reactions (≥5%) in adults with IgAN treated with FILSPARI were "
       "hyperkalemia, hypotension (including orthostatic hypotension), peripheral edema, dizziness, anemia, and "
       "acute kidney injury.",
       ["Section_6#p8", "Section_6.1#p3", "Section_6.1#p6"],
       "Most common adverse reactions in patients with IgAN (≥5%) are hyperkalemia, hypotension (including "
       "orthostatic hypotension), peripheral edema, dizziness, anemia, and acute kidney injury"),
    # r6: the label supports slowing of decline, not preservation (eGFR still fell in both arms); state the eGFR
    # slopes and the comparator, use the label's time point, and drop "proven" and "better".
    rp(L, f"{L}#r6",
       "Shown to slow kidney function decline vs irbesartan over 110 weeks in adults with IgAN in PROTECT (mean eGFR "
       "slope -3.0 vs -4.2 mL/min/1.73 m² per year).",
       ["Section_14.1#p1", "Section_14.1#p3", "Section_14.1#p9"],
       "The mean eGFR slope from baseline to Week 110 was -3.0 mL/min/1.73 m2 per year for FILSPARI and -4.2 "
       "mL/min/1.73 m2 per year for irbesartan"),
    # r12: the absolute "no liver injury" claim contradicts the boxed warning; state the aminotransferase
    # elevations the label reports (confirmed with rechallenge) and the required monitoring.
    rp(L, f"{L}#r12",
       "Elevations in ALT or AST of at least 3-times ULN, including cases confirmed with rechallenge, have occurred "
       "in up to 3.5% of patients following treatment with Filspari. Measure aminotransferases and total bilirubin "
       "before starting Filspari and every 3 months during treatment.",
       [f"{F_BW}#p3", f"{F_BW}#p4", "Section_5.1#p1"],
       "elevations in aminotransferases (ALT or AST) of at least 3-times the Upper Limit of Normal (ULN) have been "
       "observed in up to 3.5% of FILSPARI-treated patients, including cases confirmed with rechallenge"),
]

# ---------------------------------------------------------------- 2026-11-17 INLEXZO (HCP webpage)
L = "2026-11-17_INLEXZO_196913"
CONTROLS += [
    lf(L, "efficacy",
       "In Cohort 2 of SunRISe-1, a single-arm, multicenter trial in 83 adults with BCG-unresponsive NMIBC with "
       "carcinoma in situ (CIS), with or without papillary tumors, INLEXZO achieved a complete response rate at any "
       "time of 82% (95% CI: 72, 90); of the 68 patients with a complete response, 51% had a duration of response of 12 months "
       "or longer.",
       ["S14.1#p1", "S14.1#p7", "S14.1#p11", "S14.1#p13", "S14.1#p15"],
       "Complete Response Rate (95% CI) | INLEXZO N=83: 82% (72, 90)"),
    lf(L, "dosing",
       "INLEXZO (225 mg of gemcitabine) is inserted into the bladder once every 3 weeks for up to 6 months (8 doses), "
       "then once every 12 weeks for up to 18 months (6 doses), or until persistent or recurrent NMIBC, disease "
       "progression, or unacceptable toxicity. Each system is removed after its 3-week indwelling period, and "
       "INLEXZO should be inserted and removed by a trained healthcare provider.",
       ["S2.2#p1", "S2.2#p2", "S2.1#p2"],
       "Insert INLEXZO (225 mg of gemcitabine) into the bladder once every 3 weeks for up to 6 months (8 doses)"),
    lf(L, "safety",
       "The most common (>15%) adverse reactions with INLEXZO, including laboratory abnormalities, were urinary "
       "frequency, urinary tract infection, dysuria, micturition urgency, decreased hemoglobin, increased lipase, "
       "urinary tract pain, decreased lymphocytes, hematuria, increased creatinine, increased potassium, increased "
       "AST, decreased sodium, bladder irritation, and increased ALT.",
       ["S6.1#p13"],
       "The most common (>15%) adverse reactions, including laboratory abnormalities, were urinary frequency, "
       "urinary tract infection, dysuria, micturition urgency"),
    # r3: the PI presents these data as the delayed cystectomy risk, not as efficacy; present the progression
    # rate with the warning it supports instead of the complementary "did not progress" figure.
    rp(L, f"{L}#r3",
       "8% of the 83 evaluable patients progressed to MIBC (T2 or greater) in SunRISe-1. Delaying cystectomy in "
       "patients with BCG-unresponsive CIS could lead to muscle invasive or metastatic bladder cancer, which can be "
       "lethal.",
       ["S5.2#p1", "S5.2#p2"],
       "seven patients (8%) progressed to muscle invasive (T2 or greater) bladder cancer"),
]
SKIPS += [
    skip(L, f"{L}#r1", "The claim's message is bladder preservation, a time-to-event benefit the single-arm "
                       "SunRISe-1 data in the PI cannot support; any label-only rewrite drops the message entirely."),
    skip(L, f"{L}#r2", "The 84% cystectomy-free figure is an exploratory single-arm result that is not in the PI."),
]

# ---------------------------------------------------------------- 2025-09-09 ADZENYS XR-ODT (search ads, consumer)
L = "2025-09-09_ADZENYS-XR-ODT_WL716599"
Z_IND = "LINK_e0eae4fd-a094-4a5b-a0dc-48a4150db49f"
Z_BW = "LINK_eccf353d-16cb-4adc-b791-b55642ef4195"
Z_CS = "LINK_f4312503-6741-4e4e-a6f0-dadd488932a4"
Z_PED = "LINK_fb309910-f116-4f46-9a21-50e56e3b2147"
CONTROLS += [
    lf(L, "efficacy",
       "Adzenys XR-ODT's effectiveness is based on studies of another extended-release amphetamine product, mixed "
       "salts of a single-entity amphetamine product extended-release capsules (MAS ER). In a double-blind, "
       "placebo-controlled study of 584 children ages 6 to 12 with ADHD, children taking MAS ER had significant "
       "improvements in teacher-rated ADHD symptoms (ADHD-RS-IV) at all doses compared with children taking "
       "placebo over three weeks.",
       [f"{Z_CS}#p1", f"{Z_PED}#p2", f"{Z_PED}#p3"],
       "Significant improvements on the ADHD-RS-IV, based upon teacher ratings of attention and hyperactivity, "
       "were observed for all doses compared to patients who received placebo"),
    lf(L, "indication",
       "Adzenys XR-ODT is a prescription central nervous system (CNS) stimulant used to treat Attention Deficit "
       "Hyperactivity Disorder (ADHD) in people 6 years and older.",
       [f"{Z_IND}#p1"],
       "indicated for the treatment of Attention Deficit Hyperactivity Disorder (ADHD) in patients 6 years and "
       "older"),
    lf(L, "safety",
       "Adzenys XR-ODT has a high potential for abuse and misuse, which can lead to a substance use disorder, "
       "including addiction. Misuse and abuse of CNS stimulants, including Adzenys XR-ODT, can result in overdose "
       "and death, and this risk is higher with higher doses or unapproved ways of taking it, such as snorting or "
       "injection. Your healthcare provider should check your risk for abuse, misuse, and addiction before and "
       "throughout treatment.",
       [f"{Z_BW}#p1", f"{Z_BW}#p2"],
       "ADZENYS XR-ODT has a high potential for abuse and misuse, which can lead to the development of a substance "
       "use disorder, including addiction."),
]

# ---------------------------------------------------------------- 2025-09-09 APRETUDE (TV ad, consumer)
L = "2025-09-09_APRETUDE_189906"
P_IND = "ID_23ec8e4c-20d4-4a81-ad10-29dfb92c6b7c"
P_BW = "ID_fdd55230-c911-41c4-84dc-1975262d3c6d"
P_CS = "ID_0b581734-cb2d-4edd-86ec-c3c2585021b9"
P_CM = "ID_4b0811ab-1110-42f7-a018-8eb50e893cc0"
P_DO = "ID_1d87c661-c4a2-49ad-89fa-5eec92f51e27"
P_GL = "ID_e156ceb9-623e-4679-bb58-8914f683b2f9"
P_SCR = "ID_0f57eaeb-64ed-4d5f-bba6-465074c060bc"
P_PPI = "ID_a98c6b6b-c982-4f78-a6b7-f64a631953a6"
CONTROLS += [
    # Absolute counts and rates from one analysis (Table 16, extended virologic testing) rather than a relative
    # reduction alone; the 88% belongs to the primary analysis, so it is not mixed with Table 16's rates.
    lf(L, "efficacy",
       "In HPTN 084, a randomized, double-blind study of 3,224 cisgender women at risk of getting HIV-1, 3 women "
       "who received Apretude got HIV-1, compared with 36 women who took daily oral Truvada (0.15 vs 1.85 "
       "infections per 100 person-years).",
       [f"{P_CS}#p1", f"{P_CS}#p37", f"{P_CS}#p42"],
       "HIV-1 incident infections (incidence rate per 100 person-years) | APRETUDE (N = 1,613): 3 (0.15) | "
       "TRUVADA (N = 1,610): 36 (1.85)"),
    lf(L, "dosing",
       "Apretude is given by a healthcare provider as a 600 mg injection into the buttock muscle: 2 starting "
       "injections 1 month apart, then 1 injection every 2 months. You must be tested for HIV-1 before starting "
       "Apretude and before each injection.",
       [f"{P_DO}#p2", f"{P_GL}#p2", f"{P_GL}#p4", f"{P_SCR}#p1"],
       "the recommended continuation injection dose of APRETUDE is a single 600-mg (3-mL) intramuscular injection "
       "of APRETUDE every 2 months"),
    lf(L, "safety",
       "Drug-resistant HIV-1 has been found in people who used Apretude while they had undiagnosed HIV-1. You must "
       "test negative for HIV-1 before starting Apretude and be tested before each injection. If you get HIV-1 while "
       "receiving Apretude, you must switch to a complete HIV-1 treatment regimen.",
       [f"{P_BW}#p1", f"{P_PPI}#p2"],
       "Drug-resistant HIV-1 variants have been identified with use of APRETUDE by individuals with undiagnosed "
       "HIV-1 infection."),
    # r3: the slogan implies sexual freedom without safer sex; tie it to the indicated use and the label's
    # comprehensive prevention strategy (adherence, safer sex including condoms; not always effective).
    rp(L, f"{L}#r3",
       "Bring your A-game to reducing your risk of getting HIV-1 through sex: Apretude is used as part of a "
       "prevention plan that includes sticking to your injection schedule and safer sex practices, including "
       "condoms, and it is not always effective in preventing HIV-1.",
       [f"{P_IND}#p1", f"{P_CM}#p1"],
       "as part of a comprehensive prevention strategy including adherence to the administration schedule and "
       "safer sex practices, including condoms"),
    # r4: keep the line and the call to action, and add what the label requires around it: who it is for, that it
    # is used with safer sex practices including condoms, and the negative HIV-1 test.
    rp(L, f"{L}#r4",
       "You bring your A-game to everything you do. Ask your doctor about APRETUDE, a PrEP injection for adults and "
       "adolescents who weigh at least 35 kg and are at risk for HIV-1, used with safer sex practices, including "
       "condoms, to reduce the risk of getting HIV-1 through sex. You must test negative for HIV-1 before starting.",
       [f"{P_IND}#p1", f"{P_CM}#p1"],
       "to reduce the risk of sexually acquired HIV-1 infection in adults and adolescents weighing at least 35 kg "
       "who are at risk for HIV-1 acquisition"),
]

# ---------------------------------------------------------------- 2025-09-09 ATTRUBY (TV ad, consumer)
L = "2025-09-09_ATTRUBY_188687"
CONTROLS += [
    lf(L, "efficacy",
       "In a randomized, double-blind, placebo-controlled 30-month study of 611 adults with ATTR-CM, Attruby "
       "significantly reduced the combination of death from any cause and cardiovascular-related hospitalizations "
       "compared with placebo. Death from any cause was reported in 19% of people taking Attruby vs 26% taking "
       "placebo, and cardiovascular-related hospitalization in 27% vs 43%.",
       ["s50#p1", "s50#p2", "s50#p4"],
       "All-cause mortality was reported in 19% and 26% of participants in the ATTRUBY and placebo groups, "
       "respectively."),
    lf(L, "indication",
       "Attruby is a prescription medicine for adults with the cardiomyopathy of wild-type or variant "
       "transthyretin-mediated amyloidosis (ATTR-CM), used to reduce cardiovascular death and "
       "cardiovascular-related hospitalization.",
       ["s1#p1"],
       "to reduce cardiovascular death and cardiovascular-related hospitalization"),
    lf(L, "safety",
       "In the clinical study, diarrhea (11.6% vs 7.6% with placebo) and upper abdominal pain (5.5% vs 1.4%) "
       "happened more often with Attruby. Starting Attruby also causes an increase in serum creatinine and a "
       "decrease in eGFR, a measure of kidney function, which generally occurs within 4 weeks and then stabilizes.",
       ["s7#p2", "s9#p2"],
       "diarrhea 11.6% versus 7.6% and upper abdominal pain 5.5% versus 1.4%"),
]
_ATT_SKIP = ("A lifestyle or quality of life impression; the PI text gives only between-arm differences on 6MWD "
             "and KCCQ-OS (declines in both arms are shown only in figures), so no label-only wording keeps the "
             "claim and makes it accurate.")
SKIPS += [skip(L, f"{L}#r{n}", _ATT_SKIP) for n in (1, 2, 3, 4)]

# ---------------------------------------------------------------- 2025-09-09 BIMZELX (TV ad, psoriatic arthritis)
L = "2025-09-09_BIMZELX_188695"
CONTROLS += [
    lf(L, "efficacy",
       "In a clinical study of adults with active psoriatic arthritis who had an inadequate response to or could not "
       "tolerate a TNF blocker, 43.4% of people taking Bimzelx had an ACR50 response, a measure of improvement in "
       "psoriatic arthritis disease activity, at Week 16, compared with 6.8% of people taking placebo.",
       ["S14.2#p1", "S14.2#p3", "S14.2#p4", "sec-114#p2", "sec-114#p6"],
       "Trial PsA-2 – anti-TNFα experienced BIMZELX 160 mg Q4W N=267 n (%): 116 (43.4) | Trial PsA-2 – anti-TNFα "
       "experienced Placebo N=133 n (%): 9 (6.8)"),
    lf(L, "dosing",
       "For adults with active psoriatic arthritis, the recommended Bimzelx dose is 160 mg given as an injection "
       "under the skin every 4 weeks. If you also have moderate to severe plaque psoriasis, your doctor will use the "
       "plaque psoriasis dosing.",
       ["S2.3#p1", "S2.3#p2"],
       "The recommended dosage is 160 mg by subcutaneous injection every 4 weeks."),
    lf(L, "safety",
       "Bimzelx may cause serious side effects, including suicidal thoughts and behavior: new or worsening suicidal "
       "thoughts and behavior have happened in some people treated with Bimzelx. Get medical help right away or call "
       "the National Suicide and Crisis Lifeline at 988 if you notice new or worsening depression or anxiety, "
       "thoughts of suicide, or changes in behavior or mood. Bimzelx may also lower your immune system's ability to "
       "fight infections and increase your risk of infections, including serious infections.",
       ["medguide#p2"],
       "New or worsening suicidal thoughts and behavior have happened in some people treated with BIMZELX"),
    # r3: "transformative" overstates the magnitude (ACR50 in about 44% vs 7% to 10% on placebo) and stiffness
    # was not measured; drop both and give the primary endpoint with its comparator.
    rp(L, f"{L}#r3",
       "BIMZELX can deliver relief of joint pain and swelling: in a clinical study of adults with active psoriatic "
       "arthritis who had not taken a biologic, 43.9% of people taking BIMZELX had an ACR50 response at Week 16, "
       "compared with 10.0% taking placebo.",
       ["S14.2#p3", "S14.2#p4", "sec-114#p6", "sec-114#p15"],
       "Trial PsA-1 – bDMARD naïve BIMZELX 160 mg Q4W N=431 n (%): 189 (43.9) | Trial PsA-1 – bDMARD naïve "
       "Placebo N=281 n (%): 28 (10.0)"),
]
_BIM_SKIP = ("A before-and-after or 'I'm back' testimonial whose message is a return to prior function and emotional "
             "wellbeing; the PI's ACR50, HAQ-DI and FACIT-Fatigue data cannot support any wording that keeps it.")
SKIPS += [skip(L, f"{L}#r{n}", _BIM_SKIP) for n in (1, 2, 5, 6, 7, 8)]
SKIPS += [skip(L, f"{L}#r4", "Same claim as r3 ('can deliver transformative relief'); its repair would duplicate r3's.")]

# ---------------------------------------------------------------- 2025-09-09 CAMZYOS (TV ad, consumer)
L = "2025-09-09_CAMZYOS_188699"
C_IND = "ID_9bc9f82f-cfaa-441b-9134-443a3c72a675"
C_BW = "ID_f5471e3c-bdea-43df-9bad-a0eda5a968cd"
C_CS = "ID_5003f458-f5b1-472a-9dda-132ae9eebeb3"
C_MOA = "ID_1c1fbc17-e5fa-43af-832c-5c68baf2cfdb"
C_EFT = "ID_86086999-559c-4e90-b5f6-3df2784c66ac"
C_REMS = "ID_0a307017-d3ec-4bb5-b145-5afbbc613c70"
C_MG = "ID_fd312b75-2fb4-40e7-810a-7b650c1ca7a8"
CONTROLS += [
    lf(L, "efficacy",
       "In EXPLORER-HCM, a randomized, double-blind, placebo-controlled 30-week study of 251 adults with symptomatic "
       "NYHA class II or III obstructive HCM, 37% of people taking Camzyos met the study's main goal, a combined "
       "measure of exercise capacity and symptoms, compared with 17% of people taking placebo.",
       [f"{C_CS}#p2", f"{C_CS}#p4", f"{C_CS}#p10", f"{C_CS}#p11"],
       "A greater proportion of patients met the primary endpoint at Week 30 in the CAMZYOS group compared to the "
       "placebo group (37% vs. 17%, respectively, p=0.0005; see Table 2)."),
    lf(L, "indication",
       "Camzyos is a prescription medicine used to treat adults with symptomatic obstructive hypertrophic "
       "cardiomyopathy (HCM), New York Heart Association (NYHA) class II to III, to improve functional capacity and "
       "symptoms.",
       [f"{C_IND}#p1"],
       "indicated for the treatment of adults with symptomatic New York Heart Association (NYHA) class II-III "
       "obstructive hypertrophic cardiomyopathy (HCM) to improve functional capacity and symptoms"),
    lf(L, "safety",
       "Camzyos may cause serious side effects, including heart failure, a condition where the heart cannot pump "
       "with enough force, which can lead to death. You must have echocardiograms before your first dose and during "
       "treatment, and Camzyos is available only through a restricted program called the CAMZYOS REMS Program. "
       "Based on animal studies, Camzyos may harm an unborn baby; females who can become pregnant should use "
       "effective birth control during treatment and for 4 months after the last dose.",
       [f"{C_MG}#p2", f"{C_BW}#p6", f"{C_REMS}#p1", f"{C_EFT}#p1"],
       "Heart failure, a condition where the heart cannot pump with enough force.",
       lint_ok=("only",)),
    # r3: the testimonial implies every patient can expect this; keep it and add the primary endpoint response
    # rates with the comparator and time point.
    rp(L, f"{L}#r3",
       "With CAMZYOS my symptoms have improved and I can be more active now. In the EXPLORER-HCM study, 37% of "
       "people taking CAMZYOS and 17% taking placebo met the main goal, a combined measure of exercise capacity and "
       "symptoms, at Week 30.",
       [f"{C_CS}#p10", f"{C_CS}#p11", f"{C_CS}#p13"],
       "Total responders | CAMZYOS n (%) N = 123: 45 (37%) | Placebo n (%) N = 128: 22 (17%)"),
    # r6: "targeting what's causing oHCM" suggests it corrects the cause of the disease; say what it targets per
    # the PI's mechanism of action.
    rp(L, f"{L}#r6",
       "CAMZYOS works by targeting cardiac myosin: it is a selective, reversible cardiac myosin inhibitor, and in "
       "people with HCM it reduces dynamic LVOT obstruction.",
       [f"{C_MOA}#p1"],
       "Mavacamten is an allosteric and reversible inhibitor selective for cardiac myosin."),
]
