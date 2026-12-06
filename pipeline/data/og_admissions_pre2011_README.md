# Law school admissions, fall entering classes 2001–2010 (from the Wayback Machine)

`admissions_pre2011.csv` has one row per school per fall entering class. Columns:

| column | meaning |
|---|---|
| school_raw | school name as printed in the source. Spelling and case vary across editions and sources (e.g. `Yale Law School` vs `YALE UNIVERSITY`), so match names before linking years. |
| year | fall entering class (see "Year labeling") |
| source, source_url, capture_ts | where the row came from; `web.archive.org/web/<capture_ts>id_/<source_url>` gets the raw file |
| apps, offers, matric | total (full-time + part-time) applications, offers (admits), matriculants |
| matric_ft, matric_pt | full-time / part-time matriculants |
| lsat25/50/75, gpa25/50/75 | entering-class percentiles. `score_basis` says whether they are the **total** class figures (2004 and later, plus the fall 2006 xls) or **full-time** only (2001–2003 editions had no Total column). Medians first appear in the fall 2005 data, so lsat50/gpa50 are blank before that. |
| lsat*_ft, gpa*_ft | full-time-only figures, where printed |
| black, hisp, asian, white, total1L | first-year JD enrollment by race/ethnicity. hisp = Mexican American + Puerto Rican + other Hispanic (sum of the separate rows before 2010; the single "All Hispanics" row in the fall 2010 data). total1L is the 1st-year total from the same table. |
| year_basis | how `year` was set (see below) |
| flags | source oddities, left as printed except where noted |

Blank means the source did not report the field, or no usable capture exists.

## Coverage

| Fall class | Schools | From OG PDFs | From ABA xls | apps/offers/matric | LSAT/GPA 25/75 | LSAT/GPA median | 1L ethnicity | Sum of matric |
|---|---|---|---|---|---|---|---|---|
| 2001 | 13 | 13 | 0 | 13 | 13 | 0 | 13 | 3,636 |
| 2002 | 28 | 28 | 0 | 28 | 28 | 0 | 28 | 6,882 |
| 2003 | 12 | 12 | 0 | 12 | 12 | 0 | 12 | 4,024 |
| 2004 | 143 | 143 | 0 | 143 | 143 | 0 | 143 | 37,001 |
| 2005 | 78 | 78 | 0 | 78 | 78 | 78 | 78 | 21,734 |
| 2006 | 195 | 13 | 182 | 195 | 195 | 195 | 13 | 48,082 |
| 2007 | 77 | 77 | 0 | 77 | 77 | 77 | 77 | 19,775 |
| 2008 | 109 | 109 | 0 | 109 | 109 | 109 | 109 | 27,098 |
| 2009 | 65 | 65 | 0 | 65 | 65 | 65 | 65 | 15,019 |
| 2010 | 38 | 38 | 0 | 38 | 38 | 38 | 38 | 11,492 |

Only fall 2006 is complete (all ~195 ABA schools). That year's summed matriculants, 48,082, falls in the expected 48–52k range. The other years cover only the schools whose PDF the Wayback Machine happened to capture, so their sums are partial. Average matriculants per school look normal in every year (230–300). No source for fall 2011 was found here: the 2012 captures of the Official Guide site still serve the fall 2010 PDFs.

Spot checks: Harvard's LSAT median is 172–173 and Yale's is 172–173 in every year that has medians. Yale fall 2006 reads 3,677 apps, 189 matriculants and a 173 median both in its Official Guide PDF and in the ABA xls, which confirms the year labeling.

## Sources

1. **ABA-LSAC Official Guide school pages ("Official ABA Data" PDFs)** on officialguide.lsac.org:
   - `OFFGUIDE/pdf/abaNNN.pdf` (captured 2003–2007)
   - `SearchResults/SchoolPage_PDFs/ABA_LawSchoolData/ABAnnnn.pdf` (captured 2007–2010)
   - `Release/SchoolsABAData/SchoolPage/SchoolPage_PDFs/ABA_LawSchoolData/ABAnnnn.pdf` (captured 2010–2012)

   Each school's PDF sits at a fixed URL and is replaced every edition, so each distinct capture (by CDX digest) is a candidate edition. Downloads were limited to captures from 2005 on, plus a few 2003–2004 captures fetched before that cut. When several captures share a school and year they agree, and the latest one is kept.
