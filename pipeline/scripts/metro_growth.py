"""Does school BigLaw placement track legal-sector growth in the metro it feeds?
Metro legal employment: BLS QCEW, NAICS 5411 (legal services), private, annual averages.
Each school is matched to the nearest large legal market in its top employment state (the market it feeds)."""
import pandas as pd, numpy as np, sys, os, glob
import statsmodels.formula.api as smf
QCEW=sys.argv[1]  # dir with <year>.csv (QCEW 5411 annual)
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data'))
# market: (lat, lon, QCEW area codes tried in order)
MK={'New York':[(40.75,-73.99,'C3562')],'California':[(34.05,-118.25,'C3110|C3108'),(37.79,-122.40,'C4186'),(32.72,-117.16,'C4174'),(37.34,-121.89,'C4194')],
'Texas':[(29.76,-95.37,'C2642'),(32.78,-96.80,'C1910'),(30.27,-97.74,'C1242')],'Illinois':[(41.88,-87.63,'C1698')],'District Of Columbia':[(38.90,-77.04,'C4790')],
'Virginia':[(38.88,-77.10,'C4790'),(37.54,-77.44,'C4006')],'Maryland':[(39.29,-76.61,'C1258'),(38.98,-77.09,'C4790')],'Massachusetts':[(42.36,-71.06,'C1446')],
'Connecticut':[(41.76,-72.67,'C2554'),(41.05,-73.54,'C1486')],'New Jersey':[(40.74,-74.17,'C3562')],'Pennsylvania':[(39.95,-75.17,'C3798'),(40.44,-80.00,'C3830')],
'Georgia':[(33.75,-84.39,'C1206')],'Florida':[(30.44,-84.28,'C4522'),(25.77,-80.19,'C3310'),(27.95,-82.46,'C4530'),(28.54,-81.38,'C3674'),(30.33,-81.66,'C2726')],
'Ohio':[(41.50,-81.69,'C1746|C1741'),(39.96,-83.00,'C1814'),(39.10,-84.51,'C1714')],'Michigan':[(42.33,-83.05,'C1982')],'Minnesota':[(44.98,-93.27,'C3346')],
'Wisconsin':[(43.04,-87.91,'C3334')],'Indiana':[(39.77,-86.16,'C2690')],'Iowa':[(41.59,-93.62,'C1978')],'Missouri':[(38.63,-90.20,'C4118'),(39.10,-94.58,'C2814')],
'Kansas':[(38.98,-94.67,'C2814')],'Washington':[(47.61,-122.33,'C4266')],'Oregon':[(45.52,-122.68,'C3890')],'Colorado':[(39.74,-104.99,'C1974')],
'Arizona':[(33.45,-112.07,'C3806')],'Utah':[(40.76,-111.89,'C4162')],'Nevada':[(36.17,-115.14,'C2982')],'New Mexico':[(35.08,-106.65,'C1074')],
'Hawaii':[(21.31,-157.86,'C4652')],'Tennessee':[(35.96,-83.92,'C2894'),(36.16,-86.78,'C3498'),(35.15,-90.05,'C3282')],'North Carolina':[(35.23,-80.84,'C1674'),(35.78,-78.64,'C3958')],
'Louisiana':[(29.95,-90.07,'C3538')],'Alabama':[(33.52,-86.80,'C1382')],'Arkansas':[(34.75,-92.29,'C3078')],'Oklahoma':[(35.47,-97.52,'C3642'),(36.15,-95.99,'C4614')],
'Kentucky':[(38.25,-85.76,'C3114')],'Nebraska':[(41.26,-95.94,'C3654')],'West Virginia':[(38.35,-81.63,'C1662')]}
def miles(a,b):
    la1,lo1,la2,lo2=map(np.radians,(*a,*b)); h=np.sin((la2-la1)/2)**2+np.cos(la1)*np.cos(la2)*np.sin((lo2-lo1)/2)**2
    return 3959*2*np.arcsin(np.sqrt(h))
q=[]
for f in sorted(glob.glob(os.path.join(QCEW,'*.csv'))):
    d=pd.read_csv(f,dtype={'area_fips':str,'own_code':str,'industry_code':str})
    d=d[(d.industry_code=='5411')&(d.own_code=='5')&(d.area_fips.str.startswith('C')|d.area_fips.str.endswith('000'))]
    d=d[d.annual_avg_emplvl>0]; q.append(d[['area_fips','year','annual_avg_emplvl','total_annual_wages']])
q=pd.concat(q); q['year']=q.year.astype(int)
def series(codes):
    out=None
    for c in codes.split('|'):
        s=q[q.area_fips==c].set_index('year')
        out=s if out is None else out.combine_first(s)
    return out
s=pd.read_csv('school_summary.csv')
y=pd.read_csv('school_year.csv')
rows=[]
for r in s.itertuples():
    lat,lon,code=min(MK[r.home_state],key=lambda m:miles((r.lat,r.lon),m[:2])) if r.home_state in MK else (None,None,None)
    rows.append(code)
