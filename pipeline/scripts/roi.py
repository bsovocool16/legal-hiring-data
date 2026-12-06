"""Per-school ROI of a JD, three ways (Dec 2026).

  A. sticker    : full sticker tuition (resident at publics), federal loan rates
  B. net_fed    : tuition net of the school's average grant, federal loan rates
  C. net_market : net of grant, financed at a risk-priced private rate the market would
                  charge students at that school (no federal credit subsidy)

ROI = NPV at matriculation of the after-tax lifetime earnings premium of the JD over the
same person's BA-only path, minus the PV of what school costs (loan repayments + forgone
earnings during school, less living costs the person would have paid anyway).

Inputs: data/school_outcomes.csv (ABA, classes 2022-24 pooled), data/cost.csv (ABA 509,
latest year per school, 2022-24), data/adm_school_pct.csv (LSAT median percentile),
NALP Class of 2024 National Summary Report medians (hard-coded below).
Output: data/roi.csv
"""
import pandas as pd, numpy as np, os
B = os.path.join(os.path.dirname(__file__), '..', 'data')

# ---- assumptions (all nominal; edit here) -------------------------------------------
INFL = 0.025            # inflation
DISC = 0.065            # personal discount rate (4% real)
TAX = 0.30              # marginal tax on the earnings premium (fed + state + payroll, rough)
CAREER = 35             # working years after graduation
JD_GROWTH = 0.035 + INFL    # lawyer earnings growth for first 20 yrs (real 3.5%), then INFL
BA_GROWTH = 0.020 + INFL    # BA-only growth, first 20 yrs, then INFL
BA_START = (60000, 85000)   # BA-only salary at age ~25, bottom vs top LSAT percentile school
FED_RATE = 0.085        # blend of Grad Unsub (8.07%) and Grad PLUS (9.07%) for 2026-27
FUND = 0.060            # private lender cost of funds + servicing (prime borrower floor)
LGD = 0.50              # loss given default (private loans hard to discharge)
TERM = 10               # repayment years
TUIT_ESC = 0.03         # tuition escalation across the 3 years

# NALP Class of 2024 full-time long-term medians, mapped to ABA employer buckets
NALP = {'firm_1_25': (5327 * 80000 + 2363 * 90000) / 7690,
        'firm_26_100': (1643 * 100000 + 1332 * 110000) / 2975,
        'firm_101_500': (1411 * 140000 + 1381 * 185000) / 2792,
        'firm_501': 225000, 'firm_unk': 90000, 'business': 100000, 'government': 79900,
        'public_interest': 72000, 'clerkship': 70000, 'academia': 65000}
CATS = list(NALP)

def ann(r, n=TERM):
    return (1 - (1 + r) ** -n) / r

# ---- outcomes ------------------------------------------------------------------------
o = pd.read_csv(f'{B}/school_outcomes.csv')
o = o[o.class_year.between(2022, 2024)].groupby('school').sum(numeric_only=True)
o['good'] = ((o.bar_ftlt + o.jda_ftlt - o.school_funded.clip(upper=o.bar_ftlt + o.jda_ftlt)) / o.total_grads).clip(0, 1)
emp_k = o[CATS].clip(lower=0)
share = emp_k.div(emp_k.sum(axis=1), axis=0)            # mix of employed grads
# clerks: 1 year at clerk pay, then the school's non-clerk mix
nonclerk = [c for c in CATS if c != 'clerkship']
nc_share = share[nonclerk].div(share[nonclerk].sum(axis=1), axis=0)
nc_start = (nc_share * pd.Series({c: NALP[c] for c in nonclerk})).sum(axis=1)
o['start_nonclerk'] = nc_start
o['clerk_share'] = share.clerkship
o['biglaw_share'] = o.firm_501 / o.total_grads
o['grads_3yr'] = o.total_grads

# ---- LSAT percentile -> BA counterfactual --------------------------------------------
p = pd.read_csv(f'{B}/adm_school_pct.csv')
p = p[p.year.between(2019, 2021)].groupby('school').p50.mean()   # entering classes that graduate 2022-24
o['lsat_pct'] = p.reindex(o.index)
o['ba_start'] = BA_START[0] + (BA_START[1] - BA_START[0]) * (o.lsat_pct.fillna(p.median()) / 100)

