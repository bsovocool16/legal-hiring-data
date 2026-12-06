"""Cost of attendance and net price by school, 2011-2024 (ABA 509 compilation files, rhawrami mirror).
Sticker = full-time non-resident tuition + fees (what an out-of-state applicant pays; equals resident at privates).
Resident tuition kept separately. Living = 'living off campus' budget. 2018-2020 files report per-semester tuition (x2).
Fees: included in tuition through 2019, separate column from 2020.
Average grant ~ share of FT students with a grant x FT median grant (the 509 gives no mean); net = sticker - average grant.
Usage: python3 build_cost.py /tmp/ext  -> data/cost.csv"""
import pandas as pd, numpy as np, glob, os, sys
sys.path.insert(0, os.path.dirname(__file__))
EXT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ext'
AQ = f'{EXT}/rhawrami__lawschooloverview/data/annualquestionnaire'
B = os.path.join(os.path.dirname(__file__), '..', 'data')
src = open(os.path.join(os.path.dirname(__file__), 'build_admissions.py')).read()
ns = {'re': __import__('re'), 'os': os}
exec(src[src.index('src = open'):src.index('def num')].replace("os.path.join(os.path.dirname(__file__), 'canon.py')", repr(os.path.join(os.path.dirname(__file__), 'canon.py'))), ns)
canon = ns['canon']
def n(x):
    if pd.isna(x): return np.nan
    try: return float(str(x).replace('$', '').replace(',', '').replace('%', '').strip() or 'nan')
    except ValueError: return np.nan
def col(d, *names):
    for c in names:
        if c in d.columns: return d[c].map(n)
    return pd.Series(np.nan, index=d.index)
import re as _re
def fz(d, *keysets):
    norm = {c: _re.sub(r'\s+', '', str(c).lower()) for c in d.columns}
    for keys in keysets:
        for c, k in norm.items():
            if all(x in k for x in keys): return d[c].map(n)
    return pd.Series(np.nan, index=d.index)
T = []
for f in sorted(glob.glob(f'{AQ}/aq_Tuition*.xlsx')):
    y = int(f[-9:-5]); d = pd.read_excel(f)
    nc = [c for c in d.columns if 'school' in c.lower()][0]
    nr = col(d, 'Full-Time Non-Resident', 'Full Time Non resident Semester', 'FT_NonResident_Semester', 'Full Time Non resident')
    rs = col(d, 'Full-Time Resident', 'Full Time Resident Semester', 'FT_Resident_Semester', 'Full Time Resident')
    fee_nr = col(d, 'FTNRS Annual Fees', 'FTNRS_AnnualFees').fillna(0); fee_r = col(d, 'FTRS Annual Fees', 'FTRS_AnnualFees').fillna(0)
    mult = 2 if y in (2018, 2019, 2020) else 1
    T.append(pd.DataFrame({'school': d[nc].map(canon), 'year': y, 'tuition_nr': nr * mult + fee_nr, 'tuition_res': rs * mult + fee_r,
                           'living': col(d, 'Living Off Campus', 'Living_Off_Campus')}))
T = pd.concat(T)
G = []
for f in sorted(glob.glob(f'{AQ}/aq_Grants*.xlsx')):
    y = int(f[-9:-5]); d = pd.read_excel(f)
    nc = [c for c in d.columns if 'school' in c.lower()][0]
    G.append(pd.DataFrame({'school': d[nc].map(canon), 'year': y,
                           'pct_grant': fz(d, ['full-time', 'receiving', '%'], ['receivinggrantsft%'], ['ft', 'recieving', '%'], ['ft', 'receiving', '%']),
                           'median_grant': fz(d, ['full-time', 'median', 'grant'], ['full-time50th', 'grant'], ['ft50th', 'grant']),
                           'pct_full_or_more': col(d, '%Full-Time Full tuition', 'Full tuition FT %') + col(d, '%Full-Time More than full tuition', 'More than full tuition FT %')}))
G = pd.concat(G)
C = T.merge(G, on=['school', 'year'], how='left')
C = C[(C.tuition_nr > 1000)].groupby(['school', 'year'], as_index=False).mean(numeric_only=True)
C.loc[C.living <= 0, 'living'] = np.nan
C['public'] = C.tuition_res < 0.95 * C.tuition_nr
C['avg_grant'] = C.pct_grant / 100 * C.median_grant
# typical payer: residents at publics, everyone at privates
C['tuition_typ'] = np.where(C.public, C.tuition_res, C.tuition_nr)
C['net_tuition_typ'] = (C.tuition_typ - C.avg_grant).clip(lower=0)
C['net_coa_typ'] = C.net_tuition_typ + C.living
C['sticker_coa'] = C.tuition_nr + C.living
C['net_tuition'] = C.tuition_nr - C.avg_grant
C['net_coa'] = C.sticker_coa - C.avg_grant
meta = pd.read_csv(f'{B}/admissions.csv').drop_duplicates('school').set_index('school')[['short', 'rank']]
C = C.join(meta, on='school')
mat = pd.read_csv(f'{B}/admissions.csv')[['school', 'year', 'matric', 'lsat50']]
C = C.merge(mat, on=['school', 'year'], how='left')
C.to_csv(f'{B}/cost.csv', index=False)
print(C.groupby('year').agg(n=('school', 'size'), tu=('tuition_nr', 'median'), liv=('living', 'median'), g=('avg_grant', 'median')).round(0).to_string())
print(C[C.short.isin(['Harvard', 'Alabama', 'WashU', 'Florida'])][['short', 'year', 'tuition_nr', 'tuition_res', 'living', 'pct_grant', 'median_grant', 'net_coa']].query('year in [2011,2018,2024]').to_string())
