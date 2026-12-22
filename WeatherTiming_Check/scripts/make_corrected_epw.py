"""WeatherTiming_Check/PLAN.md steps 2 and 3 (written 16 Dec 2026, before running it on the laptop).

Step 2: a CORRECTED COPY of the Bahrain TMYx weather file. Only the sunlight fields are changed: EPW fields 14-20
(global horizontal, direct normal, diffuse horizontal radiation; global, direct, diffuse illuminance; zenith luminance)
are moved 30 min later, each hour = mean of that hour and the next (the last hour of the year uses the first).
Temperatures, humidity, wind, sky long-wave (field 13) and the header (except COMMENTS 2) are unchanged.
The official file stays the MAIN input everywhere; this copy is a SENSITIVITY (our own correction, not an official file).
Checks on the copy (all must pass): best-fit centre at the standard mid-hour (-0.5 h, +/-0.1); daily totals of each changed
field within 1 % of the original on every day with sun; no negative values; nothing else changed.

Step 3: sun on the four walls (Part 0 method: isotropic sky, albedo 0.2, Part 0 timing; pvlib reproduces the Part 0 code
within 0.02 %, Gap4_Check/mesh_exposure/diagnostics) with the original and the corrected file.
Usage (from the SkynovaX folder): ~/skynovax-venv/bin/python WeatherTiming_Check/scripts/make_corrected_epw.py"""
import os, sys, hashlib, numpy as np, pandas as pd, pvlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SKY = os.path.dirname(ROOT)
sys.path.insert(0, HERE)
RES = os.path.join(ROOT, 'results'); WX = os.path.join(ROOT, 'weather'); os.makedirs(RES, exist_ok=True); os.makedirs(WX, exist_ok=True)
NAME = 'BHR_MU_Bahrain.Intl.AP.411500_TMYx.2011-2025'
SRC = os.path.join(SKY, 'EnergyPlus_Day1', 'weather', NAME + '.epw')
DST = os.path.join(WX, NAME + '_sunshift30.epw')
FIELDS = list(range(13, 20))                 # 0-based columns = EPW fields 14-20
lines = open(SRC).read().splitlines()
head, data = lines[:8], [l.split(',') for l in lines[8:]]
assert len(data) == 8760 and all(len(r) == len(data[0]) for r in data)
orig = np.array([[float(r[c]) for c in FIELDS] for r in data])
new = np.rint((orig + np.roll(orig, -1, axis=0)) / 2).astype(int)
out = []
for i, r in enumerate(data):
    r = list(r)
    for j, c in enumerate(FIELDS): r[c] = str(new[i, j])
    out.append(','.join(r))
head[6] = ('COMMENTS 2,"SkynovaX SENSITIVITY COPY (16 Dec 2026), NOT an official file: sunlight fields 14-20 moved 30 min later '
           '(mean of each hour and the next) because the sunlight in the official TMYx file fits the sun 1 h before the file hour '
           '(WeatherTiming_Check). Everything else as the official file."')
open(DST, 'w', newline='\r\n' if b'\r\n' in open(SRC, 'rb').read(2000) else '\n').write('\n'.join(head + out) + '\n')

# ---- checks
chk = []
import scan_weather_timing as S
w0, lat, lon, tz, _ = S.read(SRC); w1, *_ = S.read(DST)
best = {}
for tag, w in (('original', w0), ('corrected', w1)):
    det = pd.DataFrame([S.metrics(w, lat, lon, tz, c) for c in S.OFFSETS]); b = det.loc[det['corr'].idxmax()]
    st = det.loc[(det['offset_h'] + 0.5).abs().idxmin()]
    best[tag] = b['offset_h']
    chk.append(dict(check=f'{tag}: best-fit centre of sunlight (h from file hour)', value=b['offset_h'], passed='' if tag == 'original' else bool(abs(b['offset_h'] + 0.5) <= 0.1)))
    chk.append(dict(check=f'{tag}: impossible hours at the standard timing', value=int(st['impossible_h']), passed=''))
    chk.append(dict(check=f'{tag}: morning / afternoon clearness at the standard timing', value=f"{st['kt_am']} / {st['kt_pm']}", passed=''))
day = w0[1].astype(str) + '-' + w0[2].astype(str)
worst = 0.0
for j, c in enumerate(FIELDS):
    a = pd.Series(orig[:, j]).groupby(day.values).sum(); b2 = pd.Series(new[:, j]).groupby(day.values).sum()
    m = a > 0
    worst = max(worst, float((100 * (b2[m] / a[m] - 1)).abs().max()))
chk.append(dict(check='largest daily-total change of any changed field (days with sun), %', value=round(worst, 3), passed=bool(worst <= 1.0)))
chk.append(dict(check='annual total global horizontal, original -> corrected (kWh/m2)', value=f'{orig[:, 0].sum() / 1000:.1f} -> {new[:, 0].sum() / 1000:.1f}', passed=''))
chk.append(dict(check='no negative values', value=int((new < 0).sum()), passed=bool((new >= 0).all())))
other = [c for c in range(len(data[0])) if c not in FIELDS]
same = all(data[i][c] == out[i].split(',')[c] for i in range(8760) for c in other) and lines[:6] == head[:6] and lines[7] == head[7]
chk.append(dict(check='all other fields and header lines unchanged (except COMMENTS 2)', value=same, passed=bool(same)))
C = pd.DataFrame(chk); C.to_csv(os.path.join(RES, 'corrected_epw_checks.csv'), index=False)
print(C.to_string(index=False))

# ---- step 3: Part 0 wall sun, original vs corrected
P0 = {'N': 1.417, 'E': 2.746, 'S': 3.347, 'W': 3.221}          # Day3_Part0/results/part0_vertical_sun.csv (annual mean kWh/m2/day)
rows = []
for tag, w in (('original', w0), ('corrected', w1)):
    t = pd.DatetimeIndex(pd.to_datetime(dict(year=2017, month=w[1], day=w[2], hour=w[3] - 1)) + pd.Timedelta(minutes=30)).tz_localize(S.tzname(tz))
    sp = pvlib.solarposition.get_solarposition(t, lat, lon)
    for f, az in {'N': 0, 'E': 90, 'S': 180, 'W': 270}.items():
        p = pvlib.irradiance.get_total_irradiance(90, az, sp.apparent_zenith.values, sp.azimuth.values, w[14].values, w[13].values, w[15].values, albedo=0.2, model='isotropic')
        rows.append(dict(file=tag, facade=f, kWh_m2_day=round(float(np.nan_to_num(np.asarray(p['poa_global'])).clip(0).sum()) / 1000 / 365, 3)))
R = pd.DataFrame(rows).pivot(index='facade', columns='file', values='kWh_m2_day').reindex(['N', 'E', 'S', 'W'])
R['part0_file'] = [P0[f] for f in R.index]; R['change_pct'] = (100 * (R['corrected'] / R['original'] - 1)).round(2)
R.loc['all four'] = [R['corrected'].mean(), R['original'].mean(), np.mean(list(P0.values())), round(100 * (R['corrected'].mean() / R['original'].mean() - 1), 2)]
R = R[['original', 'part0_file', 'corrected', 'change_pct']].round(3)
R.to_csv(os.path.join(RES, 'part0_wall_sun_corrected.csv')); print(R.to_string())
print('sha256 corrected file', hashlib.sha256(open(DST, 'rb').read()).hexdigest()[:16], '->', os.path.relpath(DST, SKY))
