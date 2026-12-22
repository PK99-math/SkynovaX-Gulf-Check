import math
def tdp(T,RH,a=17.625,b=243.04):
    g=a*T/(b+T)+math.log(RH/100); return b*g/(a-g)
print('A01', [round(tdp(T,RH),3) for T,RH in [(38.5,41),(38.5,64),(41.6,41),(41.6,64)]])
print('A2 night gaps', [round(T-tdp(T,RH),3) for T,RH in [(30,84),(30,93),(35,84),(35,93)]])
def rhov(T,RH):
    es=6.1094*math.exp(17.625*T/(T+243.04)); e=RH/100*es*100; return e*0.018015/(8.314*(T+273.15))*1000
print('A02',[round(rhov(T,RH),3) for T,RH in [(38.5,41),(38.5,64),(41.6,41),(41.6,64)]], 'A3 40C64%',round(rhov(40,64),2))
p=415e-6*101325; print('A03', p*0.04401/(8.314*313.15)*1000, 'air',101325*0.028965/(8.314*313.15))
print('A04 doc02 consts', tdp(20,90,17.62,243.12))
print('A05', 80*3600/200, 80*3600/200*1.6, 4*3600/200)
# W01 doc02 radiative
print('W01 doc formula', 0.95*5.67e-8*(293**4-273**4))
# B1 SRI
def Ts(a,e,hc=12): return 309.07+(1066.07*a-31.98*e)/(6.78*e+hc)-(890.94*a*a+2153.86*a*e)/(6.78*e+hc)**2
Tb=Ts(0.95,0.9); Tw=Ts(0.2,0.9); print('Tblack',Tb,'Twhite',Tw)
def alpha_for(SRI,e=0.95):
    target=Tb-SRI/100*(Tb-Tw); lo,hi=0,1
    for _ in range(100):
        m=(lo+hi)/2
        if Ts(m,e)>target: hi=m
        else: lo=m
    return m
for S in (80,90): a=alpha_for(S); print('SRI',S,'alpha',round(a,4),'refl',round(1-a,4))
# B2 surface temps
sig=5.67e-8; Ta=314.75; Tsky=0.0552*Ta**1.5
def surf(a,e,I=1000,hc=12):
    T=Ta+30
    for _ in range(100):
        f=a*I-hc*(T-Ta)-e*sig*(T**4-Tsky**4); df=-hc-4*e*sig*T**3; T-=f/df
    return T-273.15
dark=surf(0.95,0.9); c90=surf(alpha_for(90),0.95); c80=surf(alpha_for(80),0.95)
print('B2 Tsky',Tsky,'dark',dark,'c90',c90,'c80',c80,'drop',dark-c80,dark-c90)
# C2 nights
phi=math.radians(26.2); tot=0; lens=[]
for n in range(104,334):
    dlt=math.radians(23.44*math.sin(math.radians(360/365*(284+n))))
    day=2/15*math.degrees(math.acos(-math.tan(phi)*math.tan(dlt))); lens.append(24-day)
print('C2 nights',len(lens),'total',sum(lens),'min',min(lens),'max',max(lens))
# C3
rate=98/2260000*3600; print('C1 rate',rate,'C3',rate*sum(lens))
# E3
print('E3', 2.1785/0.7108/12, 2*2.1785/0.7108/12)
# E5 share
print('E5 collector', 0.22/(0.5*9.15), 0.44/(0.5*9.15))
# G1
print('G1', 2.4/(2541.7*0.1)*1e4, 33333*2.4*365/1e6, 100000*2.4*365/1e6)
# H1/H2
lo=20.082+0.862+0.144; hi=30.122+1.724+0.185
print('H1',lo,hi,'CO2',lo*1e6*0.90224/1000+79.52, hi*1e6*0.90224/1000+79.52)
print('H2 share',lo/37441*100,hi/37441*100,'towers',374.41/hi,374.41/lo, 'CO2 share',19106/39e6*100, 28980/39e6*100)
print('README DAC share', 79.5/19106*100, 79.5/28980*100, 'BHD', 1.877126*0.376, 2.808547*0.376)
# B4 per m2 vs day3 per-m2
print('C05 rule with day3 per m2: ',200.8*0.9/23.2374, ' table used 200.8*0.9/11.2=',200.8*0.9/11.2, ' 200.8/11.2=',200.8/11.2)
# P01
print('P01 10mm',0.01*850*180/3600,'20mm',0.02*850*180/3600, 'thickness for 0.6/1.0 mm', 0.6*3600/(850*180)*1000, 1.0*3600/(850*180)*1000)
# C06 black baseline with our sun
print('C06 black baseline', (0.95-0.3543)*979.2, (0.95-0.2797)*979.2, (0.95-0.317)*979.2)
print('doc02 3.2 fog yield', 0.8*0.2e-3*2*2*3600, '*1.2=',0.8*0.2e-3*2*2*3600*1.2)
print('doc02 static', 0.0005*2*0.01*3600)
print('doc01 filler sum', 55+20+15+2+0.3, 55+20+15+3+0.5+5)
print('doc01 amort', 10/25, 12/20)
print('400ppm mbar', 400e-6*1013.25)
print('05 foam 500 panels x2m2', 500*2)
print('05 4000m3^(1/3) per floor', 80**(1/3))
print('05 Ca(OH)2->CaCO3 mass', 100.086/74.092, 44.01/100.086)
print('F2', 79515/250, 79515/40, 1e6/79515)
print('E2 ratio', rhov(40,64)/0.7108)
print('C6',41201.1*3.5,41201.1*4.5, 41201.1*3.5*0.90224, 41201.1/248e6*100)
print('C7', 41201105*2260/3.6e9/3)
print('D5', 98*10000*11.475/1e6, 11.25/3*230, 22.49/3*230)
print('D4', 0.6/0.901, 1.0/0.711, 0.6/2.415, 1/2.415)
print('B5', 10/25.64*12, 12/17.09*12, 17.09*20, 25.64*25)
