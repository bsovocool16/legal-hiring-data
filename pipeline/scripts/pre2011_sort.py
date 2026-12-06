"""Link fall 2001-2010 Official Guide data (admissions_pre2011_raw_matched.csv) to the 2011-2025 509 panel.
Writes data/admissions_long.csv (2004-2025, all schools available) and data/adm_pre2011_index.csv.
Pre-2011 coverage is partial except fall 2006, so changes are measured on matched schools."""
import pandas as pd, numpy as np, os
B = os.path.join(os.path.dirname(__file__), '..', 'data')
pre = pd.read_csv(f'{B}/admissions_pre2011_raw_matched.csv')
pre = pre[pre.year >= 2004]
pre.loc[pre.gpa25 < 1.5, 'gpa25'] = np.nan  # BYU 2004 misprint
num = ['apps', 'offers', 'matric', 'black', 'hisp', 'asian', 'white', 'total1L']
pct = ['lsat25', 'lsat50', 'lsat75', 'gpa25', 'gpa50', 'gpa75']
def coll(g):
    out = {c: g[c].sum(min_count=1) for c in num}
    w = g.matric.fillna(0)
    for c in pct:
        ok = g[c].notna() & (w > 0)
        out[c] = (g.loc[ok, c] * w[ok]).sum() / w[ok].sum() if ok.any() else np.nan
    out['source'] = g.source.iloc[0]
    return pd.Series(out)
pre = pre.groupby(['school', 'year']).apply(coll, include_groups=False).reset_index()
post = pd.read_csv(f'{B}/admissions.csv')
meta = post.drop_duplicates('school').set_index('school')[['short', 'rank']]
post['source'] = 'ABA 509 compilation'
L = pd.concat([pre, post[['school', 'year', 'source'] + num + pct]], ignore_index=True)
L = L.join(meta, on='school')
L['band'] = pd.cut(L['rank'], [0, 14, 50, 100], labels=['T14', '15-50', '51-100']).astype(str)
L.loc[L['rank'].isna(), 'band'] = 'Unranked'
L['lsat_mid'] = (L.lsat25 + L.lsat75) / 2
L['pct_black'] = 100 * L.black / L.total1L; L['pct_hisp'] = 100 * L.hisp / L.total1L
L.to_csv(f'{B}/admissions_long.csv', index=False)

def decomp(g, lo='lsat25', mid='lsat_mid', hi='lsat75'):
    g = g.dropna(subset=[lo, hi, 'matric']); g = g[g.matric > 0]
    sd = (g[hi] - g[lo]) / 1.349; w = g.matric / g.matric.sum(); grand = (w * g[mid]).sum()
    bt = (w * (g[mid] - grand) ** 2).sum(); wi = (w * sd ** 2).sum()
    return bt / (bt + wi)

rows = []
base = L[L.year == 2006].set_index('school')
for y in range(2004, 2026):
    cur = L[L.year == y].set_index('school')
    common = cur.index.intersection(base.index)
    c, b = cur.loc[common], base.loc[common]
    for bd in ['T14', '15-50', '51-100', 'Unranked', 'All']:
        m = (c.band == bd) if bd != 'All' else pd.Series(True, index=common)
        if m.sum() == 0: continue
        cc, bb = c[m], b[m]
        rows.append({'year': y, 'band': bd, 'n_schools': int(m.sum()),
                     'd_lsat25': (cc.lsat25 - bb.lsat25).mean(), 'd_lsat75': (cc.lsat75 - bb.lsat75).mean(),
                     'd_lsat50': (cc.lsat50 - bb.lsat50).mean(),
                     'apps_idx': 100 * cc.apps.sum() / bb.apps.sum(), 'matric_idx': 100 * cc.matric.sum() / bb.matric.sum(),
                     'accept': cc.offers.sum() / cc.apps.sum(), 'accept_2006': bb.offers.sum() / bb.apps.sum()})
    if len(common) >= 30:
        rows.append({'year': y, 'band': 'between_share', 'n_schools': len(common),
                     'between_y': decomp(c.reset_index()), 'between_2006': decomp(b.reset_index())})
ix = pd.DataFrame(rows)
ix.to_csv(f'{B}/adm_pre2011_index.csv', index=False)
pd.set_option('display.width', 250)
print(ix[ix.band != 'between_share'].pivot(index='year', columns='band', values=['n_schools', 'd_lsat25', 'd_lsat75', 'apps_idx', 'matric_idx']).round(1).to_string())
print(ix[ix.band != 'between_share'].pivot(index='year', columns='band', values='accept').round(3).to_string())
print(ix[ix.band == 'between_share'][['year', 'n_schools', 'between_y', 'between_2006']].round(3).to_string(index=False))
