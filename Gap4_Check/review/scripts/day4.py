import pandas as pd, numpy as np, re
R='/mnt/user-data/uploads/SkynovaX/Day4_Windows/results/'
r=pd.read_csv(R+'day4a_runs.csv')
ok=r[r.error.isna() & r.elec_kWh_total.notna()]
print('runs finished without error:', len(ok), 'unique names', ok.name.nunique())
b=ok[(ok.study=='b_products')&(ok.climate=='today')].copy()
print('b_products products:', sorted(b['product'].unique()))
# name pattern check
pat=re.compile(r'^d4a_(skynovax|slender_glass)_(\w+?)_today_(dual_tint|dual_clear|new_glass)__(\w+)$')
bad=[n for n in b.name if not pat.match(n)]
print('names not matching pattern:', bad)
base=b[b['product'].str.endswith('__none')].set_index(['tower','city','product'])['elec_kWh_total']
rows=[]
for _,x in b[~b['product'].str.endswith('__none')].iterrows():
    g,code=x['product'].split('__')
    bg='dual_tint' if g=='new_glass' else g
    bv=base.loc[(x.tower,x.city,bg+'__none')]
    rows.append(dict(tower=x.tower,city=x.city,base_glass=bg,code=code,saving=100*(1-x.elec_kWh_total/bv),DA300_3m=x.DA300_3m))
s=pd.DataFrame(rows)
summ=s.groupby(['base_glass','code']).agg(n=('saving','size'),med=('saving','median'),mn=('saving','min'),mx=('saving','max'),dark=('DA300_3m',lambda v:(v<50).sum())).reset_index()
print(summ.to_string())
pr=pd.read_csv(R+'day4a_product_ranking.csv')
m=summ.merge(pr,left_on=['base_glass','code'],right_on=['base_glass','code'])
m['d_med']=m.med-m.saving_pct_median; m['d_min']=m.mn-m.saving_pct_min; m['d_max']=m.mx-m.saving_pct_max; m['d_dark']=m.dark-m.too_dark_cases
print(m[['base_glass','code','d_med','d_min','d_max','d_dark']].to_string())
s.to_csv('/tmp/review/day4_my_savings.csv',index=False)
# I02: AC share of 12 base runs
bb=b[b['product']=='dual_tint__none'].copy()
for nm,bs in [('dual_tint',b[b['product']=='dual_tint__none']),('dual_clear',b[b['product']=='dual_clear__none']),('both',b[b['product'].str.endswith('__none')])]:
    sh=100*(bs.elec_kWh_Cooling+bs.elec_kWh_Fans+bs.elec_kWh_Pumps+bs.elec_kWh_Heating)/bs.elec_kWh_total
    print('I02',nm,len(bs),'median %.2f mean %.2f min %.2f max %.2f'%(sh.median(),sh.mean(),sh.min(),sh.max()))
    sh2=100*(bs.elec_kWh_Cooling+bs.elec_kWh_Fans+bs.elec_kWh_Pumps)/bs.elec_kWh_total
    print('   without heating median %.2f min %.2f max %.2f'%(sh2.median(),sh2.min(),sh2.max()))
    print(bs.groupby('tower').size().to_dict())
