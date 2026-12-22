"""R1b: WHEN does the measured/modelled sun in this weather file actually happen?  Own sun code, no pvlib.
For a range of assumed 'centre of the hour' positions (file hour + offset), compare GHI with the hour-averaged
extraterrestrial horizontal irradiance (own NOAA sun): correlation, share of hours with GHI > extraterrestrial
(impossible), and morning/afternoon clearness balance. The EPW convention (hour-ending averages) means offset -0.5."""
import numpy as np, pandas as pd, os
from common_review import *
d = read_epw_raw()
doy = pd.to_datetime(dict(year=2021, month=d['month'], day=d['day'])).dt.dayofyear.values
E0 = 1367 * (1 + 0.033 * np.cos(2 * np.pi * doy / 365))
rows = []
for off in np.round(np.arange(-1.6, 0.21, 0.1), 2):
    acc = np.zeros(len(d))
    for k in np.linspace(-0.5, 0.5, 31):
        z, _, _ = noaa_sun(d['month'], d['day'], d['hour'].values + off + k)
        acc += np.clip(np.cos(np.radians(z)), 0, None)
    eth = E0 * acc / 31                                   # hour-average extraterrestrial horizontal, W/m2
    ghi = d['ghi'].values.astype(float)
    ok = eth > 50
    r = np.corrcoef(eth[ok], ghi[ok])[0, 1]
    impossible = int(((ghi > 20) & (ghi > eth)).sum())
    zmid, _, _ = noaa_sun(d['month'], d['day'], d['hour'].values + off)
    _, _, noon = noaa_sun(d['month'], d['day'], d['hour'].values + off)
    am = (d['hour'].values + off) < noon
    kt_am = ghi[ok & am].sum() / eth[ok & am].sum(); kt_pm = ghi[ok & ~am].sum() / eth[ok & ~am].sum()
    rows.append(dict(centre_offset_h_from_file_hour=off, corr_GHI_vs_extraterrestrial=round(r, 4), hours_GHI_gt_extraterrestrial=impossible,
                     clearness_morning=round(kt_am, 3), clearness_afternoon=round(kt_pm, 3)))
df = pd.DataFrame(rows); print(df.to_string(index=False))
df.to_csv(os.path.join(os.path.dirname(__file__), '..', 'r1b_irradiance_timing_scan.csv'), index=False)
# file's own extraterrestrial field
etr = d['etr'].values.astype(float)
for off in (-1.0, -0.5, 0.0):
    z, _, _ = noaa_sun(d['month'], d['day'], d['hour'].values + off)
    c = np.clip(np.cos(np.radians(z)), 0, None)
    ok = c > 0.05
    print(f'file ETR field vs instantaneous own sun at file hour {off:+.1f}: corr {np.corrcoef(etr[ok], (E0*c)[ok])[0,1]:.5f}')
print('hours where file GHI > 20 W/m2 but file ETR field = 0:', int(((d.ghi > 20) & (d.etr == 0)).sum()))
