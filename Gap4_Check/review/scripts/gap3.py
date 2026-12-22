import pandas as pd, numpy as np
G='/mnt/user-data/uploads/SkynovaX/Gap3_Measured/results/'
c=pd.read_csv(G+'gap3_comparison.csv')
print('comparison rows',len(c), c['product'].value_counts().to_dict(), c.calibration.value_counts().to_dict())
h=c[c['product'].isin(['PR70X','PR40X'])]
print('H08: n',len(h),'within 0.5:',(h.delta_pct_points.abs()<=0.5).sum(), 'share',(h.delta_pct_points.abs()<=0.5).mean())
h2=h[~((h.tower=='slender_glass')&(h.route=='L')&(h.target==250))]
print('   without slender L250: n',len(h2),'within',(h2.delta_pct_points.abs()<=0.5).sum())
print('   all products within', (c.delta_pct_points.abs()<=0.5).sum(), 'of', len(c))
s=pd.read_csv(G+'gap3_summary.csv')
for route in ['L','H']:
    q=s[(s.route==route)&s['product'].isin(['PR70X','PR40X'])]
    print('route',route, q[['product','tower','target','saving_pct_matched_median']].round(3).to_string(index=False))
    print('  min %.3f max %.3f'%(q.saving_pct_matched_median.min(),q.saving_pct_matched_median.max()))
# recompute summary medians from comparison
rc=c.groupby(['product','tower','route','target']).saving_pct_matched.median().reset_index()
m=rc.merge(s,on=['product','tower','route','target'])
print('summary vs comparison median max diff',(m.saving_pct_matched-m.saving_pct_matched_median).abs().max(), len(m))
# recompute matched saving from runs
r=pd.read_csv(G+'gap3_runs.csv'); r=r[r.error.isna()]
print('gap3 runs',len(r), r.study.unique())
r['case']=r.study.str.replace('g3_','')
rep=r[r.case=='repro']; print('repro runs', rep[['name','city','product','elec_kWh_total']].to_string()); r=r[r.case!='repro']
base=r[r['product']=='dual_tint__none'].set_index(['tower','case','city']).elec_kWh_total
rows=[]
for _,x in r[r['product']!='dual_tint__none'].iterrows():
    rows.append(dict(tower=x.tower,case=x.case,city=x.city,product=x['product'],sv=100*(1-x.elec_kWh_total/base.loc[(x.tower,x.case,x.city)])))
rr=pd.DataFrame(rows); rr['route']=rr.case.str[0]; rr['target']=rr.case.str[1:].astype(int); rr['code']=rr['product'].str.split('__').str[1]
mm=rr.merge(c,left_on=['tower','route','target','city','code'],right_on=['tower','route','target','city','product'])
print('runs vs comparison saving max diff', (mm.sv-mm.saving_pct_matched).abs().max(), len(mm))
# H13 calibration
cal=pd.read_csv(G+'gap3_calibration.csv')
print('H13 EUI range %.1f-%.1f'%(cal.EUI_kWh_m2.min(),cal.EUI_kWh_m2.max()), 'matched', (cal.status=='matched').sum(), 'within5%',((cal.EUI_kWh_m2/cal.target-1).abs()<=0.05).sum())
print(cal[['tower','route','target','EUI_kWh_m2','status']].assign(dev=lambda d:100*(d.EUI_kWh_m2/d.target-1)).round(2).to_string())
# EUI from runs per case (median over cities of base)
b=r[r['product']=='dual_tint__none'].copy(); b['eui']=b.elec_kWh_total/b.floor_m2
print(b.groupby(['tower','case']).eui.agg(['min','median','max']).round(1))
# H14
ch=pd.read_csv(G+'gap3_checks.csv'); print(ch[['check','value']].to_string())
d=pd.read_csv('/mnt/user-data/uploads/SkynovaX/Day4_Windows/results/day4a_runs.csv')
for n in ['d4a_skynovax_bahrain_today_dual_tint__none','d4a_skynovax_bahrain_today_dual_tint__PR70X']:
    print(n, d[d.name==n].elec_kWh_total.values)
print([ (x, r[r.name.str.contains('off|repro|check',case=False)].name.tolist()[:5]) for x in [0]])
