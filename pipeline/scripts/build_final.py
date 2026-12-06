import pandas as pd, numpy as np
u=pd.read_csv('usnews2011.csv'); a=pd.read_csv('aba_panel.csv'); names=set(a.school)
def match(s):
    for c in s.split(';'):
        for v in (c, c+', UNIVERSITY OF'):
            if v in names: return v
    return None
u['school']=u.aba.map(match)
assert u.school.notna().all(), u[u.school.isna()]
assert u.school.is_unique
a=a.merge(u[['school','rank','short']],on='school',how='left')
a['short']=a.short.fillna(a.school.str.title())
def tier(r):
    if pd.isna(r): return 'Unranked / 100+'
    return 'T14' if r<=14 else 'Ranks 15-30' if r<=30 else 'Ranks 31-50' if r<=50 else 'Ranks 51-100'
a['tier']=a['rank'].map(tier)
a['pct_501']=100*a.f501/a.total_grads
a['pct_101plus']=100*(a.f501+a.f251+a.f101)/a.total_grads
a['top_state_share']=100*a.state1_n/a.total_emp
# regional classification from early-window (2010-2013) concentration
early=a[a.class_year.between(2010,2013)].groupby('school').agg(conc=('top_state_share','mean'),home=('state1',lambda s:s.mode().iat[0]))
def geo(c): return 'Regional' if c>=65 else ('National' if c<50 else 'Mixed')
early['reach']=early.conc.map(geo)
a=a.merge(early,on='school',how='left')
a=a[a.total_grads>0]
cols=['school','short','rank','tier','reach','home','conc','class_year','total_grads','f501','f251','f101','pct_501','pct_101plus','state1','top_state_share']
a=a[cols].rename(columns={'conc':'early_top_state_share','home':'home_state','f501':'jobs_501plus','f251':'jobs_251_500','f101':'jobs_101_250','state1':'top_state'})
a=a.round(2).sort_values(['class_year','rank','school'])
a.to_csv('school_year.csv',index=False)
t=a[a['rank'].notna()].drop_duplicates('school')
print(pd.crosstab(t.tier,t.reach))
print(t[t.tier!='T14'].sort_values('rank')[['rank','short','reach','home_state','early_top_state_share']].to_string())
