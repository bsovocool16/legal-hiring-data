"""Full ABA outcome categories per school and class, 2010-2024 (same sources as build_aba.py).
Usage: python3 build_outcomes.py <ext_dir with law_school_outcomes/ and compare509/>"""
import pandas as pd, numpy as np, sys, os
EXT=sys.argv[1]; here=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(here,'canon.py')).read(); exec(src[:src.index("d=pd.read_csv")])  # loads name map M
os.chdir(os.path.join(here,'..','data'))
def g(r,*ks):
    for k in ks:
        if k in r and pd.notna(r[k]):
            try: return float(r[k])
            except: pass
    return 0.0
rows=[]
for f in range(2011,2022):
    cls=f-1
    if cls>=2020: continue
    x=pd.read_excel(f'{EXT}/law_school_outcomes/ABA_downloads/Employment Summary_{f}.xlsx')
    for _,r in x.iterrows():
        rows.append(dict(class_year=cls,school_raw=str(r['SchoolName']).strip().upper(),total_grads=g(r,'Total_GraduatesNumber'),
          bar_ftlt=g(r,'Employed_BarPassageRequiredFTLT'),bar_all=g(r,'Employed_BarPassageRequiredNumber'),
          jda_ftlt=g(r,'Employed_JDAdvantageFTLT'),jda_all=g(r,'Employed_JDAdvantageNumber'),
          other_job=g(r,'Employed_ProfessionPositionNumber')+g(r,'Employed_NonProfessionPositionNumber')+g(r,'Employed_UndeterminableNumber'),
          school_funded=g(r,'UniversityFunded_Number','Funded_TotTotalEmployed','Employed_LawSchoolNumber'),
          total_emp=g(r,'Total'),emp_ftlt=g(r,'Total_FTLT'),
          grad_school=g(r,'PursuingGraduateDegreeNumber'),unemp_seek=g(r,'UnEmployedSeekingNumber'),
          unemp_other=g(r,'UnEmployedNotSeekingNumber')+g(r,'UnEmployedStartDateDeferredNumber'),status_unknown=g(r,'EmploymentStatusUnknownNumber'),
          firm_1_25=g(r,'Solo')+g(r,'2-10')+g(r,'11-25'),firm_26_100=g(r,'26-50')+g(r,'51-100'),firm_101_500=g(r,'101-250')+g(r,'251-500'),firm_501=g(r,'501-PLUS'),
          firm_unk=g(r,'Unknown'),business=g(r,'BusinessIndustry'),government=g(r,'Government'),public_interest=g(r,'PublicInterest'),
          clerkship=g(r,'Clerkships_Federal')+g(r,'Clerkships_StateLocal')+g(r,'Clerkships_Other'),academia=g(r,'Academia','Education')))
c=pd.read_csv(f'{EXT}/compare509/web/public/data/aba_509_employment_all_schools.csv',low_memory=False)
for _,r in c.iterrows():
    rows.append(dict(class_year=int(r.cohort),school_raw=str(r.schoolname).strip().upper(),total_grads=g(r,'total_grads'),
      bar_ftlt=g(r,'bar_ftlt'),bar_all=g(r,'bar_emp'),jda_ftlt=g(r,'jda_ftlt'),jda_all=g(r,'jda_emp'),
      other_job=g(r,'prof_emp')+g(r,'nprof_emp')+g(r,'undet_emp'),school_funded=g(r,'funded_emp','lawfund_emp'),
      total_emp=g(r,'total_emp_type'),emp_ftlt=g(r,'total_ftlt'),grad_school=g(r,'gradsch_ft'),unemp_seek=g(r,'unemp_seek'),
      unemp_other=g(r,'unemp_ns')+g(r,'emp_def'),status_unknown=g(r,'emp_stat_unk'),
      firm_1_25=g(r,'solo_emp')+g(r,'sz_1_10_emp')+g(r,'sz_11_25_emp'),firm_26_100=g(r,'sz_26_50_emp')+g(r,'sz_51_100_emp'),
      firm_101_500=g(r,'sz_101_250_emp')+g(r,'sz_251_500_emp'),firm_501=g(r,'sz_501up_emp'),firm_unk=g(r,'sz_unk_emp'),
      business=g(r,'bsind_emp'),government=g(r,'gov_emp'),public_interest=g(r,'pub_emp'),
      clerkship=g(r,'fedclk_emp')+g(r,'locclk_emp')+g(r,'othclk_ftlt'),academia=g(r,'acad_emp')))
d=pd.DataFrame(rows); d['school']=d.school_raw.map(lambda s:M.get(s,s))
num=[c for c in d.columns if c not in ('class_year','school_raw','school')]
o=d.groupby(['school','class_year'],as_index=False)[num].sum()
y=pd.read_csv('school_year.csv')[['school','class_year','short','rank','tier','reach']]
o=o.merge(y,on=['school','class_year'],how='inner')
o['short_term_or_pt']=o.total_emp-o.emp_ftlt
o.to_csv('school_outcomes.csv',index=False)
print(o.groupby('class_year').size().to_dict())
chk=o.merge(pd.read_csv('school_year.csv')[['school','class_year','jobs_501plus']],on=['school','class_year'])
print('501 mismatch rows:',(abs(chk.firm_501-chk.jobs_501plus)>0.5).sum())
