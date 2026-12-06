# legal-hiring-data

Data and code behind ["Do law school rankings matter?"](https://bsovocool16.github.io/notes/biglaw-through-the-crash.html), a post on law school admissions, BigLaw hiring through the 2008 crash, cost of attendance, and *SFFA*.

## Layout

- `rankings-post/` — what the post's charts are drawn from.
  - `data/*.csv`: the summary tables each chart uses.
  - `make_figures.py`: redraws every chart into `rankings-post/figures/` and prints the numbers the post quotes. Run from the repo root: `python rankings-post/make_figures.py` (needs pandas, numpy, matplotlib).
- `pipeline/` — how those tables were built.
  - `scripts/`: build and analysis scripts. The `build_*` scripts read the ABA compilation files from a folder of cloned source repositories (first argument, default `/tmp/ext`).
  - `data/`: school-level panels and intermediate outputs (admissions, employment outcomes, cost, per-school lifetime value of the JD from `roi.py`, NLJ pre-2010 estimates, LSAC percentile tables). `og_admissions_pre2011_README.md` and `lsac_percentiles_README.md` document the two hand-assembled sources.

## Sources

- ABA Standard 509 and employment disclosures, via the public compilations [nattydeacs/Law_School_Outcomes](https://github.com/nattydeacs/Law_School_Outcomes) (employment, classes 2010–2019), [MJV11/compare509](https://github.com/MJV11/compare509) (2020 onward) and [rhawrami/lawschooloverview](https://github.com/rhawrami/lawschooloverview) (509 admissions files 2011–2024).
- ABA-LSAC Official Guide school pages for fall 2001–2010, from the Internet Archive.
- NALP national employment counts; National Law Journal NLJ 250 tables (class of 2005, Go-To lists for 2006–08) from archived law.com and secondary reports.
- LSAC score-distribution tables.
- School groups use the U.S. News edition published in April 2010 ("2011 rankings").

See the post's Methodology section for definitions and caveats.
