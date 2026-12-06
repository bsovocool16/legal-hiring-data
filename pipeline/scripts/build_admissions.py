"""Build school x entering-class admissions panel (fall 2011-2025) from ABA 509 compilation files.

Sources (clone to EXT dir, default /tmp/ext):
  rhawrami/lawschooloverview  data/annualquestionnaire/*.xlsx  (2011-2024)
  MJV11/compare509            web/public/data/509_firstyearclass.csv, 509_diversity.csv (2022-2025)
Year = 509 reporting year = fall entering class (Yale/Harvard medians verified).
Output: data/admissions.csv
"""
import pandas as pd, glob, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
EXT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ext'
OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'admissions.csv')
AQ = f'{EXT}/rhawrami__lawschooloverview/data/annualquestionnaire'
CP = f'{EXT}/MJV11__compare509/web/public/data'

src = open(os.path.join(os.path.dirname(__file__), 'canon.py')).read()
M = eval(src[src.index('M={') + 2: src.index('\n}') + 2])
EXTRA = {'UNIVERSITY OF ILLINOIS CHICAGO': 'UNIVERSITY OF ILLINOIS CHICAGO SCHOOL OF LAW',
         'JOHN MARSHALL LAW SCHOOL': 'UNIVERSITY OF ILLINOIS CHICAGO SCHOOL OF LAW',
         'UNIVERSITY OF CALIFORNIA COLLEGE OF THE LAW, SAN FRANCISCO': 'CALIFORNIA-HASTINGS, UNIVERSITY OF',
         'INDIANA UNIVERSITY-BLOOMINGTON': 'INDIANA UNIVERSITY - BLOOMINGTON', 'INDIANA UNIVERSITY-INDIANAPOLIS': 'INDIANA UNIVERSITY - INDIANAPOLIS',
         'WESTERN MICHIGAN UNIVERSITY': 'THOMAS M. COOLEY LAW SCHOOL'}

def canon(s):
    s = re.sub(r'\s+', ' ', str(s).strip().upper())
    s = M.get(s, s)
    return EXTRA.get(s, s)

def num(x):
    if pd.isna(x): return None
    try:
        v = float(str(x).replace(',', '').replace('%', ''))
        return v
    except ValueError:
        return None

def pick(row, *names):
    for n in names:
        if n in row and num(row[n]) is not None:
            return num(row[n])
    return None

rows = []
def add(name, year, r, spec):
    if pd.isna(name) or not str(name).strip(): return
    d = {'school_raw': str(name).strip(), 'year': year}
    for k, names in spec.items():
        d[k] = pick(r, *names)
    rows.append(d)

# ---- admissions / LSAT / GPA
spec_old = {'apps': ['# Of Apps Total'], 'offers': ['# Of Offers Total'], 'matric': ['# Of Matriculants Total'],
            'lsat75': ['75th Percentile LSAT Total'], 'lsat50': ['50th Percentile LSAT Total'], 'lsat25': ['25th Percentile LSAT Total'],
            'gpa75': ['75th Percentile GPA Total'], 'gpa50': ['50th Percentile GPA Total'], 'gpa25': ['25th Percentile GPA Total']}
spec_new = {'apps': ['Applications', 'Completed Apps', 'CompletedApplications'], 'offers': ['Offers', 'Offer', 'OffersAdmission'],
            'matric': ['Enrollees', 'Enrollees from App pool', 'EnrolleesFromApplicantPool'],
            'lsat75': ['All75thPercentileLSAT', '75th percentile LSAT', '75th percentile LSAT ALL', 'ALL75LSAT'], 'lsat50': ['All50thPercentileLSAT', '50th percentile LSAT', '50th percentile LSAT ALL', 'All50LSAT'],
            'lsat25': ['All25thPercentileLSAT', '25th percentile LSAT', '25th percentile LSAT ALL', 'All25LSAT'],
            'gpa75': ['All75thPercentileUGPA', '75th percentile UGPA', '75th percentile UGPA ALL', 'All75GPA'], 'gpa50': ['All50thPercentileUGPA', '50th percentile UGPA', '50th percentile UGPA ALL', 'All50GPA'],
            'gpa25': ['All25thPercentileUGPA', '25th percentile UGPA', '25th percentile UGPA ALL', 'All25GPA']}
for f in sorted(glob.glob(f'{AQ}/aq_GPA_and_LSAT*.xlsx')):
    y = int(f[-9:-5]); d = pd.read_excel(f)
    for _, r in d.iterrows(): add(r['School Name'], y, r, spec_old)
