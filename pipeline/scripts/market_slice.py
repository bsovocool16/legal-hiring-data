"""Adds BigLaw job counts per year and home-market slice to school_summary.csv.
Home market = the school's own state. Rivals = every T-100 school located in that state, plus every other ABA school whose top employment state (2010-13)
is that state and that places at least half its employed grads there. Slice = school's 501+ jobs / all those schools' 501+ jobs.
small_n = fewer than 5 BigLaw (501+) jobs a year in 2017-19; retention for these is mostly noise."""
import pandas as pd, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data'))
s=pd.read_csv('school_summary.csv'); y=pd.read_csv('school_year.csv')
W={'2010_12':(2010,2012),'2017_19':(2017,2019),'2022_24':(2022,2024)}
early=y.drop_duplicates('school').set_index('school')[['home_state','early_top_state_share']]
for k,(lo,hi) in W.items():
    w=y[y.class_year.between(lo,hi)].groupby('school').jobs_501plus.sum()/(hi-lo+1)
    s[f'jobs_yr_{k}']=s.school.map(w).round(1)
    sl=[];nr=[]
    for r in s.itertuples():
        riv=set(early[(early.home_state==r.school_state)&(early.early_top_state_share>=50)&~early.index.isin(s.school)].index)|set(s[s.school_state==r.school_state].school)
        tot=w.reindex(list(riv)).fillna(0).sum()
        sl.append(round(100*w.get(r.school,0)/tot,1) if tot>0 else None); nr.append(len(riv))
    s[f'mkt_slice_{k}']=sl
s['mkt_schools']=nr
s['small_n']=s.jobs_yr_2017_19<5
s.to_csv('school_summary.csv',index=False)
print(s.small_n.sum(),'small-n schools')
print(s[s.reach=='Regional'].sort_values('rank')[['short','school_state','mkt_schools','jobs_yr_2017_19','mkt_slice_2010_12','mkt_slice_2017_19','mkt_slice_2022_24','small_n']].to_string())
