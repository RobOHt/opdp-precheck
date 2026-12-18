"""Controls, group 0 (exemplar): RECORLEV.

Voice follows the letter's material: consumer copy for DTC pieces, HCP copy for HCP pieces.
"""
from controls_common import lf, rp

CONTROLS = []
SKIPS = []

# ---------------------------------------------------------------- 2023-06-07 RECORLEV (consumer webpages)
L = "2023-06-07_RECORLEV_169419"
IND = "id_link_d4c62fc4-726f-cdfe-e053-2995a90a9840"
CS = "id_link_d4c6d727-e5f4-2f48-e053-2a95a90aa668"
MG = "id_link_d4c766d9-dc49-f165-e053-2995a90a74b2"
CONTROLS += [
    lf(L, "efficacy",
       "In an open-label study with no placebo group, 30.9% of the 94 adults with Cushing's syndrome who took "
       "Recorlev had normal cortisol levels at the end of the 6-month maintenance phase without a dose increase, "
       "the study's main measure. Because 51% of patients stopped treatment early, these results should be "
       "interpreted with caution.",
       [f"{CS}#p17", f"{CS}#p26", f"{CS}#p27"],
       "At the end of the maintenance phase, 29 of 94 patients (30.9%, 95% exact confidence interval 21.7%, "
       "41.2%) met the primary endpoint."),
    lf(L, "indication",
       "Recorlev is a prescription medicine used to treat high cortisol levels in adults with Cushing's syndrome "
       "who cannot have surgery or whose surgery did not cure their Cushing's syndrome. Recorlev is not approved "
       "to treat fungal infections.",
       [f"{IND}#p1", f"{IND}#p3", f"{MG}#p34"],
       "for whom surgery is not an option or has not been curative"),
    lf(L, "safety",
       "Recorlev can cause serious side effects, including liver damage (hepatotoxicity) and a heart rhythm "
       "problem called QT prolongation that can cause irregular heartbeats that can be life threatening. Some "
       "people treated with ketoconazole, a medicine like the active ingredient in Recorlev, had serious liver "
       "problems that required a liver transplant or led to death. Your healthcare provider will do liver tests "
       "and check your heart with an ECG before and during treatment with Recorlev.",
       [f"{MG}#p3", f"{MG}#p4", f"{MG}#p15", f"{MG}#p16", f"{MG}#p19"],
       "had serious liver problems that required a liver transplant or led to death"),
    # r1: the 67% is the end of the titration phase, not the end of the study; give the end of study rate
    # from the same denominator and the label's discontinuation caution.
    rp(L, f"{L}#r1",
       "67% of patients who started the study had normal cortisol levels by the end of the dose titration phase "
       "(the first part of the study), and 17% had normal cortisol levels by the end of the study. Because 51% "
       "of patients stopped treatment early, these results should be interpreted with caution.",
       [f"{CS}#p17", f"{CS}#p27"],
       "63 (67%) patients had normal mUFC at the end of the titration phase"),
    # r3: the 52% is an enriched randomized withdrawal subset; state that population and the placebo rate.
    rp(L, f"{L}#r3",
       "Among patients whose cortisol levels were already normal on a stable and steady dose of Recorlev, more "
       "patients who were randomly assigned to keep taking Recorlev (52.4%) than patients switched to placebo "
       "(5.6%) still had normal cortisol levels after about 8 weeks.",
       [f"{CS}#p3", f"{CS}#p8", f"{CS}#p12"],
       "11/21 (52.4%) in RECORLEV group and 1/18 (5.6%) in placebo group"),
]