for f in sorted(glob.glob(f'{AQ}/aq_First_Year_Class_*.xlsx')):
    y = int(f[-9:-5])
    if y >= 2022: continue  # use compare509 for 2022+
    d = pd.read_excel(f); nc = 'SchoolName' if 'SchoolName' in d else 'School List'
    for _, r in d.iterrows(): add(r[nc], y, r, spec_new)
d = pd.read_csv(f'{CP}/509_firstyearclass.csv')
for _, r in d.iterrows(): add(r['SchoolName'], int(r['SchoolYear']), r, spec_new)
adm = pd.DataFrame(rows)

# ---- 1L race/ethnicity
RACE = {'black': ['#Black or African American FY', 'Black or African American 1L Total', 'BlackJD1Total'],
        'hisp': ['#Hispanics of any race FY', 'Hispanic1LTotal', 'OtherHispJD1Total', 'HispJD1Total'],
        'nonres': ['#Nonresident Alien FY', 'NonRes Alien 1L Total', 'NRJD1Total'],
        'unknown': ['#Race and Ethnicity Unknown FY', 'Race Unk 1L Total', 'UnknownRaceJD1Total', 'UnknownJD1Total'],
        'asian': ['#Asian FY', 'Asian1LTotal', 'AsianJD1Total'],
        'white': ['#White FY', 'White 1L Total', 'WhiteJD1Total'],
        'minority': ['#Total Minority FY', 'Minority 1L Total', 'SubTotalJD1Total'],
        'total1L': ['#Total FY', 'Total 1L Total', 'Total1LTotal', 'TotalJD1Total']}
rows = []
for f in sorted(glob.glob(f'{AQ}/aq_J*Enrollment*Ethnicity*.xlsx')):
    y = int(f[-9:-5])
    if y >= 2022: continue
    d = pd.read_excel(f); nc = [c for c in ['School Name', 'SchoolName', 'School List'] if c in d][0]
    for _, r in d.iterrows(): add(r[nc], y, r, RACE)
d = pd.read_csv(f'{CP}/509_diversity.csv')
for _, r in d.iterrows(): add(r['SchoolName'] if pd.notna(r['SchoolName']) else r['School List'], int(r['SchoolYear']), r, RACE)
race = pd.DataFrame(rows)

for t in (adm, race): t['school'] = t.school_raw.map(canon)
# merged entities: sum counts, matriculant-weighted average of percentiles
def collapse(g):
    out = {}
    w = g['matric'].fillna(0) if 'matric' in g else None
    for c in g.columns:
        if c in ('school_raw', 'school', 'year'): continue
        if c.startswith(('lsat', 'gpa')):
            ok = g[c].notna() & (w > 0)
            out[c] = (g.loc[ok, c] * w[ok]).sum() / w[ok].sum() if ok.any() else g[c].mean()
        else:
            out[c] = g[c].sum(min_count=1)
    return pd.Series(out)
adm = adm.groupby(['school', 'year']).apply(collapse, include_groups=False).reset_index()
race = race.groupby(['school', 'year']).apply(collapse, include_groups=False).reset_index()
p = adm.merge(race, on=['school', 'year'], how='left')
p = p[(p.apps.notna() | p.lsat50.notna()) & ~p.school.str.contains('Z-SAMPLE')]
# LSAT 0 / GPA 0 = not reported
for c in ['lsat25', 'lsat50', 'lsat75', 'gpa25', 'gpa50', 'gpa75']:
    p.loc[p[c] <= 0, c] = None

base = os.path.join(os.path.dirname(__file__), '..', 'data')
summ = pd.read_csv(f'{base}/school_summary.csv')[['school', 'short', 'rank', 'tier', 'reach', 'home_state']]
p = p.merge(summ, on='school', how='left')
p['accept_rate'] = p.offers / p.apps
p['yield'] = p.matric / p.offers
# ABA dropped the 'nonresident alien' category from fall 2024; international students are now in race
# categories (shows up as an Asian jump). Comparable denominator: domestic (total - nonres) pre-2024, total from 2024.
p['domestic1L'] = p.total1L - p.nonres.where(p.year < 2024, 0).fillna(0)
for c in ['black', 'hisp', 'asian', 'white', 'minority']:
    p[f'pct_{c}'] = 100 * p[c] / p.domestic1L
p = p.sort_values(['year', 'lsat50'], ascending=[True, False])
p.to_csv(OUT, index=False)
print(p.groupby('year').agg(n=('school', 'size'), ranked=('rank', 'count'), lsat=('lsat50', 'count'), race=('total1L', 'count'),
                            apps=('apps', 'sum'), matric=('matric', 'sum')).to_string())
print('unmatched ranked:', set(summ.school) - set(p.school))
