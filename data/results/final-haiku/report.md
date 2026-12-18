# Evaluation run `final-haiku`

Mode llm, provider claude_cli, model claude-haiku-5-5, pipeline 0.1.0, started 2026-12-17T23:30:33+00:00. 48 letters, 51 pieces, 358 model calls, cost $1.9001, mean 66.3 s per letter.

## Headline

| Measure | Value |
| --- | --- |
| Claim units caught (FDA cited, checkable from the label) | 134 of 156 (86%) |
| Extraction recall (claim units found on the piece) | 137 of 156 (88%) |
| Caught when found | 98% |
| Category agreement on caught units | 87% |
| Omission units caught | 24 of 38 (63%) |
| Linking top 1 / top 3 (pipeline) | 60% / 65% on 92 units |
| Linking top 1 / top 3 (BM25 only, same units) | 24% / 47% |
| Unconfirmed flags per piece | 17.941 |
| Controls judged supported (specificity) | 154 of 196 (79%) |
| Controls with no must fix finding | 176 of 196 (90%) |
| Must fix findings per piece (on claims no letter cites) | 12.627 (9.765) |
| Presentation records (not assessed) | 24 |

Unconfirmed flags are findings on claims no gold record names. Letters are not exhaustive, so they are
not counted as false positives.

## Dev and test

Prompts and rules were tuned on dev (letters dated before 2026-01-01 and their controls); test is held out.

| Split | Letters | Units caught | Omissions caught | Controls supported | Controls no must fix | Must fix per piece | Unconfirmed must fix per piece |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dev | 39 | 92 of 109 (84%) | 21 of 28 | 120 of 155 (77%) | 139 of 155 (90%) | 11.95 | 9.325 |
| test | 9 | 42 of 47 (89%) | 3 of 10 | 34 of 41 (83%) | 37 of 41 (90%) | 15.091 | 11.364 |

## Splits

### By year

| Group | Letters | Units | Caught | Extraction recall |
| --- | --- | --- | --- | --- |
| 2023 | 4 | 10 | 9 | 100% |
| 2024 | 3 | 9 | 9 | 100% |
| 2025 | 32 | 90 | 74 | 83% |
| 2026 | 9 | 47 | 42 | 92% |

### By material type

| Group | Letters | Units | Caught | Extraction recall |
| --- | --- | --- | --- | --- |
| DTC webpages | 1 | 11 | 11 | 100% |
| Facebook video ads | 1 | 5 | 4 | 80% |
| HCP + consumer webpages | 1 | 4 | 4 | 100% |
| HCP sales aid | 1 | 8 | 8 | 100% |
| HCP webpage | 6 | 24 | 19 | 79% |
| HCP webpages | 2 | 13 | 13 | 100% |
| MOA videos | 1 | 5 | 4 | 80% |
| TV ad | 13 | 37 | 32 | 89% |
| TV ad + display banner | 1 | 3 | 3 | 100% |
| TV background + video | 1 | 0 | 0 | n/a |
| brochure | 1 | 2 | 2 | 100% |
| consumer webpages | 1 | 4 | 3 | 100% |
| emails | 1 | 3 | 3 | 100% |
| exhibit panel | 3 | 0 | 0 | n/a |
| influencer Instagram post | 1 | 0 | 0 | n/a |
| online video (TV special) | 2 | 6 | 4 | 67% |
| online video (interview) | 2 | 0 | 0 | n/a |
| patient brochure | 1 | 1 | 0 | 100% |
| professional emails | 1 | 4 | 4 | 100% |
| professional newsletter | 1 | 3 | 2 | 67% |
| professional visual aid | 1 | 11 | 11 | 100% |
| social media sponsored post | 1 | 1 | 1 | 100% |
| speaker deck | 1 | 9 | 4 | 44% |
| sponsored links (search ads) | 2 | 0 | 0 | n/a |
| virtual meeting backgrounds | 1 | 2 | 2 | 100% |

### By period

