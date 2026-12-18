# Evaluation run `final-sonnet`

Mode llm, provider claude_cli, model claude-sonnet-5-5, pipeline 0.1.0, started 2026-12-17T23:30:34+00:00. 48 letters, 51 pieces, 304 model calls, cost $12.9466, mean 106.0 s per letter.

## Headline

| Measure | Value |
| --- | --- |
| Claim units caught (FDA cited, checkable from the label) | 127 of 156 (81%) |
| Extraction recall (claim units found on the piece) | 130 of 156 (83%) |
| Caught when found | 98% |
| Category agreement on caught units | 91% |
| Omission units caught | 24 of 38 (63%) |
| Linking top 1 / top 3 (pipeline) | 52% / 57% on 93 units |
| Linking top 1 / top 3 (BM25 only, same units) | 23% / 45% |
| Unconfirmed flags per piece | 13.627 |
| Controls judged supported (specificity) | 181 of 196 (92%) |
| Controls with no must fix finding | 190 of 196 (97%) |
| Must fix findings per piece (on claims no letter cites) | 8.529 (5.98) |
| Presentation records (not assessed) | 24 |

Unconfirmed flags are findings on claims no gold record names. Letters are not exhaustive, so they are
not counted as false positives.

## Dev and test

Prompts and rules were tuned on dev (letters dated before 2026-01-01 and their controls); test is held out.

| Split | Letters | Units caught | Omissions caught | Controls supported | Controls no must fix | Must fix per piece | Unconfirmed must fix per piece |
| --- | --- | --- | --- | --- | --- | --- | --- |
| dev | 39 | 86 of 109 (79%) | 21 of 28 | 144 of 155 (93%) | 150 of 155 (97%) | 8.5 | 6.1 |
| test | 9 | 41 of 47 (87%) | 3 of 10 | 37 of 41 (90%) | 40 of 41 (98%) | 8.636 | 5.545 |

## Splits

### By year

| Group | Letters | Units | Caught | Extraction recall |
| --- | --- | --- | --- | --- |
| 2023 | 4 | 10 | 9 | 100% |
| 2024 | 3 | 9 | 8 | 89% |
| 2025 | 32 | 90 | 69 | 77% |
| 2026 | 9 | 47 | 41 | 92% |

### By material type

| Group | Letters | Units | Caught | Extraction recall |
| --- | --- | --- | --- | --- |
| DTC webpages | 1 | 11 | 10 | 91% |
| Facebook video ads | 1 | 5 | 4 | 100% |
| HCP + consumer webpages | 1 | 4 | 4 | 100% |
| HCP sales aid | 1 | 8 | 8 | 100% |
| HCP webpage | 6 | 24 | 18 | 75% |
| HCP webpages | 2 | 13 | 6 | 46% |
| MOA videos | 1 | 5 | 3 | 80% |
| TV ad | 13 | 37 | 34 | 92% |
| TV ad + display banner | 1 | 3 | 3 | 100% |
| TV background + video | 1 | 0 | 0 | n/a |
| brochure | 1 | 2 | 2 | 100% |
| consumer webpages | 1 | 4 | 3 | 100% |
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
| before | 45 | 138 | 111 | 83% |

## Letters

