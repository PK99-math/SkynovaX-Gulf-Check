"""Why mesh run 1 failed V1 (15 Dec 2026). Recomputes sun on the 4 vertical walls with pvlib, three ways, and compares
with Part 0 (Day3_Part0/results/part0_vertical_sun.csv):
  A  run-1 timing (pvlib label - 30 min = sun 1 h early)   B  corrected timing (label + 30 min)
  C  Part 0's own timing built from the raw file hour field (hour - 0.5)
Each with the isotropic sky (Part 0's model) and the Perez sky (the mesh plan's model).
Usage (from the SkynovaX folder):  ~/skynovax-venv/bin/python Gap4_Check/mesh_exposure/diagnostics/v1_timing_diagnosis.py"""
import os, csv, pvlib, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); SKY = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EPW = os.path.join(SKY, 'EnergyPlus_Day1', 'weather', 'BHR_MU_Bahrain.Intl.AP.411500_TMYx.2011-2025.epw')
P0 = {r['facade']: float(r['annual_mean_kWh_m2_day']) for r in csv.DictReader(open(os.path.join(SKY, 'Day3_Part0', 'results', 'part0_vertical_sun.csv')))}
d, meta = pvlib.iotools.read_epw(EPW, coerce_year=2021)
raw = pd.read_csv(EPW, skiprows=8, header=None)
print(f'pvlib {pvlib.__version__}; first file row: month/day/hour = {raw.iloc[0,1:4].tolist()} -> pvlib label {d.index[0]}')
loc = pvlib.location.Location(meta['latitude'], meta['longitude'], tz='Etc/GMT-3', altitude=meta['altitude'])
tC = pd.DatetimeIndex(pd.to_datetime(dict(year=2021, month=raw[1], day=raw[2], hour=raw[3] - 1)) + pd.Timedelta(minutes=30)).tz_localize('Etc/GMT-3')
timings = {'A run-1 (label - 30 min)': d.index - pd.Timedelta(minutes=30), 'B fixed (label + 30 min)': d.index + pd.Timedelta(minutes=30), 'C Part 0 (file hour - 0.5)': tC}
rows = []
for tn, t in timings.items():
    sp = loc.get_solarposition(t)
    z, a = sp['apparent_zenith'].values, sp['azimuth'].values
    am = pvlib.atmosphere.get_relative_airmass(z); de = pvlib.irradiance.get_extra_radiation(t).values
    for model in ('isotropic', 'perez'):
        vals = {}
        for f, az in {'N': 0, 'E': 90, 'S': 180, 'W': 270}.items():
            p = pvlib.irradiance.get_total_irradiance(90, az, z, a, d['dni'].values, d['ghi'].values, d['dhi'].values, dni_extra=de, airmass=am, albedo=0.2, model=model)
            vals[f] = np.nan_to_num(np.asarray(p['poa_global'])).clip(0).sum() / 1000 / 365
        allv = np.mean(list(vals.values()))
        r = dict(timing=tn, sky=model, **{f'{f}_diff_pct': round(100 * (vals[f] / P0[f] - 1), 2) for f in 'NESW'},
                 all_four_diff_pct=round(100 * (allv / P0['all four (area-weighted)'] - 1), 2))
        rows.append(r); print(r)
out = os.path.join(HERE, 'v1_timing_diagnosis.csv'); pd.DataFrame(rows).to_csv(out, index=False); print('written', out)