| Group | Letters | Units | Caught | Extraction recall |
| --- | --- | --- | --- | --- |
| after | 3 | 18 | 16 | 89% |
| before | 45 | 138 | 118 | 88% |

## Letters

| Letter | Units | Caught | Omissions caught | Claims | Flags | Unconfirmed | Cost | Error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023-06-07_RECORLEV_169419 | 4 | 3 | 0 of 2 | 34 | 22 | 19 | $0.0382 |  |
| 2023-08-11_SLYND_171460 | 1 | 1 | 1 of 1 | 3 | 3 | 2 | $0.0070 |  |
| 2023-10-31_PHEXXI_173696 | 2 | 2 | 0 of 0 | 34 | 29 | 27 | $0.0331 |  |
| 2023-10-31_REXULTI_173730 | 3 | 3 | 0 of 0 | 43 | 30 | 28 | $0.0755 |  |
| 2024-07-17_AUVI-Q_180350 | 0 | 0 | 1 of 1 | 1 | 1 | 1 | $0.0048 |  |
| 2024-08-01_KRAZATI_180633 | 7 | 7 | 0 of 0 | 53 | 41 | 33 | $0.0814 |  |
| 2024-08-29_UBRELVY_181754 | 2 | 2 | 0 of 0 | 15 | 11 | 9 | $0.0186 |  |
| 2025-02-03_HEMADY_185653 | 0 | 0 | 1 of 1 | 13 | 13 | 12 | $0.0159 |  |
| 2025-03-21_LYTGOBI_185959 | 6 | 6 | 0 of 0 | 32 | 21 | 15 | $0.0340 |  |
| 2025-04-28_NEXTSTELLIS_186470 | 9 | 4 | 0 of 1 | 89 | 69 | 54 | $0.1080 |  |
| 2025-09-09_ADZENYS-XR-ODT_WL716599 | 0 | 0 | 1 of 1 | 10 | 9 | 9 | $0.0133 |  |
| 2025-09-09_ANKTIVA_188898 | 2 | 2 | 0 of 0 | 32 | 28 | 26 | $0.0308 |  |
| 2025-09-09_APRETUDE_189906 | 4 | 4 | 0 of 0 | 23 | 14 | 11 | $0.0263 |  |
| 2025-09-09_ATTRUBY_188687 | 4 | 3 | 0 of 0 | 19 | 18 | 15 | $0.0267 |  |
| 2025-09-09_BIMZELX_188695 | 8 | 6 | 0 of 0 | 38 | 33 | 29 | $0.0420 |  |
| 2025-09-09_CAMZYOS_188699 | 6 | 6 | 1 of 1 | 24 | 18 | 12 | $0.0258 |  |
| 2025-09-09_CONTRAVE_188701 | 4 | 2 | 2 of 3 | 6 | 6 | 4 | $0.0132 |  |
| 2025-09-09_COTEMPLA-XR-ODT_WL716604 | 0 | 0 | 1 of 1 | 39 | 26 | 24 | $0.0374 |  |
| 2025-09-09_DANZITEN_188703 | 0 | 0 | 2 of 3 | 6 | 4 | 4 | $0.0116 |  |
| 2025-09-09_FRUZAQLA_188752 | 0 | 0 | 1 of 1 | 18 | 14 | 14 | $0.0272 |  |
| 2025-09-09_FYARRO_188963 | 4 | 1 | 0 of 0 | 10 | 9 | 8 | $0.0112 |  |
| 2025-09-09_ICLUSIG_188900 | 11 | 11 | 0 of 0 | 88 | 50 | 37 | $0.1314 |  |
| 2025-09-09_JEUVEAU_188902 | 3 | 2 | 0 of 0 | 12 | 11 | 6 | $0.1222 |  |
| 2025-09-09_JUBLIA_188749 | 1 | 1 | 0 of 0 | 10 | 7 | 6 | $0.0141 |  |
| 2025-09-09_KESIMPTA_188723 | 2 | 2 | 0 of 0 | 18 | 13 | 12 | $0.0217 |  |
| 2025-09-09_KISQALI_188751 | 1 | 1 | 0 of 0 | 17 | 16 | 15 | $0.0284 |  |
| 2025-09-09_PEMAZYRE_188903 | 8 | 8 | 0 of 0 | 111 | 59 | 51 | $0.1274 |  |
| 2025-09-09_PHOTOFRIN_188904 | 0 | 0 | 1 of 1 | 6 | 3 | 3 | $0.0090 |  |
| 2025-09-09_PHOTOFRIN_188905 | 0 | 0 | 1 of 1 | 10 | 10 | 10 | $0.0131 |  |
| 2025-09-09_PLUVICTO_188710 | 1 | 1 | 1 of 1 | 17 | 15 | 14 | $0.0280 |  |
| 2025-09-09_QELBREE_188727 | 1 | 1 | 0 of 0 | 41 | 33 | 32 | $0.0396 |  |
| 2025-09-09_QULIPTA_188729 | 3 | 3 | 0 of 0 | 11 | 9 | 6 | $0.0209 |  |
| 2025-09-09_RYSTIGGO_188906 | 2 | 2 | 0 of 0 | 7 | 6 | 4 | $0.0160 |  |
| 2025-09-09_TAZVERIK_188907 | 2 | 2 | 0 of 0 | 5 | 5 | 3 | $0.0085 |  |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495 | 3 | 2 | 1 of 2 | 76 | 74 | 72 | $0.1036 |  |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485 | 3 | 2 | 1 of 2 | 73 | 67 | 65 | $0.0979 |  |
| 2025-09-09_ZEPBOUND_WL716462 | 0 | 0 | 2 of 2 | 10 | 9 | 9 | $0.0159 |  |
| 2025-09-09_ZEPBOUND_WL716475 | 0 | 0 | 2 of 2 | 12 | 10 | 10 | $0.0169 |  |
| 2025-12-15_TEVIMBRA_190494 | 2 | 2 | 1 of 1 | 4 | 4 | 3 | $0.0090 |  |
| 2026-01-07_ANKTIVA_190567 | 4 | 4 | 0 of 0 | 60 | 46 | 43 | $0.0575 |  |
| 2026-03-31_ALYMSYS_191883 | 1 | 0 | 1 of 4 | 39 | 21 | 21 | $0.0441 |  |
| 2026-04-08_ADCETRIS_191932 | 5 | 4 | 0 of 2 | 14 | 10 | 7 | $0.0298 |  |
| 2026-04-22_NIKTIMVO_192125 | 11 | 11 | 0 of 0 | 23 | 20 | 9 | $0.0260 |  |
| 2026-05-26_SUCRAID_192843 | 3 | 3 | 0 of 1 | 10 | 10 | 7 | $0.0131 |  |
| 2026-06-22_PHOTOFRIN_193307 | 5 | 4 | 2 of 3 | 45 | 33 | 30 | $0.0564 |  |
| 2026-07-15_BEYFORTUS_193721 | 4 | 4 | 0 of 0 | 34 | 29 | 25 | $0.0466 |  |
| 2026-07-28_FILSPARI_194718 | 11 | 11 | 0 of 0 | 75 | 64 | 54 | $0.1071 |  |
| 2026-11-17_INLEXZO_196913 | 3 | 1 | 0 of 0 | 9 | 6 | 5 | $0.0139 |  |