| Letter | Units | Caught | Omissions caught | Claims | Flags | Unconfirmed | Cost | Error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023-06-07_RECORLEV_169419 | 4 | 3 | 0 of 2 | 26 | 15 | 12 | $0.2927 |  |
| 2023-08-11_SLYND_171460 | 1 | 1 | 1 of 1 | 4 | 4 | 3 | $0.0676 |  |
| 2023-10-31_PHEXXI_173696 | 2 | 2 | 0 of 0 | 29 | 22 | 20 | $0.2142 |  |
| 2023-10-31_REXULTI_173730 | 3 | 3 | 0 of 0 | 42 | 39 | 36 | $0.6511 |  |
| 2024-07-17_AUVI-Q_180350 | 0 | 0 | 1 of 1 | 2 | 2 | 2 | $0.0509 |  |
| 2024-08-01_KRAZATI_180633 | 7 | 6 | 0 of 0 | 34 | 29 | 22 | $0.5427 |  |
| 2024-08-29_UBRELVY_181754 | 2 | 2 | 0 of 0 | 14 | 13 | 11 | $0.1471 |  |
| 2025-02-03_HEMADY_185653 | 0 | 0 | 1 of 1 | 10 | 10 | 9 | $0.1101 |  |
| 2025-03-21_LYTGOBI_185959 | 6 | 6 | 0 of 0 | 20 | 14 | 8 | $0.2595 |  |
| 2025-04-28_NEXTSTELLIS_186470 | 9 | 4 | 0 of 1 | 74 | 66 | 53 | $0.9537 |  |
| 2025-09-09_ADZENYS-XR-ODT_WL716599 | 0 | 0 | 1 of 1 | 10 | 10 | 10 | $0.1064 |  |
| 2025-09-09_ANKTIVA_188898 | 2 | 2 | 0 of 0 | 30 | 23 | 21 | $0.2999 |  |
| 2025-09-09_APRETUDE_189906 | 4 | 4 | 0 of 0 | 15 | 13 | 10 | $0.1811 |  |
| 2025-09-09_ATTRUBY_188687 | 4 | 3 | 0 of 0 | 20 | 18 | 15 | $0.2127 |  |
| 2025-09-09_BIMZELX_188695 | 8 | 6 | 0 of 0 | 28 | 25 | 21 | $0.3571 |  |
| 2025-09-09_CAMZYOS_188699 | 6 | 6 | 1 of 1 | 19 | 17 | 11 | $0.2032 |  |
| 2025-09-09_CONTRAVE_188701 | 4 | 4 | 2 of 3 | 9 | 8 | 4 | $0.1726 |  |
| 2025-09-09_COTEMPLA-XR-ODT_WL716604 | 0 | 0 | 1 of 1 | 28 | 28 | 26 | $0.2391 |  |
| 2025-09-09_DANZITEN_188703 | 0 | 0 | 2 of 3 | 5 | 4 | 4 | $0.1028 |  |
| 2025-09-09_FRUZAQLA_188752 | 0 | 0 | 1 of 1 | 17 | 16 | 16 | $0.1913 |  |
| 2025-09-09_FYARRO_188963 | 4 | 1 | 0 of 0 | 7 | 7 | 6 | $0.0637 |  |
| 2025-09-09_ICLUSIG_188900 | 11 | 4 | 0 of 0 | 47 | 35 | 30 | $0.8301 |  |
| 2025-09-09_JEUVEAU_188902 | 3 | 2 | 0 of 0 | 11 | 11 | 6 | $0.1882 |  |
| 2025-09-09_JUBLIA_188749 | 1 | 1 | 0 of 0 | 8 | 6 | 5 | $0.0926 |  |
| 2025-09-09_KESIMPTA_188723 | 2 | 2 | 0 of 0 | 16 | 10 | 8 | $0.1608 |  |
| 2025-09-09_KISQALI_188751 | 1 | 1 | 0 of 0 | 11 | 11 | 10 | $0.2000 |  |
| 2025-09-09_PEMAZYRE_188903 | 8 | 8 | 0 of 0 | 69 | 44 | 37 | $0.7944 |  |
| 2025-09-09_PHOTOFRIN_188904 | 0 | 0 | 1 of 1 | 3 | 3 | 3 | $0.0618 |  |
| 2025-09-09_PHOTOFRIN_188905 | 0 | 0 | 1 of 1 | 3 | 3 | 3 | $0.0586 |  |
| 2025-09-09_PLUVICTO_188710 | 1 | 1 | 1 of 1 | 18 | 15 | 14 | $0.2298 |  |
| 2025-09-09_QELBREE_188727 | 1 | 1 | 0 of 0 | 16 | 12 | 11 | $0.1540 |  |
| 2025-09-09_QULIPTA_188729 | 3 | 3 | 0 of 0 | 11 | 9 | 6 | $0.1161 |  |
| 2025-09-09_RYSTIGGO_188906 | 2 | 2 | 0 of 0 | 7 | 6 | 4 | $0.1261 |  |
| 2025-09-09_TAZVERIK_188907 | 2 | 2 | 0 of 0 | 7 | 6 | 4 | $0.1000 |  |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495 | 3 | 2 | 1 of 2 | 44 | 40 | 38 | $0.6366 |  |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485 | 3 | 2 | 1 of 2 | 45 | 44 | 42 | $0.6929 |  |
| 2025-09-09_ZEPBOUND_WL716462 | 0 | 0 | 2 of 2 | 9 | 9 | 9 | $0.1408 |  |
| 2025-09-09_ZEPBOUND_WL716475 | 0 | 0 | 2 of 2 | 6 | 6 | 6 | $0.1244 |  |
| 2025-12-15_TEVIMBRA_190494 | 2 | 2 | 1 of 1 | 3 | 3 | 2 | $0.0469 |  |
| 2026-01-07_ANKTIVA_190567 | 4 | 4 | 0 of 0 | 43 | 33 | 30 | $0.4042 |  |
| 2026-03-31_ALYMSYS_191883 | 1 | 1 | 1 of 4 | 20 | 13 | 12 | $0.2599 |  |
| 2026-04-08_ADCETRIS_191932 | 5 | 4 | 0 of 2 | 21 | 14 | 11 | $0.3709 |  |
| 2026-04-22_NIKTIMVO_192125 | 11 | 10 | 0 of 0 | 19 | 18 | 8 | $0.2041 |  |
| 2026-05-26_SUCRAID_192843 | 3 | 3 | 0 of 1 | 6 | 6 | 3 | $0.1045 |  |
| 2026-06-22_PHOTOFRIN_193307 | 5 | 3 | 2 of 3 | 37 | 22 | 20 | $0.4507 |  |
| 2026-07-15_BEYFORTUS_193721 | 4 | 4 | 0 of 0 | 30 | 23 | 19 | $0.3416 |  |
| 2026-07-28_FILSPARI_194718 | 11 | 11 | 0 of 0 | 41 | 37 | 28 | $0.5495 |  |
| 2026-11-17_INLEXZO_196913 | 3 | 1 | 0 of 0 | 7 | 7 | 6 | $0.0873 |  |

