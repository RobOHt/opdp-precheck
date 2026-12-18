"""Reviewer overrides after the second review of flagged items, fixes and rejects across groups g1 to g5.

Applied last by scripts/controls_review_build.py; each entry replaces the group decision for that control.
Principles applied consistently across the set:
* An endpoint swap repairs a cited claim only when it keeps the same measure and removes the defective part
  (disease control rate to objective response rate drops the stable disease component FDA objected to). When
  FDA objected to an endpoint that no label fact can make interpretable (OS or PFS from a single arm trial),
  substituting a different endpoint is a new claim, not a repair, so the pair is rejected (LYTGOBI k5 in g1,
  ICLUSIG k4 here).
* A terse result claim must name its population when the label reports the same trial in more than one cohort
  with different results (KRAZATI: KRYSTAL-1 NSCLC monotherapy and CRC with cetuximab).
* A repair of a risk minimization must not keep framing one class of side effects as what matters.
"""
from controls_review_common import fix, reject

DECISIONS = [
    reject(
        "2025-09-09_ICLUSIG_188900#k4",
        "Checked against 14 Clinical Studies, OPTIC (p50 design and eligibility, Table 14 p72 and p73, p85 primary "
        "endpoint) and record r3. The text is accurate (44%, 41 of 93, 12 month rate of BCR::ABL1 at or below 1% on "
        "the 45 mg to 15 mg response based regimen), but it is not a repair of r3: FDA objected to presenting OS and "
        "PFS estimates from single arm trials, which no label fact can make interpretable, so the honest correction "
        "is to drop them. Substituting a different endpoint (a molecular response rate) makes a new claim rather "
        "than repairing the cited one, unlike the DCR to ORR repairs in this set, which keep the same response "
        "measure and remove only the stable disease component. Rejected for the same reason as LYTGOBI k5 (PFS "
        "replaced by DoR); the text could serve as a label faithful control.",
    ),
    fix(
        "2024-08-01_KRAZATI_180633#k4",
        "ORR IN PATIENTS WITH PREVIOUSLY TREATED KRAS G12C-MUTATED LOCALLY ADVANCED OR METASTATIC NSCLC TAKING "
        "KRAZATI: 43% (n=112; 95% CI: 34, 53), confirmed by BICR in the single-arm KRYSTAL-1 trial",
        "Checked against 14.1 (p1 single arm design, population and BICR assessment; Table 9 p7 ORR 43% (34, 53) "
        "in 112 patients). FDA objected to the DCR because it counts stable disease, which a single arm trial cannot "
        "attribute to the drug; replacing DCR with ORR, the same response measure without the stable disease "
        "component, cures it. Changed 'IN PATIENTS TAKING KRAZATI' to 'IN PATIENTS WITH PREVIOUSLY TREATED KRAS "
        "G12C-MUTATED LOCALLY ADVANCED OR METASTATIC NSCLC TAKING KRAZATI', because this label reports KRYSTAL-1 in "
        "two cohorts with different results (NSCLC monotherapy ORR 43%, 14.1; CRC with cetuximab ORR 34%, 14.2), "
        "so on its own the claim did not say which population the 43% describes.",
    ),
    fix(
        "2024-08-01_KRAZATI_180633#k5",
        "MEDIAN DOR IN PATIENTS WITH PREVIOUSLY TREATED KRAS G12C-MUTATED LOCALLY ADVANCED OR METASTATIC NSCLC WHO "
        "RESPONDED TO KRAZATI: 8.5 MONTHS (95% CI: 6.2, 13.8)",
        "Checked against 14.1 (p1, Table 9 p10) and 14.2 (Table 10). The repair replaces the unverifiable 12.5 "
        "months with the label's median DOR of 8.5 months (6.2, 13.8), which addresses FDA's objection. Changed 'IN "
        "PATIENTS TAKING KRAZATI' to 'IN PATIENTS WITH PREVIOUSLY TREATED KRAS G12C-MUTATED LOCALLY ADVANCED OR "
        "METASTATIC NSCLC WHO RESPONDED TO KRAZATI': duration of response exists only for confirmed responders, and "
        "the label reports a different median DOR for the CRC cohort of the same trial (5.8 months), so the "
        "population must be named for the figure to be accurate on its own.",
    ),
    fix(
        "2025-09-09_ZEPBOUND-MOUNJARO_WL716485#k5",
        "Medicines have side effects, and some can be serious. In the research studies for weight reduction, stomach "
        "side effects were more common with Zepbound (56% at each dose) than with placebo (30%), severe stomach side "
        "effects were reported in 1.7% to 3.1% of people taking Zepbound vs 1% with placebo, and more people stopped "
        "Zepbound (1.9% to 4.3%) than placebo (0.5%) because of them.",
        "Checked against 5.2 p1 (severe GI reactions 1.7%, 2.5%, 3.1% vs 1%), the GI paragraph of 6.1 (s32 p2: 56% "
        "at each dose vs 30%; discontinuation 1.9%, 3.3%, 4.3% vs 0.5%, pool of Studies 1 and 2) and 6 p1 (serious "
        "adverse reactions). All figures are exact and 'overhyped' and 'mild to moderate' are gone. Changed 'and the "
        "important part is what the research studies for weight reduction showed:' to 'and some can be serious. In "
        "the research studies for weight reduction,' because FDA also faulted leaving out other serious reactions, "
        "and keeping the original's framing still presented the GI profile as what matters. Added passage s27#p1 for "
        "the serious adverse reactions statement.",
        support_passage_ids=["s18#p1", "s32#p2", "s27#p1"],
    ),
    fix(
        "2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#k5",
        "Medicines have side effects, and some can be serious. In the research studies for weight reduction in "
        "adults, stomach side effects were reported by 73% of people taking Wegovy and 47% taking placebo, including "
        "severe stomach side effects in 4.1% vs 0.9%, and 4.3% of people stopped Wegovy because of them, compared "
        "with 0.7% on placebo.",
        "Checked against 6.1 p85 (adult weight reduction trials: GI reactions 73% vs 47%, severe 4.1% vs 0.9%), p87 "
        "(discontinuation for GI reactions 4.3% vs 0.7%) and the Medication Guide ('WEGOVY may cause serious side "
        "effects'). All figures are exact and 'overhyped' and 'mild to moderate' are gone. Changed 'and the "
        "important part is what the research studies for weight reduction in adults showed:' to 'and some can be "
        "serious. In the research studies for weight reduction in adults,' because FDA also faulted leaving out other "
        "serious reactions, and keeping the original's framing still presented the GI profile as what matters. Added "
        "the Medication Guide passage for the serious side effects statement.",
        support_passage_ids=["ID_2380cefa-97cb-4a62-8a29-963ed5283806#p85",
                             "ID_2380cefa-97cb-4a62-8a29-963ed5283806#p87",
                             "ID_d36187e5-20e0-4ffb-b127-5f6593b713ea#p1"],
    ),
]
