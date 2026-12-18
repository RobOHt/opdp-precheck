# End to end test of the live site

Run on 17 December 2026 against https://roboht.github.io/opdp-precheck/ (gh-pages deploy of commit 3e29a14), in a Chromium browser at 1440 by 900 and at 390 by 844 (iPhone 12 Pro). Every flow below passed.

| # | Flow | What was checked | Screenshot |
| --- | --- | --- | --- |
| 1 | Overview | Headline numbers match `data/results/final-sonnet/results.json`, the two judge table, the NIKTIMVO worked example, every link, no console errors | `01-overview.png` |
| 2 | Case page | NIKTIMVO: both exhibit pages load, 19 claim boxes; selecting claim 10 ("75% of people (59 out of 79) experienced a response") shows its finding with the label's 0% complete response row highlighted and FDA record 2 marked caught; the missed record 11 is shown as missed | `02-case-niktimvo.png` |
| 3 | Label and Vault | "Show in label" opens the pinned version 5 with its DailyMed links; the Vault panel shows 35 anchors, 17 links and 19 notes; View JSON renders the payload; Download JSON saves `2026-04-22_NIKTIMVO_192125-exhibit-1-vault-annotations.json` (36,111 bytes, valid JSON with the label anchor and piece annotation batches) | `03-case-vault-payload.png` |
| 4 | Cases list | Filters: Graded 48, Not graded 63, All 111 | `04-cases-list.png` |
| 5 | Two exhibits | BEYFORTUS 2026: the exhibit switcher moves between exhibit 1 (10 claims) and exhibit 2 (20 claims); all four exhibit 2 pages load | `05-case-two-exhibits-beyfortus.png` |
| 6 | Not graded letter | NEREUS 2026 (TV ad, no exhibit): the page explains why it is out of scope and lists the FDA records as not assessed | |
| 7 | Results | Recall and precision panels, the explanation of unconfirmed flags, the Sonnet and Haiku comparison, dev and test split | `06-results.png` |
| 8 | Try it | New copy about Kisqali: the label is fetched live from openFDA, 3 claims found and flagged ("is the only", "proven", "42 months" not in the label) with linked passages and BM25 scores; an invalid API key gives "The API key was not accepted"; the key is not in the URL, storage or cookies | `07-try-it-kisqali.png` |
| 9 | Method | All sections render, no dashes in the copy, no broken links | `08-method.png` |
| 10 | Phone | Case page at 390 px: Page, Findings and FDA letter tabs, the selection bar after choosing a claim, no horizontal scrolling | `09-phone-case-niktimvo.png` |