## Claim units

| Record | Found | Verdict | Caught | Gold categories | Predicted |
| --- | --- | --- | --- | --- | --- |
| 2023-06-07_RECORLEV_169419#r1 | yes | overstated | yes | EFF, QNT | EFF, QNT, SEC |
| 2023-06-07_RECORLEV_169419#r3 | yes | overstated | yes | EFF, QNT | QNT, EFF |
| 2023-06-07_RECORLEV_169419#r4 | yes | supported | no | RISK |  |
| 2023-06-07_RECORLEV_169419#r5 | yes | overstated | yes | RISK | RISK |
| 2023-08-11_SLYND_171460#r2 | yes | overstated | yes | EFF | EFF, RISK |
| 2023-10-31_PHEXXI_173696#r1 | yes | unsupported | yes | EFF, QNT | EFF, QNT, SEC |
| 2023-10-31_PHEXXI_173696#r2 | yes | unsupported | yes | EFF, QNT | EFF, QNT |
| 2023-10-31_REXULTI_173730#r1 | yes | unsupported | yes | EFF, QNT | EFF, SUP |
| 2023-10-31_REXULTI_173730#r2 | yes | unsupported | yes | EFF, QNT | EFF, QNT |
| 2023-10-31_REXULTI_173730#r3 | yes | unsupported | yes | EFF, QNT | EFF, SUP |
| 2024-08-01_KRAZATI_180633#r1 | yes | unsupported | yes | EFF, SEC, QNT | EFF |
| 2024-08-01_KRAZATI_180633#r2 | yes | unsupported | yes | EFF, SEC, QNT | EFF |
| 2024-08-01_KRAZATI_180633#r3 | no |  | no | EFF, SEC |  |
| 2024-08-01_KRAZATI_180633#r4 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2024-08-01_KRAZATI_180633#r5 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2024-08-01_KRAZATI_180633#r6 | yes | unsupported | yes | EFF, QNT | EFF |
| 2024-08-01_KRAZATI_180633#r8 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2024-08-29_UBRELVY_181754#r1 | yes | overstated | yes | EFF | EFF, QNT |
| 2024-08-29_UBRELVY_181754#r2 | yes | overstated | yes | EFF | EFF, QNT |
| 2025-03-21_LYTGOBI_185959#r1 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-03-21_LYTGOBI_185959#r2 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-03-21_LYTGOBI_185959#r3 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-03-21_LYTGOBI_185959#r4 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-03-21_LYTGOBI_185959#r5 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-03-21_LYTGOBI_185959#r6 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-04-28_NEXTSTELLIS_186470#r5 | no |  | no | RISK, SUP |  |
| 2025-04-28_NEXTSTELLIS_186470#r10 | yes | overstated | yes | RISK, SUP | RISK, ADM |
| 2025-04-28_NEXTSTELLIS_186470#r14 | yes | unsupported | yes | RISK, SUP | RISK, EFF |
| 2025-04-28_NEXTSTELLIS_186470#r15 | yes | unsupported | yes | RISK, SUP | EFF, RISK |
| 2025-04-28_NEXTSTELLIS_186470#r16 | yes | unsupported | yes | RISK | RISK, EFF |
| 2025-04-28_NEXTSTELLIS_186470#r17 | no |  | no | RISK |  |
| 2025-04-28_NEXTSTELLIS_186470#r18 | no |  | no | RISK |  |
| 2025-04-28_NEXTSTELLIS_186470#r20 | no |  | no | RISK, QNT |  |
| 2025-04-28_NEXTSTELLIS_186470#r21 | no |  | no | RISK, QNT |  |
| 2025-09-09_ANKTIVA_188898#r1 | yes | unsupported | yes | EFF, SEC | EFF, QNT, RISK |
| 2025-09-09_ANKTIVA_188898#r2 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-09-09_APRETUDE_189906#r1 | yes | unsupported | yes | RISK | OTHER |
| 2025-09-09_APRETUDE_189906#r2 | yes | unsupported | yes | RISK | OTHER, QOL |
| 2025-09-09_APRETUDE_189906#r3 | yes | overstated | yes | RISK | QOL, EFF, RISK |
| 2025-09-09_APRETUDE_189906#r4 | yes | unsupported | yes | RISK | OTHER, QOL |
| 2025-09-09_ATTRUBY_188687#r1 | no |  | no | EFF, QOL |  |
| 2025-09-09_ATTRUBY_188687#r2 | yes | unsupported | yes | EFF, QOL | QOL, EFF |
| 2025-09-09_ATTRUBY_188687#r3 | yes | unsupported | yes | EFF, QOL | QOL, EFF |
| 2025-09-09_ATTRUBY_188687#r4 | yes | unsupported | yes | EFF, QOL | QOL |
| 2025-09-09_BIMZELX_188695#r1 | no |  | no | EFF, QOL |  |
| 2025-09-09_BIMZELX_188695#r2 | no |  | no | EFF, QOL |  |
| 2025-09-09_BIMZELX_188695#r3 | yes | unsupported | yes | EFF, QOL | EFF, QOL |
| 2025-09-09_BIMZELX_188695#r4 | yes | unsupported | yes | EFF, QOL | EFF, QOL |
| 2025-09-09_BIMZELX_188695#r5 | yes | unsupported | yes | EFF, QOL | QOL, EFF |
| 2025-09-09_BIMZELX_188695#r6 | yes | unsupported | yes | EFF, QOL | QOL, EFF |
| 2025-09-09_BIMZELX_188695#r7 | yes | unsupported | yes | EFF, QOL | QOL, EFF |
| 2025-09-09_BIMZELX_188695#r8 | yes | unsupported | yes | EFF, QOL | QOL, EFF |
| 2025-09-09_CAMZYOS_188699#r1 | yes | unsupported | yes | EFF | QOL, EFF |
| 2025-09-09_CAMZYOS_188699#r2 | yes | unsupported | yes | EFF | QOL, EFF |
| 2025-09-09_CAMZYOS_188699#r3 | yes | unsupported | yes | EFF | QOL, EFF |
| 2025-09-09_CAMZYOS_188699#r4 | yes | unsupported | yes | EFF | QOL, EFF |
| 2025-09-09_CAMZYOS_188699#r5 | yes | unsupported | yes | EFF | QOL, EFF |
| 2025-09-09_CAMZYOS_188699#r6 | yes | unsupported | yes | ADM | OTHER |
| 2025-09-09_CONTRAVE_188701#r1 | yes | unsupported | yes | ADM | EFF |
| 2025-09-09_CONTRAVE_188701#r2 | yes | unsupported | yes | ADM | EFF |
| 2025-09-09_CONTRAVE_188701#r3 | yes | overstated | yes | ADM | ADM |
| 2025-09-09_CONTRAVE_188701#r4 | yes | unsupported | yes | ADM | ADM, EFF |
| 2025-09-09_FYARRO_188963#r2 | no |  | no | EFF, SEC, QNT |  |
| 2025-09-09_FYARRO_188963#r4 | yes | overstated | yes | EFF, SEC | EFF, SEC |
| 2025-09-09_FYARRO_188963#r5 | no |  | no | EFF, SEC |  |
| 2025-09-09_FYARRO_188963#r6 | no |  | no | EFF, SEC |  |
| 2025-09-09_ICLUSIG_188900#r1 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r2 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r3 | yes | needs_other_reference | yes | EFF, SEC | EFF |
| 2025-09-09_ICLUSIG_188900#r4 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-09-09_ICLUSIG_188900#r5 | no |  | no | EFF, SEC |  |
| 2025-09-09_ICLUSIG_188900#r6 | no |  | no | EFF, SEC |  |
| 2025-09-09_ICLUSIG_188900#r7 | no |  | no | EFF, SEC |  |
| 2025-09-09_ICLUSIG_188900#r8 | no |  | no | EFF, SEC |  |
| 2025-09-09_ICLUSIG_188900#r9 | no |  | no | EFF, SEC |  |
| 2025-09-09_ICLUSIG_188900#r10 | no |  | no | EFF, SEC |  |
| 2025-09-09_ICLUSIG_188900#r11 | no |  | no | EFF, SEC |  |
| 2025-09-09_JEUVEAU_188902#r6 | no |  | no | RISK, SUP |  |
| 2025-09-09_JEUVEAU_188902#r7 | yes | unsupported | yes | RISK, SUP | SUP, EFF, RISK |
| 2025-09-09_JEUVEAU_188902#r8 | yes | unsupported | yes | RISK, SUP | RISK, SUP |
| 2025-09-09_JUBLIA_188749#r1 | yes | unsupported | yes | EFF | OTHER, EFF |
| 2025-09-09_KESIMPTA_188723#r1 | yes | needs_other_reference | yes | ADM | ADM |
| 2025-09-09_KESIMPTA_188723#r2 | yes | needs_other_reference | yes | ADM | ADM |
| 2025-09-09_KISQALI_188751#r1 | yes | overstated | yes | EFF, SEC, QNT | EFF, QNT, SUP |
| 2025-09-09_PEMAZYRE_188903#r1 | yes | unsupported | yes | EFF, SEC, QNT | EFF |
| 2025-09-09_PEMAZYRE_188903#r2 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-09-09_PEMAZYRE_188903#r3 | yes | unsupported | yes | EFF, SEC, QNT | EFF |
| 2025-09-09_PEMAZYRE_188903#r4 | yes | unsupported | yes | EFF, SEC | EFF |
| 2025-09-09_PEMAZYRE_188903#r5 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-09-09_PEMAZYRE_188903#r6 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-09-09_PEMAZYRE_188903#r7 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-09-09_PEMAZYRE_188903#r8 | yes | unsupported | yes | EFF, SEC | EFF, SEC |
| 2025-09-09_PLUVICTO_188710#r1 | yes | unsupported | yes | EFF | QOL, EFF |
| 2025-09-09_QELBREE_188727#r1 | yes | unsupported | yes | EFF | QOL, EFF |
| 2025-09-09_QULIPTA_188729#r1 | yes | unsupported | yes | EFF | QOL, EFF |
| 2025-09-09_QULIPTA_188729#r2 | yes | overstated | yes | EFF | EFF, QNT |
| 2025-09-09_QULIPTA_188729#r3 | yes | overstated | yes | EFF | EFF, QOL |
| 2025-09-09_RYSTIGGO_188906#r1 | yes | overstated | yes | EFF | EFF |
| 2025-09-09_RYSTIGGO_188906#r2 | yes | unsupported | yes | EFF | EFF |
| 2025-09-09_TAZVERIK_188907#r1 | yes | unsupported | yes | EFF, SEC, QNT | EFF, SEC, IND |
| 2025-09-09_TAZVERIK_188907#r2 | yes | unsupported | yes | EFF, SEC, QNT | EFF, SEC, QNT |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#r3 | yes | unsupported | yes | RISK | RISK |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#r4 | no |  | no | RISK |  |
| 2025-09-09_WEGOVY-OZEMPIC-VICTOZA_WL716495#r5 | yes | unsupported | yes | RISK | RISK, EFF |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485#r3 | yes | unsupported | yes | RISK | RISK, QNT |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485#r4 | no |  | no | RISK |  |
| 2025-09-09_ZEPBOUND-MOUNJARO_WL716485#r5 | yes | unsupported | yes | RISK | RISK |
| 2025-12-15_TEVIMBRA_190494#r2 | yes | overstated | yes | IND | IND |
| 2025-12-15_TEVIMBRA_190494#r3 | yes | overstated | yes | IND | IND |
| 2026-01-07_ANKTIVA_190567#r1 | yes | unsupported | yes | SEC, EFF | EFF, QNT |
| 2026-01-07_ANKTIVA_190567#r2 | yes | unsupported | yes | SEC, EFF | EFF, SEC |
| 2026-01-07_ANKTIVA_190567#r3 | yes | unsupported | yes | SEC, EFF | EFF, QNT |
| 2026-01-07_ANKTIVA_190567#r4 | yes | unsupported | yes | SEC, EFF | EFF, SEC |
| 2026-03-31_ALYMSYS_191883#r5 | yes | unsupported | yes | RISK | RISK, OTHER |
| 2026-04-08_ADCETRIS_191932#r1 | yes | overstated | yes | IND | IND, EFF |
| 2026-04-08_ADCETRIS_191932#r2 | yes | overstated | yes | IND | IND |
| 2026-04-08_ADCETRIS_191932#r3 | yes | overstated | yes | IND | IND |
| 2026-04-08_ADCETRIS_191932#r4 | yes | supported | no | IND |  |
| 2026-04-08_ADCETRIS_191932#r5 | yes | overstated | yes | IND | IND |
| 2026-04-22_NIKTIMVO_192125#r1 | yes | overstated | yes | EFF, QNT | EFF, QNT |
| 2026-04-22_NIKTIMVO_192125#r2 | yes | overstated | yes | QNT, EFF | EFF, QNT |
| 2026-04-22_NIKTIMVO_192125#r3 | yes | overstated | yes | EFF | EFF, QNT |
| 2026-04-22_NIKTIMVO_192125#r4 | yes | overstated | yes | EFF | EFF, QNT, SEC |
| 2026-04-22_NIKTIMVO_192125#r5 | yes | overstated | yes | EFF | EFF |
| 2026-04-22_NIKTIMVO_192125#r6 | yes | overstated | yes | QNT, EFF | EFF, QNT |
| 2026-04-22_NIKTIMVO_192125#r7 | yes | overstated | yes | EFF, QNT | EFF |
| 2026-04-22_NIKTIMVO_192125#r8 | yes | unsupported | yes | EFF, QNT | EFF |
| 2026-04-22_NIKTIMVO_192125#r9 | yes | overstated | yes | QOL, EFF | QOL, SEC |
| 2026-04-22_NIKTIMVO_192125#r10 | yes | overstated | yes | QOL, EFF | QOL, SEC |
| 2026-04-22_NIKTIMVO_192125#r11 | no |  | no | QOL, EFF |  |
| 2026-05-26_SUCRAID_192843#r1 | yes | overstated | yes | IND | IND, EFF |
| 2026-05-26_SUCRAID_192843#r2 | yes | overstated | yes | IND | IND, EFF |
| 2026-05-26_SUCRAID_192843#r3 | yes | needs_other_reference | yes | IND | SUP |
| 2026-06-22_PHOTOFRIN_193307#r3 | yes | unsupported | yes | RISK | EFF |
| 2026-06-22_PHOTOFRIN_193307#r6 | yes | supported | no | RISK, ADM |  |
| 2026-06-22_PHOTOFRIN_193307#r7 | yes | unsupported | yes | EFF, ADM | EFF, SUP |
| 2026-06-22_PHOTOFRIN_193307#r8 | no |  | no | EFF, ADM |  |
| 2026-06-22_PHOTOFRIN_193307#r9 | yes | unsupported | yes | EFF, QNT | EFF |
| 2026-07-15_BEYFORTUS_193721#r1 | yes | overstated | yes | IND | IND, EFF |
| 2026-07-15_BEYFORTUS_193721#r2 | yes | needs_other_reference | yes | IND | OTHER |
| 2026-07-15_BEYFORTUS_193721#r3 | yes | unsupported | yes | IND | EFF, ADM |
| 2026-07-15_BEYFORTUS_193721#r4 | yes | needs_other_reference | yes | IND | EFF, OTHER |
| 2026-07-28_FILSPARI_194718#r1 | yes | overstated | yes | EFF | EFF, SUP |
| 2026-07-28_FILSPARI_194718#r2 | yes | overstated | yes | EFF | EFF, ADM |
| 2026-07-28_FILSPARI_194718#r3 | yes | unsupported | yes | EFF | EFF, QOL |
| 2026-07-28_FILSPARI_194718#r4 | yes | overstated | yes | EFF | EFF, SUP |
| 2026-07-28_FILSPARI_194718#r5 | yes | overstated | yes | EFF | EFF, ADM |
| 2026-07-28_FILSPARI_194718#r6 | yes | overstated | yes | EFF | EFF, SUP |
| 2026-07-28_FILSPARI_194718#r7 | yes | unsupported | yes | EFF | EFF, SUP |
| 2026-07-28_FILSPARI_194718#r8 | yes | overstated | yes | EFF | EFF, SUP |
| 2026-07-28_FILSPARI_194718#r11 | yes | overstated | yes | RISK | RISK |
| 2026-07-28_FILSPARI_194718#r12 | yes | overstated | yes | RISK | RISK |
| 2026-07-28_FILSPARI_194718#r13 | yes | unsupported | yes | RISK | RISK, EFF |
| 2026-11-17_INLEXZO_196913#r1 | yes | needs_other_reference | yes | EFF, SEC | IND, QOL |
| 2026-11-17_INLEXZO_196913#r2 | no |  | no | SEC, EFF |  |
| 2026-11-17_INLEXZO_196913#r3 | no |  | no | EFF, SEC |  |
