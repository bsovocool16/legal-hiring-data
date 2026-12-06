# LSAT score-to-percentile tables, 2001–2026

`lsat_percentiles.csv` has one row per (table, scaled score). Rebuild it with
`python3 lsat-percentiles/scripts/build.py` (needs `pdftotext`). The raw files it reads are in
`../raw/`. Three LSAC memos were scanned images, so I typed them into `../transcribed/`. Each
transcription checks out exactly: the score counts add up to LSAC's printed totals, and the
cumulative counts reproduce every printed "percent below".

## Columns

| column | meaning |
|---|---|
| `window_start`, `window_end` | `YYYY-MM` where the source gives months (the June–February memos). Otherwise `YYYY`: the first year of the first testing year and the last year of the last one. So `2020`–`2023` means the 2020-21, 2021-22 and 2022-23 testing years. |
| `window_label` | the window as the source names it |
| `window_kind` | `3yr` (LSAC's reference table: score reports use the three testing years before the current one) or `1yr` (a single testing year) |
| `score` | 120–180 |
| `pct_below` | percent of scores in the window below this score, as published (tenths up to 2020; hundredths in the 2020+ three-year tables) |
| `n_scores` | number of scores at that value, where LSAC printed counts |
| `provenance` | `lsac_official`, `reconstructed_from_lsac_counts`, `secondary`, `secondary_partial` |
| `source`, `source_url`, `capture_ts` | document, URL (a Wayback URL where the file came from the archive), and capture timestamp (`20261205` = downloaded from lsac.org on 5 Dec 2026) |

LSAC counts every score, so repeat takers appear more than once. Before the June 2014–February 2017 memo,
LSAC left out scores earned under nonstandard (accommodated) conditions. From that memo on, it includes them.

## Coverage

Three-year windows (the table a score report used):

| window | provenance | source |
|---|---|---|
| Jun 2001–Feb 2004 | secondary, **18 scores only** (145–159, 163, 166, 172) | Nieswiadomy, *J. Econ. Educ.* 2006, Table 1 |
| Jun 2002–Feb 2005 | **gap** | |
| Jun 2003–Feb 2006 | **gap** | |
| Jun 2004–Feb 2007 | **gap** | |
| Jun 2005–Feb 2008 | secondary | LawSchooli.com chart (2013 Wayback capture) |
| Jun 2006–Feb 2009 | secondary | LawSchooli.com chart |
| Jun 2007–Feb 2010 | LSAC official, with counts | LSAC memo, 14 May 2010 (Wayback) |
| Jun 2008–Feb 2011 | reconstructed from LSAC counts (+ secondary copy) | annual counts pooled from the 2010 and 2013 memos |
| Jun 2009–Feb 2012 | LSAC official, with counts | LSAC memo, 2012 (Wayback) |
| Jun 2010–Feb 2013 | LSAC official, with counts | LSAC memo, 16 May 2013 (Wayback) |
| Jun 2011–Feb 2014 | **gap** | |
| Jun 2012–Feb 2015 | **gap** | |
| Jun 2013–Feb 2016 | **gap** | |
| Jun 2014–Feb 2017 | LSAC official, with counts | LSAC memo, 20 June 2017 (Wayback) |
| 2015-18, 2016-19, 2017-20, 2018-21, 2019-22 | **gap** (no three-year tables found) | |
| 2020-21 to 2022-23 | LSAC official, with counts | LSAC percentile + score-distribution PDFs (lsac.org) |
| 2021-22 to 2023-24 | LSAC official, with counts | same |
| 2022-23 to 2024-25 | LSAC official | lsac.org/data-research/data/lsat-percentiles (Wayback, Oct 2025–Jul 2026) |
| 2023-24 to 2025-26 | LSAC official | same page, live 5 Dec 2026 |

Single testing years (LSAC official): 2007-08, 2008-09, 2009-10, 2010-11, 2011-12, 2012-13
(counts), 2014-15, 2015-16, 2016-17 (counts), 2018-19 and 2019-20 (percent below only, from the
2019-2020 Interpretive Guide), and 2020-21, 2021-22, 2022-23, 2023-24 (counts).
**Missing single years:** everything before 2007-08, 2013-14, 2017-18, 2024-25, and 2025-26.

## How much to trust the secondary rows

The LawSchooli chart reproduces LSAC's tables for 2005-08 through 2009-12. For the three windows
that can be checked against LSAC's own figures (2007-10, 2009-12, and the 2008-11 reconstruction),
it agrees at every score to within 0.05. The only differences are at 179 and 180, where it shows
99.96 and 99.99 against LSAC's 99.9. So its 2005-08 and 2006-09 columns are probably
faithful copies. The 2001-04 row comes from a journal article and covers only 18 scores. It looks
off at 155 (66.7, between 68.7 at 156 and 61.5 at 154).

The 2008-11 reconstruction pools LSAC's own annual counts. It matches LawSchooli's copy of that table to
rounding, which suggests LSAC published the same numbers.

## Sanity checks

- Every table rises monotonically from 120 to 180 (checked in `build.py`).
- The counts in the 2020-23 and 2021-24 score-distribution PDFs reproduce LSAC's hundredths tables to within 0.006.
- The page captures of each 2020+ table agree with each other and with the PDFs.
- Through 2017, the expected landmarks hold: 150 is at 43.8–45.2%, 160 at 79.4–81.7%, and 170 at
  97.1–97.8% in every table.
  After that the scale drifts. In single testing years, 160 falls from 79.2 (2018-19) to 77.0
  (2019-20) and 72.7 (2020-21). In the three-year tables it is 74.3 (2020-23) and 71.1 (2023-26),
  and 150 falls to 36.6. So by 2023-26 the "~80th at 160" rule of thumb is about 10 points too high.

## Gaps worth closing

- **2013-14 single year.** With its counts, the 2011-14, 2012-15 and 2013-16 windows could be built
  exactly from LSAC data. Those three memos (May 2014, 2015, 2016) were posted at
  `lsac.org/docs/default-source/data-(members)/lsat-score-distribution.pdf` or
  `.../data-(lsac-resources)-docs/...`, but Wayback has no copies.
- **2017-18 single year** (plus the three-year tables for 2017-20 through 2019-22). LSAC's
  Interpretive Guides for 2020-21 onward return 403 to automated fetches, and only 2019-2020 is archived.
- **2002-05 through 2004-07.** The 2002–2010 LSAC Interpretive Guide PDFs are linked from
  `lsac.org/Members/AdmissionResources/LSAT-interpretive-guides.asp` (archived 2010–2011; the
  link lists are saved in `raw/wayback/`). The PDFs themselves were never archived. The LSAT/LSDAS
  Information Books for 2002–2009, which Wayback does hold, do not print the percentile table.
- If someone has LSACnet (member-school) access, the memos for these years should all be there.

## LSAT policy changes that affect comparisons across years

Confirmed in the sources used here:
- **June 2014–Feb 2017 memo:** first distribution to include scores from nonstandard (accommodated)
  testing.
- **August 2024:** analytical reasoning ("logic games") replaced by a second scored Logical
  Reasoning section. June 2024 was the last test with logic games (LSAC announcement, October 2023).
- **Retake limits:** LSAC dropped its limit of three tests in two years in 2017, when it added test
  dates. Limits returned from the September 2019 test: five in the current reportable-score period,
  seven in a lifetime. Tests before September 2019 don't count toward them (LSAC "Limits on Repeating
  the Test" page, plus press coverage).

Not checked against an LSAC page in this pass:
- 2006: the ABA switched to having schools report each entrant's highest LSAT score instead of the
  average.
- LSAT-Flex, 2020–2021: the shorter (three scored sections) remote LSAT given during COVID. Check
  LSAC's announcements for the exact dates.
