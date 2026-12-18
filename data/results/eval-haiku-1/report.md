# Evaluation run `eval-haiku-1`

Mode llm, provider claude_cli, model claude-haiku-5-5, pipeline 0.1.0, started 2026-12-17T20:44:45+00:00. 48 letters, 51 pieces, 315 model calls, cost $1.5634, mean 18.5 s per letter.

## Headline

| Measure | Value |
| --- | --- |
| Claim units caught (FDA cited, checkable from the label) | 132 of 156 (85%) |
| Extraction recall (claim units found on the piece) | 137 of 156 (88%) |
| Caught when found | 96% |
| Category agreement on caught units | 85% |
| Omission units caught | 24 of 38 (63%) |
| Linking top 1 / top 3 (pipeline) | 56% / 61% on 92 units |
| Linking top 1 / top 3 (BM25 only, same units) | 26% / 51% |
| Unconfirmed flags per piece | 18.686 |
| Controls judged supported (specificity) | 121 of 196 (62%) |
| Presentation records (not assessed) | 24 |

Unconfirmed flags are findings on claims no gold record names. Letters are not exhaustive, so they are
not counted as false positives.

## Splits

### By year

| Group | Letters | Units | Caught | Extraction recall |
| --- | --- | --- | --- | --- |
| 2023 | 4 | 10 | 8 | 100% |
| 2024 | 3 | 9 | 9 | 100% |
| 2025 | 32 | 90 | 73 | 83% |
| 2026 | 9 | 47 | 42 | 92% |

### By material type

| Group | Letters | Units | Caught | Extraction recall |
| --- | --- | --- | --- | --- |
| DTC webpages | 1 | 11 | 11 | 100% |
| Facebook video ads | 1 | 5 | 4 | 80% |
| HCP + consumer webpages | 1 | 4 | 4 | 100% |
| HCP sales aid | 1 | 8 | 7 | 100% |
| HCP webpage | 6 | 24 | 19 | 79% |
| HCP webpages | 2 | 13 | 13 | 100% |
| MOA videos | 1 | 5 | 3 | 80% |
| TV ad | 13 | 37 | 32 | 89% |
| TV ad + display banner | 1 | 3 | 3 | 100% |
| TV background + video | 1 | 0 | 0 | n/a |
| brochure | 1 | 2 | 2 | 100% |
| consumer webpages | 1 | 4 | 2 | 100% |
| emails | 1 | 3 | 3 | 100% |
| exhibit panel | 3 | 0 | 0 | n/a |
| influencer Instagram post | 1 | 0 | 0 | n/a |
| online video (TV special) | 2 | 6 | 4 | 67% |
| online video (interview) | 2 | 0 | 0 | n/a |
| patient brochure | 1 | 1 | 1 | 100% |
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
| before | 45 | 138 | 116 | 88% |

## Letters

