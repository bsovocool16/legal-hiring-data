"""Estimated LSAT-band -> school-group flows. 509s give only 25/50/75 per school, so each school's matriculant
LSAT distribution is modelled as a split normal (sd below median = (p50-p25)/0.6745, above = (p75-p50)/0.6745),
truncated at 120/180, scaled to its matriculant count. Integer scores: band 170-174 = [169.5, 174.5).
Writes data/lsat_waterfall.csv (year x band x group: est. matriculants, % of band, % of group)."""
import pandas as pd, numpy as np, os
from math import erf, sqrt
B = os.path.join(os.path.dirname(__file__), '..', 'data')
L = pd.read_csv(f'{B}/admissions_long.csv')
YEARS = [2006, 2011, 2015, 2019, 2023, 2025]
BANDS = [(174.5, 181, '175-180'), (169.5, 174.5, '170-174'), (164.5, 169.5, '165-169'), (159.5, 164.5, '160-164'),
         (154.5, 159.5, '155-159'), (149.5, 154.5, '150-154'), (0, 149.5, '<150')]
def grp(r):
    if pd.isna(r): return 'Unranked'
    return 'Top 6' if r <= 6 else '7-14' if r <= 14 else '15-30' if r <= 30 else '31-50' if r <= 50 else '51-100'
Phi = np.vectorize(lambda z: 0.5 * (1 + erf(z / sqrt(2))))
def cdf(x, m, sl, sh):
    # split normal with weight 1/2 each side of the median
    x = np.asarray(x, float)
    return np.where(x < m, Phi((x - m) / sl), 0.5 + (Phi((x - m) / sh) - 0.5))
rows = []
for y in YEARS:
    g = L[(L.year == y)].dropna(subset=['lsat25', 'lsat50', 'lsat75', 'matric'])
    g = g[g.matric > 0]
    for _, r in g.iterrows():
        sl = max((r.lsat50 - r.lsat25) / 0.6745, 0.75); sh = max((r.lsat75 - r.lsat50) / 0.6745, 0.75)
        lo, hi = cdf(119.5, r.lsat50, sl, sh), cdf(180.5, r.lsat50, sl, sh)
        for a, b, name in BANDS:
            share = (cdf(min(b, 180.5), r.lsat50, sl, sh) - cdf(max(a, 119.5), r.lsat50, sl, sh)) / (hi - lo)
            rows.append({'year': y, 'band': name, 'group': grp(r['rank']), 'n': r.matric * share})
w = pd.DataFrame(rows).groupby(['year', 'band', 'group'], as_index=False).n.sum()
w['pct_of_band'] = 100 * w.n / w.groupby(['year', 'band']).n.transform('sum')
w['pct_of_group'] = 100 * w.n / w.groupby(['year', 'group']).n.transform('sum')
w.to_csv(f'{B}/lsat_waterfall.csv', index=False)
order = ['Top 6', '7-14', '15-30', '31-50', '51-100', 'Unranked']; border = [b[2] for b in BANDS]
pd.set_option('display.width', 250)
for y in YEARS:
    t = w[w.year == y].pivot(index='band', columns='group', values='pct_of_band').reindex(border)[order]
    t['est. students'] = w[w.year == y].groupby('band').n.sum().reindex(border).round(-1)
    print(f'\n== fall {y}: % of each LSAT band enrolling in each group (schools: {L[(L.year==y)&L.lsat50.notna()].shape[0]})')
    print(t.round(1).to_string())

# ---- Tranche version: band by rank within that year's matriculant pool (no LSAC table needed)
TR = [(0, 2, 'Top 2%'), (2, 5, '2-5%'), (5, 10, '5-10%'), (10, 25, '10-25%'), (25, 50, '25-50%'), (50, 100, 'Bottom 50%')]
xs = np.arange(119.5, 180.51, 0.05)
rows = []
for y in sorted(L.year.unique()):
    g = L[(L.year == y)].dropna(subset=['lsat25', 'lsat50', 'lsat75', 'matric']); g = g[g.matric > 0]
    if len(g) < 150: continue  # partial pre-2011 years
    C = []
    for _, r in g.iterrows():
        sl = max((r.lsat50 - r.lsat25) / 0.6745, 0.75); sh = max((r.lsat75 - r.lsat50) / 0.6745, 0.75)
        c = cdf(xs, r.lsat50, sl, sh); c = (c - c[0]) / (c[-1] - c[0]); C.append(r.matric * (1 - c))  # n above x
    C = np.array(C); above = C.sum(0); N = above[0]
    for a, b, name in TR:
        hi_x = np.interp(a / 100 * N, above[::-1], xs[::-1]) if a > 0 else 180.5
        lo_x = np.interp(b / 100 * N, above[::-1], xs[::-1]) if b < 100 else 119.5
        n_school = np.array([np.interp(lo_x, xs, c) - np.interp(hi_x, xs, c) for c in C])
        for (_, r), n in zip(g.iterrows(), n_school):
            rows.append({'year': y, 'tranche': name, 'lsat_from': round(lo_x + 0.5, 1), 'lsat_to': round(hi_x - 0.5, 1), 'group': grp(r['rank']), 'n': n})
t = pd.DataFrame(rows).groupby(['year', 'tranche', 'lsat_from', 'lsat_to', 'group'], as_index=False).n.sum()
t['pct_of_tranche'] = 100 * t.n / t.groupby(['year', 'tranche']).n.transform('sum')
t.to_csv(f'{B}/lsat_tranche_waterfall.csv', index=False)
torder = [x[2] for x in TR]
for y in [2006, 2011, 2015, 2019, 2023, 2025]:
    x = t[t.year == y].pivot_table(index=['tranche', 'lsat_from', 'lsat_to'], columns='group', values='pct_of_tranche', aggfunc='sum')[order]
    x = x.reset_index().set_index('tranche').reindex(torder)
    print(f'\n== fall {y}, tranches of all matriculants by LSAT'); print(x.round(0).to_string())
