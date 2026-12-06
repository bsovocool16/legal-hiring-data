"""Location-based reach classification (v2, Dec 2026).
Regional = (1) >=60% of employed grads in one state (2010-13 avg), (2) that state is the school's own state,
(3) school within 150 miles of a large legal market in that state, (4) not T14.
National = top-state share < 50% or T14. Everything else Mixed."""
import pandas as pd, numpy as np, os
os.chdir(os.path.join(os.path.dirname(__file__), '..', 'data'))
M = {  # large legal markets by state (BigLaw office presence)
'New York':[(40.75,-73.99)],'California':[(34.05,-118.25),(37.79,-122.40),(32.72,-117.16),(37.44,-122.14)],
'Texas':[(29.76,-95.37),(32.78,-96.80),(30.27,-97.74)],'Illinois':[(41.88,-87.63)],'District Of Columbia':[(38.90,-77.04)],
'Virginia':[(38.88,-77.10),(37.54,-77.44)],'Maryland':[(39.29,-76.61),(38.98,-77.09)],'Massachusetts':[(42.36,-71.06)],
'Connecticut':[(41.76,-72.67),(41.05,-73.54)],'New Jersey':[(40.74,-74.17)],'Pennsylvania':[(39.95,-75.17),(40.44,-80.00)],
'Georgia':[(33.75,-84.39)],'Florida':[(30.44,-84.28),(25.77,-80.19),(27.95,-82.46),(28.54,-81.38),(30.33,-81.66)],
'Ohio':[(41.50,-81.69),(39.96,-83.00),(39.10,-84.51)],'Michigan':[(42.33,-83.05)],'Minnesota':[(44.98,-93.27)],
'Wisconsin':[(43.04,-87.91)],'Indiana':[(39.77,-86.16)],'Iowa':[(41.59,-93.62)],'Missouri':[(38.63,-90.20),(39.10,-94.58)],
'Kansas':[(38.98,-94.67)],'Washington':[(47.61,-122.33)],'Oregon':[(45.52,-122.68)],'Colorado':[(39.74,-104.99)],
'Arizona':[(33.45,-112.07)],'Utah':[(40.76,-111.89)],'Nevada':[(36.17,-115.14)],'New Mexico':[(35.08,-106.65)],
'Hawaii':[(21.31,-157.86)],'Tennessee':[(35.96,-83.92),(36.16,-86.78),(35.15,-90.05)],'North Carolina':[(35.23,-80.84),(35.78,-78.64)],
'Louisiana':[(29.95,-90.07)],'Alabama':[(33.52,-86.80)],'Arkansas':[(34.75,-92.29)],'Oklahoma':[(35.47,-97.52),(36.15,-95.99)],
'Kentucky':[(38.25,-85.76)],'Nebraska':[(41.26,-95.94)],'West Virginia':[(38.35,-81.63)]}
def miles(a,b):
    la1,lo1,la2,lo2=map(np.radians,(*a,*b))
    h=np.sin((la2-la1)/2)**2+np.cos(la1)*np.cos(la2)*np.sin((lo2-lo1)/2)**2
    return 3959*2*np.arcsin(np.sqrt(h))
s=pd.read_csv('school_summary.csv'); loc=pd.read_csv('school_locations.csv')
s=s.merge(loc,on='short',how='left'); assert s.lat.notna().all(), s[s.lat.isna()].short.tolist()
s=s.rename(columns={'state':'school_state'})  # home_state = top employment state (kept name for the dashboard)
s['own_state_top']=s.home_state==s.school_state
s['miles_to_market']=[round(min(miles((r.lat,r.lon),m) for m in M[r.school_state])) for r in s.itertuples()]
def reach(r):
    if r['rank']<=14 or r.early_top_state_share<50: return 'National'
    if r.early_top_state_share>=60 and r.own_state_top and r.miles_to_market<=150: return 'Regional'
    return 'Mixed'
s['reach_v1']=s.reach; s['reach']=s.apply(reach,axis=1)
s['drawdown_vs_normal']=(100*(s.trough_retention-1)).round(1)
s.drop(columns='reach_v1').to_csv('school_summary.csv',index=False)
y=pd.read_csv('school_year.csv'); m=dict(zip(s.school,s.reach))
y['reach']=[m.get(a,r) if pd.notna(k) else r for a,r,k in zip(y.school,y.reach,y['rank'])]
y.to_csv('school_year.csv',index=False)
print(pd.crosstab(s.reach_v1,s.reach))
print(s[s.reach!=s.reach_v1][['short','rank','home_state','school_state','early_top_state_share','miles_to_market','reach_v1','reach']].to_string())
