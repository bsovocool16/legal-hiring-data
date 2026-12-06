import pandas as pd, numpy as np
a=pd.read_csv('school_year.csv'); r=a[a['rank'].notna()]
def win(df,lo,hi):
    w=df[df.class_year.between(lo,hi)]; return w.jobs_501plus.sum()/w.total_grads.sum()*100
rows=[]
for s,g in r.groupby('school'):
    m=g.iloc[0]
    t=win(g,2011,2012); n=win(g,2017,2019); b=win(g,2022,2024); e=win(g,2010,2010)
    rows.append(dict(school=s,short=m.short,rank=m['rank'],tier=m.tier,reach=m.reach,home_state=m.home_state,early_top_state_share=m.early_top_state_share,
       pct_2010=e,pct_trough_2011_12=t,pct_normal_2017_19=n,pct_boom_2022_24=b))
S=pd.DataFrame(rows)
S['trough_retention']=S.pct_trough_2011_12/S.pct_normal_2017_19
S['boom_gain']=S.pct_boom_2022_24/S.pct_normal_2017_19
S=S.round(3); S.to_csv('school_summary.csv',index=False)
# pooled group stats (counts weighted)
def grp(df):
    out={}
    for k,(lo,hi) in {'2010':(2010,2010),'trough 11-12':(2011,2012),'normal 17-19':(2017,2019),'boom 22-24':(2022,2024)}.items():
        out[k]=win(df,lo,hi)
    out['retention']=out['trough 11-12']/out['normal 17-19']; out['boom']=out['boom 22-24']/out['normal 17-19']; out['n']=df.school.nunique()
    return pd.Series(out)
print(r.groupby(['tier','reach']).apply(grp).round(2).to_string())
print(grp(a).round(2))
# median school-level retention, filter schools with normal >=3% to avoid noise
f=S[S.pct_normal_2017_19>=3]
print(f.groupby(['tier','reach']).trough_retention.agg(['median','count']).round(2))
print(f.groupby('reach').trough_retention.agg(['median','count']).round(2))
f2=f[f.tier!='T14']
print(f2.groupby('reach').trough_retention.agg(['median','count']).round(2))
import statsmodels.formula.api as smf
f2=f2.assign(logret=np.log(f2.trough_retention),regional=(f2.reach=='Regional').astype(int),lognorm=np.log(f2.pct_normal_2017_19))
print(smf.ols('logret ~ early_top_state_share + lognorm',data=f2).fit().summary().tables[1])
print(smf.ols('logret ~ early_top_state_share + rank',data=f2).fit().summary().tables[1])
print(np.corrcoef(f2.early_top_state_share,f2.logret))
