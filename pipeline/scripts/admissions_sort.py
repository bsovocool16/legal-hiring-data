"""Sorting-strength and SFFA analysis on data/admissions.csv. Writes data/adm_*.csv and prints a summary."""
import pandas as pd, numpy as np, os
B = os.path.join(os.path.dirname(__file__), '..', 'data')
p = pd.read_csv(f'{B}/admissions.csv')
p['band'] = pd.cut(p['rank'], [0, 14, 50, 100], labels=['T14', '15-50', '51-100']).astype(str)
p.loc[p['rank'].isna(), 'band'] = 'Unranked'
p['w'] = p.matric

def decomp(g, lo, mid, hi):
    g = g.dropna(subset=[lo, mid, hi, 'w'])
    g = g[g.w > 0]
    sd = (g[hi] - g[lo]) / 1.349          # normal approx within school
    w = g.w / g.w.sum()
    grand = (w * g[mid]).sum()
    between = (w * (g[mid] - grand) ** 2).sum()
    within = (w * sd ** 2).sum()
    return between / (between + within), np.sqrt(within), np.sqrt(between)

rows = []
for y, g in p.groupby('year'):
    r = {'year': y}
    r['lsat_between_share'], r['lsat_within_sd'], r['lsat_between_sd'] = decomp(g, 'lsat25', 'lsat50', 'lsat75')
    r['gpa_between_share'], r['gpa_within_sd'], r['gpa_between_sd'] = decomp(g, 'gpa25', 'gpa50', 'gpa75')
    rk = g.dropna(subset=['rank', 'lsat50'])
    r['spearman_rank_lsat'] = -rk['rank'].rank().corr(rk.lsat50.rank())
    r['spearman_rank_gpa'] = -rk['rank'].rank().corr(rk.gpa50.rank())
    # how many LSAT points separate rank 10 vs rank 50 vs rank 100 (log-rank slope)
    b = np.polyfit(np.log(rk['rank']), rk.lsat50, 1)[0]
    r['lsat_pts_per_log_rank'] = -b
    # IQR overlap: share of ranked school pairs i<j (by 2011 rank) where j's 75th >= i's 25th
    rk2 = rk.dropna(subset=['lsat25', 'lsat75']).sort_values('rank')
    a25, a75 = rk2.lsat25.values, rk2.lsat75.values
    ov = [(a75[j] >= a25[i]) for i in range(len(a25)) for j in range(i + 1, len(a25))]
    r['iqr_overlap_ranked_pairs'] = np.mean(ov)
    r['apps'] = g.apps.sum(); r['matric'] = g.matric.sum(); r['offers'] = g.offers.sum()
    rows.append(r)
s = pd.DataFrame(rows)
s.to_csv(f'{B}/adm_sort_by_year.csv', index=False)

def wavg(g, c):
    g = g.dropna(subset=[c, 'w']); return (g[c] * g.w).sum() / g.w.sum()
bands = []
for (y, bd), g in p.groupby(['year', 'band']):
    bands.append({'year': y, 'band': bd, 'schools': len(g), 'apps': g.apps.sum(), 'offers': g.offers.sum(), 'matric': g.matric.sum(),
                  'accept_rate': g.offers.sum() / g.apps.sum(), 'yield': g.matric.sum() / g.offers.sum(),
                  'lsat25': wavg(g, 'lsat25'), 'lsat50': wavg(g, 'lsat50'), 'lsat75': wavg(g, 'lsat75'),
                  'gpa50': wavg(g, 'gpa50'),
                  'pct_black': 100 * g.black.sum() / g.domestic1L.sum(), 'pct_hisp': 100 * g.hisp.sum() / g.domestic1L.sum(),
                  'pct_asian': 100 * g.asian.sum() / g.domestic1L.sum(), 'pct_white': 100 * g.white.sum() / g.domestic1L.sum(),
                  'pct_nonres': 100 * g.nonres.sum() / g.total1L.sum(), 'pct_unknown': 100 * g.unknown.sum() / g.total1L.sum(),
                  'total1L': g.total1L.sum()})
bd = pd.DataFrame(bands)
tot = bd.groupby('year').matric.transform('sum'); bd['share_of_matric'] = 100 * bd.matric / tot
bd.to_csv(f'{B}/adm_band_by_year.csv', index=False)

pd.set_option('display.width', 250)
print(s.round(3).to_string(index=False))
for c in ['lsat50', 'lsat25', 'accept_rate', 'yield', 'share_of_matric', 'pct_black', 'pct_hisp', 'pct_asian', 'pct_white', 'pct_nonres', 'pct_unknown']:
    print('\n', c); print(bd.pivot(index='year', columns='band', values=c).round(3).to_string())