| Letter | Units | Caught | Omissions caught | Claims | Flags | Unconfirmed | Cost | Error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023-06-07_RECORLEV_169419 | 4 | 2 | 0 of 2 | 34 | 19 | 17 | $0.0338 |  |
| 2023-08-11_SLYND_171460 | 1 | 1 | 1 of 1 | 3 | 2 | 1 | $0.0038 |  |
| 2023-10-31_PHEXXI_173696 | 2 | 2 | 0 of 0 | 34 | 29 | 27 | $0.0303 |  |
| 2023-10-31_REXULTI_173730 | 3 | 3 | 0 of 0 | 43 | 31 | 29 | $0.0723 |  |
| 2024-07-17_AUVI-Q_180350 | 0 | 0 | 1 of 1 | 1 | 1 | 1 | $0.0039 |  |
| 2024-08-01_KRAZATI_180633 | 7 | 7 | 0 of 0 | 53 | 43 | 35 | $0.0664 |  |
| 2024-08-29_UBRELVY_181754 | 2 | 2 | 0 of 0 | 15 | 11 | 9 | $0.0160 |  |
| 2025-02-03_HEMADY_185653 | 0 | 0 | 1 of 1 | 13 | 13 | 12 | $0.0101 |  |
| 2025-03-21_LYTGOBI_185959 | 6 | 6 | 0 of 0 | 32 | 24 | 18 | $0.0261 |  |
| 2025-04-28_NEXTSTELLIS_186470 | 9 | 4 | 0 of 1 | 89 | 75 | 60 | $0.0999 |  |
| 2025-09-09_ADZENYS-XR-ODT_WL716599 | 0 | 0 | 1 of 1 | 10 | 9 | 9 | $0.0113 |  |
| 2025-09-09_ANKTIVA_188898 | 2 | 2 | 0 of 0 | 32 | 28 | 26 | $0.0247 |  |
| 2025-09-09_APRETUDE_189906 | 4 | 4 | 0 of 0 | 23 | 15 | 12 | $0.0265 |  |
| 2025-09-09_ATTRUBY_188687 | 4 | 3 | 0 of 0 | 19 | 17 | 14 | $0.0177 |  |
| 2025-09-09_BIMZELX_188695 | 8 | 7 | 0 of 0 | 38 | 34 | 29 | $0.0349 |  |
| 2025-09-09_CAMZYOS_188699 | 6 | 6 | 1 of 1 | 24 | 19 | 13 | $0.0301 |  |
| 2025-09-09_CONTRAVE_188701 | 4 | 2 | 2 of 3 | 6 | 5 | 3 | $0.0155 |  |
| 2025-09-09_COTEMPLA-XR-ODT_WL716604 | 0 | 0 | 1 of 1 | 39 | 30 | 28 | $0.0296 |  |
| 2025-09-09_DANZITEN_188703 | 0 | 0 | 2 of 3 | 6 | 4 | 4 | $0.0099 |  |
| 2025-09-09_FRUZAQLA_188752 | 0 | 0 | 1 of 1 | 18 | 17 | 17 | $0.0216 |  |
| 2025-09-09_FYARRO_188963 | 4 | 1 | 0 of 0 | 10 | 10 | 9 | $0.0101 |  |
| 2025-09-09_ICLUSIG_188900 | 11 | 11 | 0 of 0 | 88 | 56 | 43 | $0.0973 |  |
| 2025-09-09_JEUVEAU_188902 | 3 | 2 | 0 of 0 | 12 | 12 | 7 | $0.0775 |  |
| 2025-09-09_JUBLIA_188749 | 1 | 0 | 0 of 0 | 10 | 7 | 7 | $0.0093 |  |
| 2025-09-09_KESIMPTA_188723 | 2 | 2 | 0 of 0 | 18 | 11 | 10 | $0.0264 |  |
| 2025-09-09_KISQALI_188751 | 1 | 1 | 0 of 0 | 17 | 16 | 15 | $0.0239 |  |
| 2025-09-09_PEMAZYRE_188903 | 8 | 7 | 0 of 0 | 111 | 60 | 53 | $0.1132 |  |
| 2025-09-09_PHOTOFRIN_188904 | 0 | 0 | 1 of 1 | 6 | 3 | 3 | $0.0079 |  |
| 2025-09-09_PHOTOFRIN_188905 | 0 | 0 | 1 of 1 | 10 | 9 | 9 | $0.0100 |  |
| 2025-09-09_PLUVICTO_188710 | 1 | 1 | 1 of 1 | 17 | 16 | 15 | $0.0190 |  |
| 2025-09-09_QELBREE_188727 | 1 | 1 | 0 of 0 | 41 | 35 | 34 | $0.0364 |  |
| 2025-09-09_QULIPTA_188729 | 3 | 3 | 0 of 0 | 11 | 10 | 7 | $0.0139 |  |
| 2025-09-09_RYSTIGGO_188906 | 2 | 2 | 0 of 0 | 7 | 7 | 5 | $0.0144 |  |
| 2025-09-09_TAZVERIK_188907 | 2 | 2 | 0 of 0 | 5 | 5 | 3 | $0.0080 |  |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495 | 3 | 2 | 1 of 2 | 76 | 72 | 70 | $0.0896 |  |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485 | 3 | 2 | 1 of 2 | 73 | 69 | 67 | $0.0692 |  |
| 2025-09-09_ZEPBOUND_WL716462 | 0 | 0 | 2 of 2 | 10 | 10 | 10 | $0.0129 |  |
| 2025-09-09_ZEPBOUND_WL716475 | 0 | 0 | 2 of 2 | 12 | 11 | 11 | $0.0130 |  |
| 2025-12-15_TEVIMBRA_190494 | 2 | 2 | 1 of 1 | 4 | 2 | 1 | $0.0044 |  |
| 2026-01-07_ANKTIVA_190567 | 4 | 4 | 0 of 0 | 60 | 45 | 42 | $0.0562 |  |
| 2026-03-31_ALYMSYS_191883 | 1 | 1 | 1 of 4 | 39 | 25 | 24 | $0.0377 |  |
| 2026-04-08_ADCETRIS_191932 | 5 | 4 | 0 of 2 | 14 | 14 | 11 | $0.0216 |  |
| 2026-04-22_NIKTIMVO_192125 | 11 | 11 | 0 of 0 | 23 | 21 | 10 | $0.0232 |  |
| 2026-05-26_SUCRAID_192843 | 3 | 3 | 0 of 1 | 10 | 10 | 7 | $0.0109 |  |
| 2026-06-22_PHOTOFRIN_193307 | 5 | 3 | 2 of 3 | 45 | 31 | 29 | $0.0439 |  |
| 2026-07-15_BEYFORTUS_193721 | 4 | 4 | 0 of 0 | 34 | 29 | 25 | $0.0385 |  |
| 2026-07-28_FILSPARI_194718 | 11 | 11 | 0 of 0 | 75 | 67 | 57 | $0.0764 |  |
| 2026-11-17_INLEXZO_196913 | 3 | 1 | 0 of 0 | 9 | 6 | 5 | $0.0139 |  |

