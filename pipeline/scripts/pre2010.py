"""Pre-crash (class 2005, 2007-08 peak) school-level BigLaw estimates in ABA 501+ terms.
Inputs: data/nlj_pre2010.csv (NLJ 250 shares: class-2005 charts for 100 schools; Go-To top-20 for 2006-08).
Calibration:
 1. NLJ 250 hires ~= ABA jobs at 251+ firms (NLJ/ABA-251+ ratio 0.93-1.11 by band over classes 2010-12, LST data).
    So 501+ share = NLJ share x the school's own 501+/(251+) mix from ABA 2010-13.
 2. Level: the class-2005 chart sums to 24% more 501+ jobs than NALP's national count (3,305 x 94.4% ranked-school share),
    so 2005 estimates are scaled by k to match NALP.
 3. Peak (classes 2007-08): actual NLJ Go-To counts for the 18 schools on both lists; for the rest, 2005 x the growth
    factor that makes the ranked total match NALP's 2007-08 average (4,969 x 94.4%)."""
import pandas as pd, numpy as np, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data'))
n=pd.read_csv('nlj_pre2010.csv'); y=pd.read_csv('school_year.csv'); s=pd.read_csv('school_summary.csv')
for c in ['pct_501_2005_est','pct_501_peak_est','peak_basis','drop_peak_to_trough']:
    if c in s: s=s.drop(columns=c)
e=y[y.class_year.between(2010,2013)].groupby('short').agg(j5=('jobs_501plus','sum'),j2=('jobs_251_500','sum'))
mix=(e.j5/(e.j5+e.j2))
g=y[y.class_year.between(2010,2011)].groupby('short').total_grads.mean()
RS=0.944; nat05=3305*RS; nat78=(4745+5193)/2*RS
p5=n[n.class_year==2005].set_index('short').pct_nlj250
raw05=p5*mix.reindex(p5.index)             # % of grads, uncalibrated
k=nat05/(raw05/100*g.reindex(raw05.index)).sum()
est05=raw05*k
gt=n[n.class_year.isin([2007,2008])].groupby('short').agg(h=('nlj250_hires','sum'),gr=('total_grads','sum'),c=('class_year','nunique'))
gt=gt[gt.c==2]; top78=100*gt.h/gt.gr*mix.reindex(gt.index)
rest=est05.drop(gt.index,errors='ignore')
jobs_top78=(top78/100*g.reindex(top78.index)).sum()
grow=(nat78-jobs_top78)/(rest/100*g.reindex(rest.index)).sum()
peak=pd.concat([top78,rest*grow])
s['pct_501_2005_est']=s.short.map(est05).round(2)
s['pct_501_peak_est']=s.short.map(peak).round(2)
s['peak_basis']=np.where(s.short.isin(gt.index),'NLJ Go-To 2007-08 actual',np.where(s.short.isin(rest.index),'NLJ class-2005 chart x growth','none'))
s['drop_peak_to_trough']=(100*(s.pct_trough_2011_12/s.pct_501_peak_est-1)).round(1)
s.to_csv('school_summary.csv',index=False)
print('k',round(k,3),'rest growth',round(grow,3),'top-18 growth',round((top78/est05.reindex(top78.index)).median(),3))
print(s[['short','rank','reach','pct_501_peak_est','pct_trough_2011_12','pct_normal_2017_19','drop_peak_to_trough','peak_basis']].sort_values('rank').to_string())