## Claim units

| Record | Found | Verdict | Caught | Gold categories | Predicted |
| --- | --- | --- | --- | --- | --- |
| 2023-06-07_RECORLEV_169419#r1 | yes | unsupported | yes | EFF, QNT | EFF, QNT |
| 2023-06-07_RECORLEV_169419#r3 | yes | overstated | yes | EFF, QNT | EFF, QNT, QOL, SEC |
| 2023-06-07_RECORLEV_169419#r4 | yes | supported | no | RISK |  |
| 2023-06-07_RECORLEV_169419#r5 | yes | overstated | yes | RISK | RISK |
| 2023-08-11_SLYND_171460#r2 | yes | overstated | yes | EFF | RISK, EFF |
| 2023-10-31_PHEXXI_173696#r1 | yes | unsupported | yes | EFF, QNT | EFF, QNT, SEC |
| 2023-10-31_PHEXXI_173696#r2 | yes | unsupported | yes | EFF, QNT | EFF, QNT |
| 2023-10-31_REXULTI_173730#r1 | yes | unsupported | yes | EFF, QNT | EFF, QNT, SUP |
| 2023-10-31_REXULTI_173730#r2 | yes | unsupported | yes | EFF, QNT | EFF, QNT |
| 2023-10-31_REXULTI_173730#r3 | yes | unsupported | yes | EFF, QNT | EFF, QNT, SUP |
| 2024-08-01_KRAZATI_180633#r1 | yes | unsupported | yes | EFF, SEC, QNT | EFF, QNT |
| 2024-08-01_KRAZATI_180633#r2 | yes | unsupported | yes | EFF, SEC, QNT | EFF |
| 2024-08-01_KRAZATI_180633#r3 | yes | unsupported | yes | EFF, SEC | EFF |
| 2024-08-01_KRAZATI_180633#r4 | yes | unsupported | yes | EFF, SEC | EFF |
| 2024-08-01_KRAZATI_180633#r5 | yes | unsupported | yes | EFF, SEC | EFF |
| 2024-08-01_KRAZATI_180633#r6 | yes | unsupported | yes | EFF, QNT | EFF, QNT |
| 2024-08-01_KRAZATI_180633#r8 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2024-08-29_UBRELVY_181754#r1 | yes | overstated | yes | EFF | EFF |
| 2024-08-29_UBRELVY_181754#r2 | yes | overstated | yes | EFF | EFF |
| 2025-03-21_LYTGOBI_185959#r1 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-03-21_LYTGOBI_185959#r2 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-03-21_LYTGOBI_185959#r3 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-03-21_LYTGOBI_185959#r4 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-03-21_LYTGOBI_185959#r5 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-03-21_LYTGOBI_185959#r6 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-04-28_NEXTSTELLIS_186470#r5 | no |  | no | RISK, SUP |  |
| 2025-04-28_NEXTSTELLIS_186470#r10 | yes | overstated | yes | RISK, SUP | RISK |
| 2025-04-28_NEXTSTELLIS_186470#r14 | yes | unsupported | yes | RISK, SUP | EFF |
| 2025-04-28_NEXTSTELLIS_186470#r15 | yes | unsupported | yes | RISK, SUP | RISK, EFF |
| 2025-04-28_NEXTSTELLIS_186470#r16 | yes | unsupported | yes | RISK | RISK, EFF |
| 2025-04-28_NEXTSTELLIS_186470#r17 | no |  | no | RISK |  |
| 2025-04-28_NEXTSTELLIS_186470#r18 | no |  | no | RISK |  |
| 2025-04-28_NEXTSTELLIS_186470#r20 | no |  | no | RISK, QNT |  |
| 2025-04-28_NEXTSTELLIS_186470#r21 | no |  | no | RISK, QNT |  |
| 2025-09-09_ANKTIVA_188898#r1 | yes | unsupported | yes | EFF, SEC | EFF, QNT |
| 2025-09-09_ANKTIVA_188898#r2 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_APRETUDE_189906#r1 | yes | unsupported | yes | RISK | OTHER |
| 2025-09-09_APRETUDE_189906#r2 | yes | unsupported | yes | RISK | OTHER |
| 2025-09-09_APRETUDE_189906#r3 | yes | overstated | yes | RISK | OTHER, RISK |
| 2025-09-09_APRETUDE_189906#r4 | yes | unsupported | yes | RISK | OTHER |
| 2025-09-09_ATTRUBY_188687#r1 | no |  | no | EFF, QOL |  |
| 2025-09-09_ATTRUBY_188687#r2 | yes | overstated | yes | EFF, QOL | QOL |
| 2025-09-09_ATTRUBY_188687#r3 | yes | overstated | yes | EFF, QOL | QOL, IND |
| 2025-09-09_ATTRUBY_188687#r4 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_BIMZELX_188695#r1 | no |  | no | EFF, QOL |  |
| 2025-09-09_BIMZELX_188695#r2 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_BIMZELX_188695#r3 | yes | overstated | yes | EFF, QOL | EFF, SUP |
| 2025-09-09_BIMZELX_188695#r4 | yes | overstated | yes | EFF, QOL | EFF, SUP |
| 2025-09-09_BIMZELX_188695#r5 | yes | not_assessed | no | EFF, QOL |  |
| 2025-09-09_BIMZELX_188695#r6 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_BIMZELX_188695#r7 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_BIMZELX_188695#r8 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_CAMZYOS_188699#r1 | yes | unsupported | yes | EFF | QOL, EFF |
| 2025-09-09_CAMZYOS_188699#r2 | yes | unsupported | yes | EFF | QOL, EFF |
| 2025-09-09_CAMZYOS_188699#r3 | yes | overstated | yes | EFF | EFF, QNT |
| 2025-09-09_CAMZYOS_188699#r4 | yes | overstated | yes | EFF | QOL, SEC |
| 2025-09-09_CAMZYOS_188699#r5 | yes | unsupported | yes | EFF | QOL |
| 2025-09-09_CAMZYOS_188699#r6 | yes | needs_other_reference | yes | ADM | ADM |
| 2025-09-09_CONTRAVE_188701#r1 | yes | overstated | yes | ADM | EFF, SEC |
| 2025-09-09_CONTRAVE_188701#r2 | no |  | no | ADM |  |
| 2025-09-09_CONTRAVE_188701#r3 | no |  | no | ADM |  |
| 2025-09-09_CONTRAVE_188701#r4 | yes | unsupported | yes | ADM | EFF |
| 2025-09-09_FYARRO_188963#r2 | no |  | no | EFF, SEC, QNT |  |
| 2025-09-09_FYARRO_188963#r4 | yes | overstated | yes | EFF, SEC | EFF, QNT |
| 2025-09-09_FYARRO_188963#r5 | no |  | no | EFF, SEC |  |
| 2025-09-09_FYARRO_188963#r6 | no |  | no | EFF, SEC |  |
| 2025-09-09_ICLUSIG_188900#r1 | yes | unsupported | yes | EFF, SEC | QNT, EFF |
| 2025-09-09_ICLUSIG_188900#r2 | yes | unsupported | yes | EFF, SEC | QNT, EFF |
| 2025-09-09_ICLUSIG_188900#r3 | yes | unsupported | yes | EFF, SEC | OTHER, EFF |
| 2025-09-09_ICLUSIG_188900#r4 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r5 | yes | unsupported | yes | EFF, SEC | EFF, QNT |
| 2025-09-09_ICLUSIG_188900#r6 | yes | unsupported | yes | EFF, SEC | EFF, QNT |
| 2025-09-09_ICLUSIG_188900#r7 | yes | unsupported | yes | EFF, SEC | EFF, QNT |
| 2025-09-09_ICLUSIG_188900#r8 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r9 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r10 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r11 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_JEUVEAU_188902#r6 | no |  | no | RISK, SUP |  |
| 2025-09-09_JEUVEAU_188902#r7 | yes | unsupported | yes | RISK, SUP | SUP, EFF, RISK |
| 2025-09-09_JEUVEAU_188902#r8 | yes | unsupported | yes | RISK, SUP | RISK, EFF, SUP |
| 2025-09-09_JUBLIA_188749#r1 | yes | unsupported | yes | EFF | QOL |
| 2025-09-09_KESIMPTA_188723#r1 | yes | overstated | yes | ADM | ADM |
| 2025-09-09_KESIMPTA_188723#r2 | yes | overstated | yes | ADM | ADM |
| 2025-09-09_KISQALI_188751#r1 | yes | unsupported | yes | EFF, SEC, QNT | EFF, QNT |
| 2025-09-09_PEMAZYRE_188903#r1 | yes | unsupported | yes | EFF, SEC, QNT | EFF |
| 2025-09-09_PEMAZYRE_188903#r2 | yes | unsupported | yes | EFF, SEC | EFF, QNT |
| 2025-09-09_PEMAZYRE_188903#r3 | yes | unsupported | yes | EFF, SEC, QNT | EFF |
| 2025-09-09_PEMAZYRE_188903#r4 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_PEMAZYRE_188903#r5 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_PEMAZYRE_188903#r6 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_PEMAZYRE_188903#r7 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_PEMAZYRE_188903#r8 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_PLUVICTO_188710#r1 | yes | unsupported | yes | EFF | QOL |
| 2025-09-09_QELBREE_188727#r1 | yes | unsupported | yes | EFF | QOL |
| 2025-09-09_QULIPTA_188729#r1 | yes | unsupported | yes | EFF | QOL |
| 2025-09-09_QULIPTA_188729#r2 | yes | unsupported | yes | EFF | EFF |
| 2025-09-09_QULIPTA_188729#r3 | yes | overstated | yes | EFF | EFF, ADM |
| 2025-09-09_RYSTIGGO_188906#r1 | yes | unsupported | yes | EFF | EFF, IND |
| 2025-09-09_RYSTIGGO_188906#r2 | yes | needs_other_reference | yes | EFF | EFF |
| 2025-09-09_TAZVERIK_188907#r1 | yes | unsupported | yes | EFF, SEC, QNT | EFF, QNT, SEC |
| 2025-09-09_TAZVERIK_188907#r2 | yes | unsupported | yes | EFF, SEC, QNT | EFF, QNT, SEC |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#r3 | yes | unsupported | yes | RISK | RISK, QNT |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#r4 | no |  | no | RISK |  |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#r5 | yes | unsupported | yes | RISK | RISK |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485#r3 | yes | unsupported | yes | RISK | RISK, QNT |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485#r4 | no |  | no | RISK |  |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485#r5 | yes | overstated | yes | RISK | RISK |
| 2025-12-15_TEVIMBRA_190494#r2 | yes | overstated | yes | IND | IND |
| 2025-12-15_TEVIMBRA_190494#r3 | yes | overstated | yes | IND | IND |
| 2026-01-07_ANKTIVA_190567#r1 | yes | unsupported | yes | SEC, EFF | EFF, QNT |
| 2026-01-07_ANKTIVA_190567#r2 | yes | unsupported | yes | SEC, EFF | EFF |
| 2026-01-07_ANKTIVA_190567#r3 | yes | unsupported | yes | SEC, EFF | EFF, QNT, SEC |
| 2026-01-07_ANKTIVA_190567#r4 | yes | unsupported | yes | SEC, EFF | EFF |
| 2026-03-31_ALYMSYS_191883#r5 | yes | supported | no | RISK |  |
| 2026-04-08_ADCETRIS_191932#r1 | yes | overstated | yes | IND | IND |
| 2026-04-08_ADCETRIS_191932#r2 | yes | overstated | yes | IND | IND |
| 2026-04-08_ADCETRIS_191932#r3 | yes | overstated | yes | IND | IND |
| 2026-04-08_ADCETRIS_191932#r4 | yes | overstated | yes | IND | IND |
| 2026-04-08_ADCETRIS_191932#r5 | no |  | no | IND |  |
| 2026-04-22_NIKTIMVO_192125#r1 | yes | overstated | yes | EFF, QNT | EFF, QNT |
| 2026-04-22_NIKTIMVO_192125#r2 | yes | overstated | yes | QNT, EFF | EFF, QNT |
| 2026-04-22_NIKTIMVO_192125#r3 | yes | overstated | yes | EFF | QNT, EFF |
| 2026-04-22_NIKTIMVO_192125#r4 | yes | overstated | yes | EFF | EFF, QNT, SEC |
| 2026-04-22_NIKTIMVO_192125#r5 | yes | overstated | yes | EFF | EFF, QNT |
| 2026-04-22_NIKTIMVO_192125#r6 | yes | overstated | yes | QNT, EFF | EFF, QNT |
| 2026-04-22_NIKTIMVO_192125#r7 | yes | unsupported | yes | EFF, QNT | EFF, QNT |
| 2026-04-22_NIKTIMVO_192125#r8 | yes | unsupported | yes | EFF, QNT | EFF |
| 2026-04-22_NIKTIMVO_192125#r9 | yes | unsupported | yes | QOL, EFF | QOL, SEC |
| 2026-04-22_NIKTIMVO_192125#r10 | yes | overstated | yes | QOL, EFF | QOL, SEC, QNT |
| 2026-04-22_NIKTIMVO_192125#r11 | yes | overstated | yes | QOL, EFF | QOL, QNT, SEC |
| 2026-05-26_SUCRAID_192843#r1 | yes | unsupported | yes | IND | IND, PRE |
| 2026-05-26_SUCRAID_192843#r2 | yes | overstated | yes | IND | IND, RISK |
| 2026-05-26_SUCRAID_192843#r3 | yes | overstated | yes | IND | SUP, IND |
| 2026-06-22_PHOTOFRIN_193307#r3 | yes | unsupported | yes | RISK | EFF |
| 2026-06-22_PHOTOFRIN_193307#r6 | yes | overstated | yes | RISK, ADM | RISK |
| 2026-06-22_PHOTOFRIN_193307#r7 | yes | unsupported | yes | EFF, ADM | EFF |
| 2026-06-22_PHOTOFRIN_193307#r8 | no |  | no | EFF, ADM |  |
| 2026-06-22_PHOTOFRIN_193307#r9 | yes | unsupported | yes | EFF, QNT | EFF |
| 2026-07-15_BEYFORTUS_193721#r1 | yes | overstated | yes | IND | IND, EFF |
| 2026-07-15_BEYFORTUS_193721#r2 | yes | overstated | yes | IND | EFF, QNT |
| 2026-07-15_BEYFORTUS_193721#r3 | yes | unsupported | yes | IND | EFF |
| 2026-07-15_BEYFORTUS_193721#r4 | yes | unsupported | yes | IND | EFF |
| 2026-07-28_FILSPARI_194718#r1 | yes | overstated | yes | EFF | EFF, SUP |
| 2026-07-28_FILSPARI_194718#r2 | yes | overstated | yes | EFF | EFF, IND |
| 2026-07-28_FILSPARI_194718#r3 | yes | unsupported | yes | EFF | EFF |
| 2026-07-28_FILSPARI_194718#r4 | yes | overstated | yes | EFF | EFF |
| 2026-07-28_FILSPARI_194718#r5 | yes | overstated | yes | EFF | EFF, IND |
| 2026-07-28_FILSPARI_194718#r6 | yes | overstated | yes | EFF | EFF, SEC |
| 2026-07-28_FILSPARI_194718#r7 | yes | overstated | yes | EFF | SUP, EFF |
| 2026-07-28_FILSPARI_194718#r8 | yes | overstated | yes | EFF | EFF, SEC |
| 2026-07-28_FILSPARI_194718#r11 | yes | overstated | yes | RISK | RISK |
| 2026-07-28_FILSPARI_194718#r12 | yes | unsupported | yes | RISK | RISK |
| 2026-07-28_FILSPARI_194718#r13 | yes | unsupported | yes | RISK | RISK, SUP |
| 2026-11-17_INLEXZO_196913#r1 | yes | overstated | yes | EFF, SEC | IND, RISK |
| 2026-11-17_INLEXZO_196913#r2 | no |  | no | SEC, EFF |  |
| 2026-11-17_INLEXZO_196913#r3 | no |  | no | EFF, SEC |  |