# ---- cost ----------------------------------------------------------------------------
c = pd.read_csv(f'{B}/cost.csv')
c = c[c.year.between(2022, 2024)].sort_values('year').groupby('school').last()
adj = (1 + 0.04) ** (2024 - c.year)        # bring older years to 2024 dollars
for k in ['tuition_typ', 'avg_grant', 'living']:
    c[k] = c[k] * adj
c['living'] = c.living.fillna(c.living.median())
df = o.drop(columns=['rank']).join(c[['tuition_typ', 'avg_grant', 'living', 'public', 'pct_grant', 'year']], how='inner')
df = df.rename(columns={'year': 'cost_year'})
meta = pd.read_csv(f'{B}/school_outcomes.csv').drop_duplicates('school', keep='last').set_index('school')[['short', 'rank', 'tier']]
df = df.join(meta)

# ---- earnings premium ----------------------------------------------------------------
def path(start, g, years, flat_after=20):
    t = np.arange(years)
    return start * np.where(t < flat_after, (1 + g) ** t, (1 + g) ** flat_after * (1 + INFL) ** (t - flat_after))

def pv_from_grad(stream):   # PV at graduation, discounted at DISC, payments end of year
    return (stream / (1 + DISC) ** np.arange(1, len(stream) + 1)).sum()

POV = 23475 * 1.5       # 150% of 2025 poverty line, single (IBR discretionary-income floor)
IDR_SHARE, IDR_YEARS = 0.10, 20

def pv_mat(stream, start_year):   # PV at matriculation of a stream whose first payment is end of year start_year+1
    return (stream / (1 + DISC) ** np.arange(start_year + 1, start_year + 1 + len(stream))).sum()

DEBUG = None
rows = []
for s, r in df.iterrows():
    ba0 = r.ba_start * (1 + BA_GROWTH) ** 3
    ba = path(ba0, BA_GROWTH, CAREER)
    # outcome groups: (weight, earnings path)
    groups = []
    for k in CATS:
        w = r.good * share.loc[s, k]
        if w <= 0: continue
        if k == 'clerkship':
            e = np.r_[NALP['clerkship'], path(r.start_nonclerk * (1 + JD_GROWTH), JD_GROWTH, CAREER - 1)]
        else:
            e = path(NALP[k], JD_GROWTH, CAREER)
        groups.append((w, e, k))
    groups.append((1 - r.good, ba.copy(), 'no_jd_job'))      # no FT/LT JD job: earns BA path, no premium
    W = np.array([g[0] for g in groups]); W = W / W.sum()
    prem = [((e - ba) * (1 - TAX)) for _, e, _ in groups]
    prem_pv = np.array([pv_mat(p, 3) for p in prem])
    fg = np.array([r.ba_start * (1 + BA_GROWTH) ** t for t in range(3)]) * (1 - TAX)
    forgone = (fg / (1 + DISC) ** np.arange(1, 4)).sum()
    living = np.array([r.living * (1 + INFL) ** t for t in range(3)])
    living_pv = (living / (1 + DISC) ** np.arange(1, 4)).sum()
    out = dict(school=s, prem_pv=(W * prem_pv).sum(), forgone_pv=forgone,
               start_good=sum(w * e[0] for w, e, k in groups[:-1]) / max(r.good, 1e-9))
    for name, grant in [('sticker', 0.0), ('net', r.avg_grant)]:
        tu = np.array([max(r.tuition_typ - grant, 0) * (1 + TUIT_ESC) ** t for t in range(3)])
        borrow = tu + living
        out[f'debt_{name}'] = borrow.sum()
        bal = lambda rate: sum(b * (1 + rate) ** (3 - t - 0.5) for t, b in enumerate(borrow))
        # federal: each group picks the cheaper of 10-yr standard or IBR (10% over 150% poverty, forgiven yr 20)
        b_f = bal(FED_RATE); std = np.full(TERM, b_f / ann(FED_RATE))
        std_pv = pv_mat(std, 3)
        cost_f, idr_users = [], 0.0
        for (w, e, k), wn in zip(groups, W):
            pay, b = [], b_f
            for t in range(IDR_YEARS):
                p = min(max(IDR_SHARE * (e[t] - POV * (1 + INFL) ** t), 0), b * (1 + FED_RATE))
                b = b * (1 + FED_RATE) - p; pay.append(p)
                if b <= 0: break
            if b > 0:   # forgiven balance is taxable again from 2026 (ARPA exclusion expired)
                pay[-1] += TAX * b
            idr_pv = pv_mat(np.array(pay), 3)
            if s == DEBUG: print(k, round(wn, 3), 'std', round(std_pv), 'idr', round(idr_pv), 'left', round(max(b, 0)))
            cost_f.append(min(std_pv, idr_pv)); idr_users += wn * (idr_pv < std_pv)
        cost_f = np.array(cost_f)
        out[f'roi_{name}_fed'] = (W * (prem_pv - cost_f)).sum() - forgone + living_pv
        out[f'roi_{name}_fed_noidr'] = (W * prem_pv).sum() - std_pv - forgone + living_pv
        if name == 'net':
            out['idr_share'] = idr_users
            out['idr_benefit'] = std_pv - (W * cost_f).sum()
            # private market: lender prices school risk. PD 40% if no JD job; else rises with debt/income
            pds = []
            for (w, e, k) in groups:
                pds.append(0.40 if k == 'no_jd_job' else np.clip(0.02 + 0.06 * max(bal(FUND) / e[0] - 1.0, 0), 0, 0.5))
            pd_all = (W * np.array(pds)).sum()
            target = (1 - pd_all * LGD) * ann(FUND)
            lo, hi = FUND, 0.60
            for _ in range(60):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if ann(mid) > target else (lo, mid)
            mkt = (lo + hi) / 2
            b_m = bal(mkt); pay_m = b_m / ann(mkt)
            # borrower's expected cost: scheduled payments less expected default relief
            cost_m = (1 - pd_all * LGD) * pv_mat(np.full(TERM, pay_m), 3)
            out.update(pd=pd_all, mkt_rate=mkt, pay_net_fed=std[0], pay_net_mkt=pay_m,
                       roi_net_mkt=(W * prem_pv).sum() - cost_m - forgone + living_pv)
    rows.append(out)
