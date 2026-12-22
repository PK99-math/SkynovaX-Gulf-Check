"""R3: thin-wire heat balance, own code (bisection solver, own Churchill-Bernstein, own night flag from own sun).
Checks: dew-on-wire hours and mean night wire-minus-air for the 3 input sets (N and S facing), plus robustness cases
the script did not try: (i) calm-air natural convection only (Morgan 1975 correlation) when wind is low,
(ii) wire sees the whole sky hemisphere of the tilted plane, not 0.5 sky + 0.5 ground."""
import numpy as np, pandas as pd, pvlib, os, math
from common_review import *
d = read_epw_raw()
off = -0.5
zen, az, _ = noaa_sun(d['month'], d['day'], d['hour'].values + off)
night = zen > 90.833                                  # apparent sunset (refraction 0.833 deg) ~ pvlib apparent_zenith > 90
doy = pd.to_datetime(dict(year=2021, month=d['month'], day=d['day'])).dt.dayofyear.values
E0 = 1367 * (1 + 0.033 * np.cos(2 * np.pi * doy / 365))
Ta = d['temp_air'].values.astype(float); Td = d['temp_dew'].values.astype(float); IR = d['ir_h'].values.astype(float)
U = d['wspd'].values.astype(float)
def poa(tilt, sa):
    ca = aoi_cos(tilt, sa, zen, az); up = zen < 89
    am = pvlib.atmosphere.get_relative_airmass(np.where(up, zen, 89))
    sky = np.nan_to_num(pvlib.irradiance.perez(tilt, sa, d['dhi'].values, d['dni'].values, E0, zen, az, am, return_components=False))
    return np.clip(d['dni'].values * np.clip(ca, 0, None) * (zen < 90) + sky + d['ghi'].values * 0.2 * (1 - np.cos(np.radians(tilt))) / 2, 0, None)
def h_cb(V, D):
    k, nu, Pr = 0.0263, 1.6e-5, 0.71
    Re = V * D / nu
    Nu = 0.3 + 0.62 * np.sqrt(Re) * Pr ** (1/3) / (1 + (0.4 / Pr) ** (2/3)) ** 0.25 * (1 + (Re / 2.82e5) ** 0.625) ** 0.8
    return Nu * k / D
def h_free(D, dT=0.1, Tm=300.0):
    # Morgan (1975) horizontal cylinder, Ra 1e-10..1e-2: Nu = 0.675 Ra^0.058 ; air properties ~300 K
    g, nu, alpha_t, k = 9.81, 1.6e-5, 2.2e-5, 0.0263
    Ra = g * (1 / Tm) * dT * D ** 3 / (nu * alpha_t)
    return 0.675 * Ra ** 0.058 * k / D
def solve(qsw, Ein, eps, h):
    lo = Ta + 273.15 - 30; hi = Ta + 273.15 + 60
    TA = Ta + 273.15
    for _ in range(80):
        mid = (lo + hi) / 2
        f = qsw + Ein - eps * SIGMA * mid ** 4 - h * (mid - TA)
        lo = np.where(f > 0, mid, lo); hi = np.where(f > 0, hi, mid)
    return (lo + hi) / 2 - 273.15
cases = dict(bad=(45, 0.10, 0.3, 0.6, 0.9), likely=(40, 0.15, 0.75, 0.5, 0.6), good=(35, 0.25, 1.2, 0.4, 0.3))
rows = []
for name, (tilt, Dmm, wf, a, e) in cases.items():
    for f, sa in (('N', 0), ('S', 180)):
        D = Dmm / 1000; V = np.maximum(U * wf, 0.2); h = h_cb(V, D)
        P = poa(tilt, sa)
        for variant in ('as in script', 'calm: free convection only when wind*factor<0.5', 'wire sees full sky of plane (1+cos)/2'):
            hh = h.copy(); Ein = e * (0.5 * IR + 0.5 * SIGMA * (Ta + 273.15) ** 4)
            if variant.startswith('calm'):
                hh = np.where(U * wf < 0.5, h_free(D), h)
            if variant.startswith('wire sees'):
                Fs = (1 + math.cos(math.radians(tilt))) / 2
                Ein = e * (Fs * IR + (1 - Fs) * SIGMA * (Ta + 273.15) ** 4)
            Tw = solve(a * P / math.pi, Ein, e, hh)
            dew = Tw <= Td
            rows.append(dict(inputs=name, facing=f, variant=variant, h_median=round(float(np.median(hh)), 1), dew_on_wire_h=int(dew.sum()),
                             wire_minus_air_night_mean_C=round(float((Tw - Ta)[night].mean()), 3),
                             wire_minus_air_night_min_C=round(float((Tw - Ta)[night].min()), 3),
                             wire_minus_air_day_max_C=round(float((Tw - Ta)[~night].max()), 2)))
df = pd.DataFrame(rows); print(df.to_string(index=False))
print('air: min (T - Tdew) in file = %.2f C; hours with T - Tdew <= 0.3 C: %d; max RH %d %%; min RH %d %%; hours RH == 80: %d' %
      ((Ta - Td).min(), ((Ta - Td) <= 0.3).sum(), d['rh'].max(), d['rh'].min(), (d['rh'] == 80).sum()))
df.to_csv(os.path.join(os.path.dirname(__file__), '..', 'r3_wire_heat_balance.csv'), index=False)
