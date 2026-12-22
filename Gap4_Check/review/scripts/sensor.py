import pandas as pd, numpy as np
f='/mnt/user-data/uploads/SkynovaX/SkynovaX-Adaptive-Facade/SkynovaX-Adaptive-Facade/software/SkynovaX_Baseline.csv'
d=pd.read_csv(f,parse_dates=['Timestamp'])
print('rows',len(d))
def dp(T,RH,a,b):
    g=np.log(RH/100)+a*T/(b+T); return b*g/(a-g)
d['dp']=dp(d['External Temperature'],d['External Humidity'],17.62,243.12)
d['dp00']=dp(d['External Temperature'],d['External Humidity'],17.625,243.04)
d['gap']=d['Internal Temperature']-d.dp
i=d.gap.idxmin(); print('min gap %.3f at %s'%(d.gap.min(),d.Timestamp[i]))
print('max |dp diff| constants', (d.dp-d.dp00).abs().max())
d['dT']=(d['Internal Temperature']-d['External Temperature']).abs()
al=d[d.dT>2]; print('alerts >2',len(al),'first',al.Timestamp.min(),'last',al.Timestamp.max(),'max dT %.2f'%d.dT.max(), ' >=2:',(d.dT>=2).sum())
print('max ext RH', d['External Humidity'].max(), 'at', d.Timestamp[d['External Humidity'].idxmax()])
print('ext T %.1f-%.1f RH %.1f-%.1f ; int T %.1f-%.1f RH %.1f-%.1f'%(d['External Temperature'].min(),d['External Temperature'].max(),d['External Humidity'].min(),d['External Humidity'].max(),d['Internal Temperature'].min(),d['Internal Temperature'].max(),d['Internal Humidity'].min(),d['Internal Humidity'].max()))
d['date']=d.Timestamp.dt.date
for k,g in d.groupby('date'): print(k,len(g),g.Timestamp.min(),g.Timestamp.max(),'median step s',g.Timestamp.diff().dt.total_seconds().median())
print('overall mean step', d.Timestamp.diff().dt.total_seconds()[d.Timestamp.diff().dt.total_seconds()<60].mean())
print('ACTIVE rows (gap<=0):',(d.gap<=0).sum())
# gap drop from 7.8 to 3.4 within 30 s?
w=d[(d.Timestamp>=d.Timestamp[i]-pd.Timedelta(seconds=90))&(d.Timestamp<=d.Timestamp[i]+pd.Timedelta(seconds=5))]
print(w[['Timestamp','External Temperature','External Humidity','Internal Temperature','gap']].to_string())
