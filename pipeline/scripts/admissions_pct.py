"""Percentile view of admissions: each school's LSAT 25/50/75 expressed as a percentile of that year's
national pool of entering students (split-normal mixture of all schools, as in lsat_waterfall.py).
Complete years only (2006, 2011-2025). Writes data/adm_school_pct.csv and data/adm_group_pct.csv,
and the between-school share on the percentile scale."""
import pandas as pd, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from math import erf, sqrt
B = os.path.join(os.path.dirname(__file__), '..', 'data')
L = pd.read_csv(f'{B}/admissions_long.csv')
Phi = np.vectorize(lambda z: 0.5 * (1 + erf(z / sqrt(2))))
xs = np.arange(119.5, 180.51, 0.05)
def cdf(x, m, sl, sh):
    x = np.asarray(x, float); return np.where(x < m, Phi((x - m) / sl), Phi((x - m) / sh))
def grp(r):
    if pd.isna(r): return 'Unranked'
    return 'Top 6' if r <= 6 else '7-14' if r <= 14 else '15-30' if r <= 30 else '31-50' if r <= 50 else '51-100'
out, gout = [], []
for y in sorted(L.year.unique()):
    g = L[L.year == y].dropna(subset=['lsat25', 'lsat50', 'lsat75', 'matric']); g = g[g.matric > 0]
    if len(g) < 150: continue
    cs = []
    for _, r in g.iterrows():
        sl = max((r.lsat50 - r.lsat25) / 0.6745, 0.75); sh = max((r.lsat75 - r.lsat50) / 0.6745, 0.75)
        c = cdf(xs, r.lsat50, sl, sh); cs.append((c - c[0]) / (c[-1] - c[0]))
    cs = np.array(cs); w = g.matric.values
    pool = (cs * w[:, None]).sum(0) / w.sum()          # national matriculant CDF
    pct = lambda s: 100 * np.interp(s, xs, pool)
    gg = g.assign(p25=pct(g.lsat25), p50=pct(g.lsat50), p75=pct(g.lsat75), group=g['rank'].map(grp))
    # between-school share on the percentile scale: per-school mean & variance of pool-percentile
    P = np.array([np.interp(xs, xs, pool)]) * 100
    dens = np.diff(cs, axis=1); mids = (P[0][1:] + P[0][:-1]) / 2
    m = (dens * mids).sum(1); v = (dens * (mids - m[:, None]) ** 2).sum(1)
    W = w / w.sum(); grand = (W * m).sum()
    between = (W * (m - grand) ** 2).sum(); within = (W * v).sum()
    gout.append({'year': y, 'between_share_pct_scale': between / (between + within)})
    out.append(gg[['school', 'short', 'rank', 'group', 'year', 'matric', 'lsat25', 'lsat50', 'lsat75', 'p25', 'p50', 'p75']])
S = pd.concat(out); S.to_csv(f'{B}/adm_school_pct.csv', index=False)
G = (S.assign(wp=S.p50 * S.matric).groupby(['year', 'group']).agg(wp=('wp', 'sum'), n=('matric', 'sum')).reset_index())
G['median_pct_wavg'] = G.wp / G.n; G['share_of_1L'] = 100 * G.n / G.groupby('year').n.transform('sum')
G = G.drop(columns='wp').merge(pd.DataFrame(gout), on='year')
G.to_csv(f'{B}/adm_group_pct.csv', index=False)
pd.set_option('display.width', 200)
print(G.pivot(index='year', columns='group', values='median_pct_wavg').round(1).to_string())
print(G.drop_duplicates('year')[['year', 'between_share_pct_scale']].round(3).to_string(index=False))