R = df.join(pd.DataFrame(rows).set_index('school'))
R['fed_subsidy'] = R.roi_net_fed - R.roi_net_mkt
R['sticker_coa_yr'] = R.tuition_typ + R.living
R['net_tuition_yr'] = (R.tuition_typ - R.avg_grant).clip(lower=0)
keep = ['short', 'rank', 'tier', 'public', 'cost_year', 'grads_3yr', 'good', 'biglaw_share', 'clerk_share', 'lsat_pct',
        'start_good', 'ba_start', 'tuition_typ', 'avg_grant', 'net_tuition_yr', 'living', 'debt_sticker', 'debt_net',
        'pd', 'mkt_rate', 'idr_share', 'idr_benefit', 'pay_net_fed', 'pay_net_mkt', 'prem_pv', 'forgone_pv', 'roi_net_fed_noidr',
        'roi_sticker_fed', 'roi_net_fed', 'roi_net_mkt', 'fed_subsidy']
R = R[keep].sort_values('roi_net_mkt', ascending=False)
R.to_csv(f'{B}/roi.csv')
pd.set_option('display.width', 250)
show = R.copy()
for k in ['idr_benefit', 'start_good', 'ba_start', 'debt_net', 'prem_pv', 'roi_sticker_fed', 'roi_net_fed', 'roi_net_mkt', 'fed_subsidy']:
    show[k] = (show[k] / 1000).round(0)
cols = ['short', 'rank', 'good', 'biglaw_share', 'start_good', 'debt_net', 'mkt_rate', 'idr_share', 'prem_pv', 'roi_sticker_fed', 'roi_net_fed', 'roi_net_mkt', 'fed_subsidy']
print(show[cols].round(3).head(25).to_string())
print(show[cols].round(3).tail(25).to_string())
print(show[['short','idr_share','idr_benefit','roi_net_fed','roi_net_mkt']].sort_values('idr_benefit').tail(15).to_string())
print(len(R), 'schools;', (R.roi_net_fed < 0).sum(), 'negative net/fed;', (R.roi_net_mkt < 0).sum(), 'negative net/mkt;', R.mkt_rate.isna().sum(), 'unfinanceable')