2. **ABA `OG Right Page 2008.xls`** (abanet.org/legaled/statistics/charts, captured 2007-09-26). This is the ABA's spreadsheet of the 2008 Official Guide's right-hand page (admissions block) for every school, so it covers fall 2006. It has no ethnicity data. The matching "Left Page" files, which hold enrollment and ethnicity, were never captured, and no other edition's spreadsheets were posted. When a school also has a fall 2006 PDF, the PDF row is kept and the xls row dropped; the two were matched on identical apps and matriculants.

## Year labeling

- PDFs from the 2002–2008 PDF-creation years print the bar-passage season as `Sum YY / Win YY`. The admissions block reports the class entering in the fall of the **Win** year (the ABA questionnaire filed that fall). This gives `year_basis = bar_season`.
- Later PDFs drop the season. On every file that has both a bar season and a PDF CreationDate (367 files), entering year = creation year − 1 without exception. That rule is applied to the rest (`year_basis = pdf_creation_minus_1`). Equivalently, the Official Guide edition year = fall class + 2.
- The xls is the 2008 edition, so its rows are fall 2006 (`edition_2008_minus_2`). The Yale/Harvard/Temple/DePaul figures match the PDFs labeled fall 2006 by bar season.

## Caveats and flags

- `apps_total_ne_ft+pt(...)`: the printed total differs from FT+PT. This is usually legitimate, because applicants to both programs count once in the total. Baylor's totals cover the fall entrants only, since it admits in several terms. `apps_total_printed_0_used_ft+pt` (Louisville 2008) is the one case where I replaced the printed value, using FT+PT.
- `swapped_*25/75_*`: the source printed the 25th percentile above the 75th (Inter American 2002/2004, West Virginia 2004). The two were swapped back.
- `gpa25_implausible`: BYU 2004 prints a 25th-percentile total GPA of 0.53. It is left as printed; the FT figure is 3.53.
- total1L can exceed matric at schools with spring or summer starts (e.g. Cooley, Baylor, South Texas), because the ethnicity table counts all first-years.
- Race categories changed in the fall 2010 data (new federal categories: "All Hispanics", "Asian" without Pacific Islanders, plus a "2 or more races" row), so 2010 is not strictly comparable to earlier years.
- A few schools changed names between editions.

## What was tried and did not help

- **U.S. News** archived rankings tables (2011/2012 editions = fall 2009/2010): every admissions column is "Locked" or blank in the free tables. Specialty tables show FT LSAT 25–75 for about 10–20 schools each, which was not pursued.
- **ILRG** law school rankings: archived only through its "2009" tables, with LSAT/GPA/acceptance rate only. Not pulled.
- **lsac.org data PDFs**: national and regional aggregates only.
- **Release/.../ABA_LawSchoolData.aspx** (2012+): session-based pages, one school per capture, no school id in the URL.
- **Failures**: 3 captures returned 404/no file (listed as FAIL in `../fetch_og.log`). One capture (Western State 2004) is a "not yet approved" placeholder with no data.

## Files

- `../raw/` (145 MB) is not included here. `fetch_list.py` re-downloads it from the `cdx/to_fetch*.txt` listings.
- `../raw/og/` holds the downloaded Official Guide PDFs, untouched, named `<capture_ts>_<file>`. The `lsac*.pdf` files there are narrative school descriptions with no data.
- `../raw/aba_xls/` holds the ABA spreadsheet.
- `../cdx/` holds the CDX listings used, including `to_fetch*.txt`, the exact captures downloaded.
- `../scripts/wb.py` is the polite CDX and id_ download helper. `fetch_list.py` downloads a listing. `parse_og.py` parses the PDFs (writes `og_parsed_all.csv`). `build_dataset.py` dedupes, merges the xls and writes `admissions_pre2011.csv`.
- `og_parsed_all.csv` has every parsed capture, with the FT/PT/Total breakdown for every field.

Rebuild from admissions-wayback/:

```bash
python3 scripts/parse_og.py > derived/og_parsed_all.csv && python3 scripts/build_dataset.py
```
