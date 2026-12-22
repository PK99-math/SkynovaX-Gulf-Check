"""R1: is 'sun at pvlib label + 30 min' right?  Separate route: own EPW reader, own NOAA sun position.
Test A: for each day, GHI-weighted mean time vs solar noon (should be ~0 if each value is placed at its mid-hour).
Test B: own isotropic transposition on the 4 walls vs Part 0 (Part 0 is isotropic) for three timings.
Test C: Perez (pvlib's perez function only) fed with OUR sun positions -> per-wall diffs vs Part 0 (run 2 values)."""
import numpy as np, pandas as pd, csv, os, pvlib
from common_review import *
d = read_epw_raw()
P0 = {r['facade']: float(r['annual_mean_kWh_m2_day']) for r in csv.DictReader(open(os.path.join(ROOT, 'Day3_Part0/results/part0_vertical_sun.csv')))}
out = []
for name, shift in (('file hour - 0.5 (= pvlib label + 30 min, run 2)', -0.5), ('file hour - 1.5 (= pvlib label - 30 min, run 1)', -1.5), ('file hour + 0.0 (end of hour)', 0.0)):
    h = d['hour'].values + shift
    zen, az, noon = noaa_sun(d['month'], d['day'], h)
    # Test A
    g = d['ghi'].values.astype(float)
    df = pd.DataFrame(dict(m=d['month'], dd=d['day'], h=h, g=g, noon=noon))
    cen = df[df.g > 0].groupby(['m', 'dd']).apply(lambda x: (x.h * x.g).sum() / x.g.sum() - x.noon.iloc[0], include_groups=False)
    # Test B isotropic
    res = {}
    for model in ('isotropic', 'perez'):
        vals = {}
        for f, sa in {'N': 0, 'E': 90, 'S': 180, 'W': 270}.items():
            ca = np.clip(aoi_cos(90, sa, zen, az), 0, None)
            up = zen < 90
            beam = np.where(up, d['dni'].values * ca, 0)
            if model == 'isotropic':
                sky = d['dhi'].values * 0.5
            else:
                doy = pd.to_datetime(dict(year=2021, month=d['month'], day=d['day'])).dt.dayofyear.values
                dni_extra = 1367.7 * (1 + 0.033 * np.cos(2 * np.pi * doy / 365))   # own (Spencer-simplified) - small effect
                am = pvlib.atmosphere.get_relative_airmass(np.where(up, zen, np.nan))
                aoi = np.degrees(np.arccos(np.clip(aoi_cos(90, sa, zen, az), -1, 1)))
                sky = np.nan_to_num(pvlib.irradiance.perez(90, sa, d['dhi'].values, d['dni'].values, dni_extra, zen, az, am, return_components=False))
                sky = np.where(up, sky, np.where(d['dhi'].values > 0, d['dhi'].values * 0.5, 0))
            grd = d['ghi'].values * 0.2 * 0.5
            vals[f] = np.clip(beam + sky + grd, 0, None).sum() / 1000 / 365
        allv = np.mean(list(vals.values()))
        res[model] = {f: round(100 * (vals[f] / P0[f] - 1), 2) for f in 'NESW'}
        res[model]['all'] = round(100 * (allv / P0['all four (area-weighted)'] - 1), 2)
    out.append(dict(timing=name, ghi_centroid_minus_solar_noon_min_mean=round(60 * cen.mean(), 1), ghi_centroid_minus_solar_noon_min_sd=round(60 * cen.std(), 1),
                    **{f'iso_{k}': v for k, v in res['isotropic'].items()}, **{f'perez_{k}': v for k, v in res['perez'].items()}))
pd.DataFrame(out).to_csv(os.path.join(os.path.dirname(__file__), '..', 'r1_sun_timing_and_v1.csv'), index=False)
for r in out: print(r)
