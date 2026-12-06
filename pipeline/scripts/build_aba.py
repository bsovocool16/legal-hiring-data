import pandas as pd, numpy as np
import sys
EXT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ext'
out=[]
def g(r,k):
    try: return float(r[k])
    except: return np.nan
for f in range(2011,2022):
    cls=f-1
    if cls>=2020: continue
    x=pd.read_excel(f'{EXT}/law_school_outcomes/ABA_downloads/Employment Summary_{f}.xlsx')
    for _,r in x.iterrows():
        out.append(dict(class_year=cls,school_raw=str(r['SchoolName']).strip().upper(),
          total_grads=g(r,'Total_GraduatesNumber'),f501=g(r,'501-PLUS'),f501_ftlt=g(r,'501-FTLT'),
          f251=g(r,'251-500'),f251_ftlt=g(r,'251-500-FTLT'),f101=g(r,'101-250'),f101_ftlt=g(r,'101-250-FTLT'),
          total_emp=g(r,'Total'),state1=str(r['FirstLargestEmployment']).strip().title(),state1_n=g(r,'FirstLargestEmploymentNumber'),
          src='ABA via nattydeacs/law_school_outcomes'))
c=pd.read_csv(f'{EXT}/compare509/web/public/data/aba_509_employment_all_schools.csv',low_memory=False)
for _,r in c.iterrows():
    out.append(dict(class_year=int(r.cohort),school_raw=str(r.schoolname).strip().upper(),total_grads=g(r,'total_grads'),
      f501=g(r,'sz_501up_emp'),f501_ftlt=g(r,'sz_501up_ftlt'),f251=g(r,'sz_251_500_emp'),f251_ftlt=g(r,'sz_251_500_ftlt'),
      f101=g(r,'sz_101_250_emp'),f101_ftlt=g(r,'sz_101_250_ftlt'),total_emp=g(r,'total_emp_type'),
      state1=str(r.state_emp1).strip().title(),state1_n=g(r,'state_emp1_num'),src='ABA via MJV11/compare509'))
d=pd.DataFrame(out)
d.to_csv('aba_raw.csv',index=False)
print(d.groupby('class_year').size())
names=sorted(d.school_raw.unique()); print(len(names))
open('aba_names.txt','w').write('\n'.join(names))