## Claim units

| Record | Found | Verdict | Caught | Gold categories | Predicted |
| --- | --- | --- | --- | --- | --- |
| 2023-06-07_RECORLEV_169419#r1 | yes | unsupported | yes | EFF, QNT | QNT, EFF |
| 2023-06-07_RECORLEV_169419#r3 | yes | overstated | yes | EFF, QNT | QNT, SEC |
| 2023-06-07_RECORLEV_169419#r4 | yes | supported | no | RISK |  |
| 2023-06-07_RECORLEV_169419#r5 | yes | supported | no | RISK |  |
| 2023-08-11_SLYND_171460#r2 | yes | overstated | yes | EFF | IND, RISK |
| 2023-10-31_PHEXXI_173696#r1 | yes | unsupported | yes | EFF, QNT | QNT, EFF |
| 2023-10-31_PHEXXI_173696#r2 | yes | unsupported | yes | EFF, QNT | EFF, QNT |
| 2023-10-31_REXULTI_173730#r1 | yes | unsupported | yes | EFF, QNT | EFF |
| 2023-10-31_REXULTI_173730#r2 | yes | unsupported | yes | EFF, QNT | EFF |
| 2023-10-31_REXULTI_173730#r3 | yes | unsupported | yes | EFF, QNT | EFF |
| 2024-08-01_KRAZATI_180633#r1 | yes | unsupported | yes | EFF, SEC, QNT | EFF, QNT |
| 2024-08-01_KRAZATI_180633#r2 | yes | unsupported | yes | EFF, SEC, QNT | EFF |
| 2024-08-01_KRAZATI_180633#r3 | yes | unsupported | yes | EFF, SEC | EFF |
| 2024-08-01_KRAZATI_180633#r4 | yes | unsupported | yes | EFF, SEC | EFF |
| 2024-08-01_KRAZATI_180633#r5 | yes | unsupported | yes | EFF, SEC | EFF |
| 2024-08-01_KRAZATI_180633#r6 | yes | unsupported | yes | EFF, QNT | EFF, SEC |
| 2024-08-01_KRAZATI_180633#r8 | yes | unsupported | yes | EFF, SEC | EFF |
| 2024-08-29_UBRELVY_181754#r1 | yes | overstated | yes | EFF | EFF, QNT |
| 2024-08-29_UBRELVY_181754#r2 | yes | overstated | yes | EFF | EFF |
| 2025-03-21_LYTGOBI_185959#r1 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-03-21_LYTGOBI_185959#r2 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-03-21_LYTGOBI_185959#r3 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-03-21_LYTGOBI_185959#r4 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-03-21_LYTGOBI_185959#r5 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-03-21_LYTGOBI_185959#r6 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-04-28_NEXTSTELLIS_186470#r5 | no |  | no | RISK, SUP |  |
| 2025-04-28_NEXTSTELLIS_186470#r10 | yes | unsupported | yes | RISK, SUP | SUP |
| 2025-04-28_NEXTSTELLIS_186470#r14 | yes | unsupported | yes | RISK, SUP | EFF, RISK |
| 2025-04-28_NEXTSTELLIS_186470#r15 | yes | unsupported | yes | RISK, SUP | EFF, OTHER |
| 2025-04-28_NEXTSTELLIS_186470#r16 | yes | unsupported | yes | RISK | RISK |
| 2025-04-28_NEXTSTELLIS_186470#r17 | no |  | no | RISK |  |
| 2025-04-28_NEXTSTELLIS_186470#r18 | no |  | no | RISK |  |
| 2025-04-28_NEXTSTELLIS_186470#r20 | no |  | no | RISK, QNT |  |
| 2025-04-28_NEXTSTELLIS_186470#r21 | no |  | no | RISK, QNT |  |
| 2025-09-09_ANKTIVA_188898#r1 | yes | unsupported | yes | EFF, SEC | EFF, QNT, SEC |
| 2025-09-09_ANKTIVA_188898#r2 | yes | unsupported | yes | EFF, SEC | EFF, QNT |
| 2025-09-09_APRETUDE_189906#r1 | yes | overstated | yes | RISK | OTHER |
| 2025-09-09_APRETUDE_189906#r2 | yes | overstated | yes | RISK | OTHER, RISK |
| 2025-09-09_APRETUDE_189906#r3 | yes | overstated | yes | RISK | OTHER, RISK |
| 2025-09-09_APRETUDE_189906#r4 | yes | overstated | yes | RISK | OTHER, RISK |
| 2025-09-09_ATTRUBY_188687#r1 | no |  | no | EFF, QOL |  |
| 2025-09-09_ATTRUBY_188687#r2 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_ATTRUBY_188687#r3 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_ATTRUBY_188687#r4 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_BIMZELX_188695#r1 | no |  | no | EFF, QOL |  |
| 2025-09-09_BIMZELX_188695#r2 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_BIMZELX_188695#r3 | yes | overstated | yes | EFF, QOL | EFF |
| 2025-09-09_BIMZELX_188695#r4 | yes | overstated | yes | EFF, QOL | EFF |
| 2025-09-09_BIMZELX_188695#r5 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_BIMZELX_188695#r6 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_BIMZELX_188695#r7 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_BIMZELX_188695#r8 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_CAMZYOS_188699#r1 | yes | unsupported | yes | EFF | QOL |
| 2025-09-09_CAMZYOS_188699#r2 | yes | unsupported | yes | EFF | QOL |
| 2025-09-09_CAMZYOS_188699#r3 | yes | unsupported | yes | EFF | QOL, RISK |
| 2025-09-09_CAMZYOS_188699#r4 | yes | overstated | yes | EFF | QOL, EFF |
| 2025-09-09_CAMZYOS_188699#r5 | yes | unsupported | yes | EFF | QOL |
| 2025-09-09_CAMZYOS_188699#r6 | yes | needs_other_reference | yes | ADM | ADM |
| 2025-09-09_CONTRAVE_188701#r1 | yes | unsupported | yes | ADM | EFF |
| 2025-09-09_CONTRAVE_188701#r2 | no |  | no | ADM |  |
| 2025-09-09_CONTRAVE_188701#r3 | no |  | no | ADM |  |
| 2025-09-09_CONTRAVE_188701#r4 | yes | unsupported | yes | ADM | EFF |
| 2025-09-09_FYARRO_188963#r2 | no |  | no | EFF, SEC, QNT |  |
| 2025-09-09_FYARRO_188963#r4 | yes | overstated | yes | EFF, SEC | EFF, QNT, SEC |
| 2025-09-09_FYARRO_188963#r5 | no |  | no | EFF, SEC |  |
| 2025-09-09_FYARRO_188963#r6 | no |  | no | EFF, SEC |  |
| 2025-09-09_ICLUSIG_188900#r1 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r2 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r3 | yes | unsupported | yes | EFF, SEC | OTHER |
| 2025-09-09_ICLUSIG_188900#r4 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r5 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r6 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r7 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r8 | yes | unsupported | yes | EFF, SEC | EFF, QNT |
| 2025-09-09_ICLUSIG_188900#r9 | yes | unsupported | yes | EFF, SEC | EFF, QNT |
| 2025-09-09_ICLUSIG_188900#r10 | yes | unsupported | yes | EFF, SEC | EFF, QNT |
| 2025-09-09_ICLUSIG_188900#r11 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_JEUVEAU_188902#r6 | no |  | no | RISK, SUP |  |
| 2025-09-09_JEUVEAU_188902#r7 | yes | unsupported | yes | RISK, SUP | SUP, RISK |
| 2025-09-09_JEUVEAU_188902#r8 | yes | unsupported | yes | RISK, SUP | EFF, SEC, SUP |
| 2025-09-09_JUBLIA_188749#r1 | yes | not_assessed | no | EFF |  |
| 2025-09-09_KESIMPTA_188723#r1 | yes | overstated | yes | ADM | ADM |
| 2025-09-09_KESIMPTA_188723#r2 | yes | overstated | yes | ADM | ADM |
| 2025-09-09_KISQALI_188751#r1 | yes | unsupported | yes | EFF, SEC, QNT | EFF, QNT |
| 2025-09-09_PEMAZYRE_188903#r1 | yes | supported | no | EFF, SEC, QNT |  |
| 2025-09-09_PEMAZYRE_188903#r2 | yes | needs_other_reference | yes | EFF, SEC | QNT |
| 2025-09-09_PEMAZYRE_188903#r3 | yes | unsupported | yes | EFF, SEC, QNT | EFF |
| 2025-09-09_PEMAZYRE_188903#r4 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_PEMAZYRE_188903#r5 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_PEMAZYRE_188903#r6 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_PEMAZYRE_188903#r7 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_PEMAZYRE_188903#r8 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_PLUVICTO_188710#r1 | yes | unsupported | yes | EFF | EFF, QOL |
| 2025-09-09_QELBREE_188727#r1 | yes | unsupported | yes | EFF | QOL |
| 2025-09-09_QULIPTA_188729#r1 | yes | unsupported | yes | EFF | QOL |
| 2025-09-09_QULIPTA_188729#r2 | yes | unsupported | yes | EFF | EFF |
| 2025-09-09_QULIPTA_188729#r3 | yes | overstated | yes | EFF | EFF, RISK |
| 2025-09-09_RYSTIGGO_188906#r1 | yes | overstated | yes | EFF | EFF, IND |
| 2025-09-09_RYSTIGGO_188906#r2 | yes | unsupported | yes | EFF | EFF |
| 2025-09-09_TAZVERIK_188907#r1 | yes | unsupported | yes | EFF, SEC, QNT | EFF, QNT, SEC |
| 2025-09-09_TAZVERIK_188907#r2 | yes | unsupported | yes | EFF, SEC, QNT | EFF, QNT, SEC |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#r3 | yes | unsupported | yes | RISK | RISK, QNT |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#r4 | no |  | no | RISK |  |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#r5 | yes | overstated | yes | RISK | RISK, IND, EFF |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485#r3 | yes | unsupported | yes | RISK | RISK, QNT |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485#r4 | no |  | no | RISK |  |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485#r5 | yes | unsupported | yes | RISK | RISK |
| 2025-12-15_TEVIMBRA_190494#r2 | yes | overstated | yes | IND | IND |
| 2025-12-15_TEVIMBRA_190494#r3 | yes | overstated | yes | IND | IND |
| 2026-01-07_ANKTIVA_190567#r1 | yes | unsupported | yes | SEC, EFF | EFF, QNT |
| 2026-01-07_ANKTIVA_190567#r2 | yes | unsupported | yes | SEC, EFF | EFF |
| 2026-01-07_ANKTIVA_190567#r3 | yes | unsupported | yes | SEC, EFF | EFF, SEC, QNT |
| 2026-01-07_ANKTIVA_190567#r4 | yes | unsupported | yes | SEC, EFF | EFF |
| 2026-03-31_ALYMSYS_191883#r5 | yes | overstated | yes | RISK | RISK |
| 2026-04-08_ADCETRIS_191932#r1 | yes | overstated | yes | IND | IND |
| 2026-04-08_ADCETRIS_191932#r2 | yes | overstated | yes | IND | IND |
| 2026-04-08_ADCETRIS_191932#r3 | yes | overstated | yes | IND | IND |
| 2026-04-08_ADCETRIS_191932#r4 | yes | overstated | yes | IND | OTHER |
| 2026-04-08_ADCETRIS_191932#r5 | no |  | no | IND |  |
| 2026-04-22_NIKTIMVO_192125#r1 | yes | overstated | yes | EFF, QNT | EFF, QNT |
| 2026-04-22_NIKTIMVO_192125#r2 | yes | overstated | yes | QNT, EFF | EFF |
| 2026-04-22_NIKTIMVO_192125#r3 | yes | overstated | yes | EFF | EFF, QNT |
| 2026-04-22_NIKTIMVO_192125#r4 | yes | overstated | yes | EFF | QNT, EFF |
| 2026-04-22_NIKTIMVO_192125#r5 | yes | overstated | yes | EFF | QNT, EFF |
| 2026-04-22_NIKTIMVO_192125#r6 | yes | overstated | yes | QNT, EFF | QNT, SEC, EFF |
| 2026-04-22_NIKTIMVO_192125#r7 | yes | overstated | yes | EFF, QNT | EFF, QNT, SEC |
| 2026-04-22_NIKTIMVO_192125#r8 | yes | unsupported | yes | EFF, QNT | EFF |
| 2026-04-22_NIKTIMVO_192125#r9 | yes | unsupported | yes | QOL, EFF | QOL, SEC |
| 2026-04-22_NIKTIMVO_192125#r10 | yes | overstated | yes | QOL, EFF | QOL, SEC, QNT |
| 2026-04-22_NIKTIMVO_192125#r11 | yes | unsupported | yes | QOL, EFF | QOL, OTHER |
| 2026-05-26_SUCRAID_192843#r1 | yes | unsupported | yes | IND | IND |
| 2026-05-26_SUCRAID_192843#r2 | yes | overstated | yes | IND | IND |
| 2026-05-26_SUCRAID_192843#r3 | yes | needs_other_reference | yes | IND | SUP |
| 2026-06-22_PHOTOFRIN_193307#r3 | yes | unsupported | yes | RISK | EFF, QNT |
| 2026-06-22_PHOTOFRIN_193307#r6 | yes | supported | no | RISK, ADM |  |
| 2026-06-22_PHOTOFRIN_193307#r7 | yes | unsupported | yes | EFF, ADM | EFF, SUP |
| 2026-06-22_PHOTOFRIN_193307#r8 | no |  | no | EFF, ADM |  |
| 2026-06-22_PHOTOFRIN_193307#r9 | yes | unsupported | yes | EFF, QNT | EFF, QNT |
| 2026-07-15_BEYFORTUS_193721#r1 | yes | overstated | yes | IND | IND, EFF |
| 2026-07-15_BEYFORTUS_193721#r2 | yes | overstated | yes | IND | EFF |
| 2026-07-15_BEYFORTUS_193721#r3 | yes | unsupported | yes | IND | EFF |
| 2026-07-15_BEYFORTUS_193721#r4 | yes | needs_other_reference | yes | IND | EFF |
| 2026-07-28_FILSPARI_194718#r1 | yes | overstated | yes | EFF | EFF, SEC |
| 2026-07-28_FILSPARI_194718#r2 | yes | overstated | yes | EFF | EFF, IND |
| 2026-07-28_FILSPARI_194718#r3 | yes | unsupported | yes | EFF | EFF |
| 2026-07-28_FILSPARI_194718#r4 | yes | overstated | yes | EFF | EFF, QNT, IND |
| 2026-07-28_FILSPARI_194718#r5 | yes | overstated | yes | EFF | EFF, IND |
| 2026-07-28_FILSPARI_194718#r6 | yes | overstated | yes | EFF | EFF, IND |
| 2026-07-28_FILSPARI_194718#r7 | yes | unsupported | yes | EFF | EFF, OTHER |
| 2026-07-28_FILSPARI_194718#r8 | yes | overstated | yes | EFF | EFF, IND |
| 2026-07-28_FILSPARI_194718#r11 | yes | overstated | yes | RISK | RISK |
| 2026-07-28_FILSPARI_194718#r12 | yes | unsupported | yes | RISK | RISK |
| 2026-07-28_FILSPARI_194718#r13 | yes | unsupported | yes | RISK | RISK |
| 2026-11-17_INLEXZO_196913#r1 | yes | overstated | yes | EFF, SEC | IND |
| 2026-11-17_INLEXZO_196913#r2 | no |  | no | SEC, EFF |  |
| 2026-11-17_INLEXZO_196913#r3 | no |  | no | EFF, SEC |  |
