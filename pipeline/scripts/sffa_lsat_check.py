"""Post-SFFA check: did schools with more black students before SFFA see their
LSAT 25th percentile (within-year pool percentile) or spread change more?
Run from the repo root: python pipeline/scripts/sffa_lsat_check.py"""
import numpy as np, pandas as pd
D = "pipeline/data/"
p = pd.read_csv(D + "adm_school_pct.csv"); a = pd.read_csv(D + "admissions.csv")
a["bl"] = a.black / a.total1L * 100
m = p.merge(a[["school", "year", "bl"]], on=["school", "year"], how="left")
RANKED = set(p.loc[p.group != "Unranked", "school"])
m["spread"] = m.p75 - m.p25

def window(y0, y1):
    A = m[m.year.isin(y0)].groupby("school")[["bl", "p25", "spread"]].mean()
    B = m[m.year.isin(y1)].groupby("school")[["bl", "p25", "spread"]].mean()
    return A.join(B, rsuffix="_b").dropna()

def slope(y, x):
    X = np.column_stack([np.ones(len(x)), x]); b = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ b; s2 = r @ r / (len(y) - 2)
    return b[1], np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1])

# Among all schools the first stage fails (high-black-share schools are mostly unranked,
# where black enrollment rose), so the ranked-school rows are the meaningful ones.
for y0, y1, tag in [([2022, 2023], [2024, 2025], "SFFA"), ([2020, 2021], [2022, 2023], "placebo")]:
    full = window(y0, y1)
    for sub, d in [("all", full), ("ranked", full[full.index.isin(RANKED)])]:
        for col in ["bl", "p25", "spread"]:
            b, se = slope((d[col + "_b"] - d[col]).values, d.bl.values)
            print(f"{tag} {sub} n={len(d)} change in {col} per pt of prior black share: {b:.3f} (se {se:.3f})")
        b, se = slope((d.p25_b - d.p25).values, (d.bl_b - d.bl).values)
        print(f"{tag} {sub} change in p25 per pt change in black share (correlational): {b:.3f} (se {se:.3f})")