s['market_area']=rows
FIPS={'Alabama':'01','Arizona':'04','Arkansas':'05','California':'06','Colorado':'08','Connecticut':'09','District Of Columbia':'11','Florida':'12','Georgia':'13','Hawaii':'15','Illinois':'17','Indiana':'18','Iowa':'19','Kansas':'20','Kentucky':'21','Louisiana':'22','Maryland':'24','Massachusetts':'25','Michigan':'26','Minnesota':'27','Missouri':'29','Nebraska':'31','Nevada':'32','New Jersey':'34','New Mexico':'35','New York':'36','North Carolina':'37','Ohio':'39','Oklahoma':'40','Oregon':'41','Pennsylvania':'42','Tennessee':'47','Texas':'48','Utah':'49','Virginia':'51','Washington':'53','West Virginia':'54','Wisconsin':'55'}
W={'pk':(2007,2008),'tr':(2011,2012),'no':(2017,2019),'bm':(2022,2024)}
us=series('US000')
def wmean(ser,lo,hi):
    """mean over window years present in ser (both cols), with the matching US mean over the same years"""
    if ser is None or len(ser)==0: return (np.nan,)*4
    yrs=[y for y in range(lo,hi+1) if y in ser.index]
    if not yrs: return (np.nan,)*4
    return ser.loc[yrs,'annual_avg_emplvl'].mean(),ser.loc[yrs,'total_annual_wages'].mean(),us.loc[yrs,'annual_avg_emplvl'].mean(),us.loc[yrs,'total_annual_wages'].mean()
geo=[]
for i,r in s.iterrows():
    msa=series(r.market_area) if r.market_area else None
    st=series(FIPS[r.home_state]+'000') if r.home_state in FIPS else None
    use,lab=(msa,'metro') if msa is not None and all(any(y in msa.index for y in range(lo,hi+1)) for lo,hi in W.values()) else (st,'state')
    geo.append(lab)
    for k,(lo,hi) in W.items():
        e,w,ue,uw=wmean(use,lo,hi); s.loc[i,[f'emp_{k}',f'wage_{k}',f'us_emp_{k}',f'us_wage_{k}']]=[e,w,ue,uw]
s['labor_geo']=geo
def pooled(df,lo,hi):
    w=df[df.class_year.between(lo,hi)]; return 100*w.jobs_501plus.sum()/w.total_grads.sum()
# metro growth relative to the nation (log points)
for a,b,n in [('no','tr','rec'),('bm','no','boom'),('bm','tr','long'),('tr','pk','crash')]:
    s[f'g_emp_{n}']=np.log(s[f'emp_{a}']/s[f'emp_{b}'])-np.log(s[f'us_emp_{a}']/s[f'us_emp_{b}'])
    s[f'g_wage_{n}']=np.log(s[f'wage_{a}']/s[f'wage_{b}'])-np.log(s[f'us_wage_{a}']/s[f'us_wage_{b}'])
for a,b,n in [('pct_normal_2017_19','pct_trough_2011_12','rec'),('pct_boom_2022_24','pct_normal_2017_19','boom'),('pct_boom_2022_24','pct_trough_2011_12','long')]:
    ok=(s[a]>=1)&(s[b]>=1)
    s[f'g_share_{n}']=np.where(ok,np.log(s[a].clip(lower=1e-9)/s[b].clip(lower=1e-9)),np.nan)
s['logrank']=np.log(s['rank']); s['regional']=(s.reach=='Regional').astype(int)
s=s.replace([np.inf,-np.inf],np.nan)
print('missing market data:',s[s[['emp_pk','emp_tr','emp_no','emp_bm']].isna().any(axis=1)][['short','market_area']].values.tolist())
base=s[s.tier!='T14']
out=[]
for n,lab in [('rec','Recovery 2011-12 to 2017-19'),('boom','Boom 2017-19 to 2022-24'),('long','Trough to boom 2011-12 to 2022-24')]:
    for m in ['emp','wage']:
        d=base.dropna(subset=[f'g_share_{n}',f'g_{m}_{n}'])
        fit=smf.ols(f'g_share_{n} ~ g_{m}_{n} + logrank + regional',data=d).fit(cov_type='HC1')
        out.append(dict(window=lab,metro_measure='legal jobs' if m=='emp' else 'legal payroll',n=int(fit.nobs),
            coef=round(fit.params[f'g_{m}_{n}'],2),se=round(fit.bse[f'g_{m}_{n}'],2),p=round(fit.pvalues[f'g_{m}_{n}'],3),
            regional_coef=round(fit.params['regional'],2),regional_p=round(fit.pvalues['regional'],3),r2=round(fit.rsquared,2)))
        if m=='wage': s.loc[d.index,f'resid_{n}']=fit.resid.round(3)
R=pd.DataFrame(out); print(R.to_string())
keep=['school','short','rank','tier','reach','home_state','market_area','labor_geo']+[c for c in s.columns if c.startswith(('g_','resid_','emp_','wage_'))]
s[keep].round(4).to_csv('metro_growth.csv',index=False); R.to_csv('metro_regression.csv',index=False)
print(s.labor_geo.value_counts()); print(s[s.short.isin(['Arizona','Arizona State','Houston','SMU','Texas','Colorado','Denver','Utah','Washington','Georgia State','Alabama','Cincinnati','Florida State'])][['short','market_area','labor_geo','g_share_long','g_emp_long','g_wage_long','resid_long','g_share_boom','g_wage_boom','resid_boom']].round(2).to_string())
