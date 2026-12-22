"""Weather-file sun-timing scan (WeatherTiming_Check/PLAN.md step 1). Written 16 Dec 2026 BEFORE the scan of all files
(only the Bahrain file had been checked, 15 Dec, review F01).

For every .epw file in the project (identical copies counted once, by sha256): when is the sunlight in the file centred?
Standard EPW convention (used by EnergyPlus, Part 0, mesh check): the value in file hour N is the mean over N-1..N,
centred at N-0.5. Test: for centre offsets c from -1.5 to 0.0 h (in 0.05 h steps) relative to the file hour, compare the
file's global horizontal sun (GHI) with the sun at the top of the atmosphere on a flat surface (ETR), averaged over the hour centred at that time:
  corr        correlation of GHI with ETR (daytime hours) - the best c is the one with the highest correlation;
  impossible  hours with GHI > ETR (more sun at the ground than at the top of the atmosphere), counted where ETR > 20 W/m2;
  kt_am/kt_pm median clearness GHI/ETR in the morning / afternoon (sun height > ~6 deg); should be about equal.
Second, independent test: the file's OWN top-of-atmosphere column (EPW field 11, extraterrestrial horizontal radiation, ignored
by EnergyPlus) - at which centre offset does it match the computed hourly mean best (file_own_etr_centre_h)? It tells which
clock the file's maker used.
Output: results/weather_timing_scan.csv (one row per unique file) and results/weather_timing_detail_<city>.csv (all c, city files).
Usage (from the SkynovaX folder): ~/skynovax-venv/bin/python WeatherTiming_Check/scripts/scan_weather_timing.py"""
import os, glob, hashlib, numpy as np, pandas as pd, pvlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SKY = os.path.dirname(ROOT)
RES = os.path.join(ROOT, 'results'); os.makedirs(RES, exist_ok=True)
OFFSETS = np.round(np.arange(-1.5, 0.0001, 0.05), 2)


def read(f):
    hdr = open(f).readline().split(',')
    lat, lon, tz = float(hdr[6]), float(hdr[7]), float(hdr[8])
    w = pd.read_csv(f, skiprows=8, header=None)
    return w, lat, lon, tz, hdr[1].strip()


SUB = np.arange(-5, 6, 2) / 12.0                               # 6 points across the hour: -25, -15, -5, +5, +15, +25 min


def tzname(tz):
    return 'Etc/GMT' + ('-' if tz > 0 else '+') + str(int(abs(tz))) if tz != 0 else 'UTC'


def metrics(w, lat, lon, tz, c):
    base = pd.to_datetime(dict(year=2021, month=w[1], day=w[2])) + pd.to_timedelta(w[3] + c, unit='h')
    t = pd.DatetimeIndex(base).tz_localize(tzname(tz))
    etr = np.zeros(len(t))                                     # top-of-atmosphere sun on a flat surface, MEAN over the hour centred at c
    for s in SUB:
        ts = t + pd.Timedelta(hours=s)
        czs = np.cos(np.radians(pvlib.solarposition.get_solarposition(ts, lat, lon)['zenith'].values))
        etr += pvlib.irradiance.get_extra_radiation(ts).values * np.clip(czs, 0, None) / len(SUB)
    sp = pvlib.solarposition.get_solarposition(t, lat, lon)
    cz = np.cos(np.radians(sp['zenith'].values))
    ghi = w[13].values.astype(float)
    day = etr > 5
    corr = np.corrcoef(ghi[day], etr[day])[0, 1]
    imp = int(((ghi > etr) & (etr > 20)).sum())                   # ignore the first/last minutes of daylight (ETR < 20 W/m2)
    ok = cz > 0.1; am = sp['azimuth'].values < 180
    kt = ghi / np.where(etr > 0, etr, np.nan)
    filetr = w[10].values.astype(float); m = filetr > 0
    return dict(offset_h=c, corr=round(corr, 5), impossible_h=imp, file_etr_mad=round(float(np.abs(filetr - etr)[m].mean()), 1),
                kt_am=round(float(np.nanmedian(kt[ok & am])), 3), kt_pm=round(float(np.nanmedian(kt[ok & ~am])), 3))


def main():
    files = sorted(glob.glob(os.path.join(SKY, 'EnergyPlus_Day1', '**', '*.epw'), recursive=True))
    seen, rows = {}, []
    for f in files:
        h = hashlib.sha256(open(f, 'rb').read()).hexdigest()
        rel = os.path.relpath(f, SKY)
        if h in seen:
            seen[h].append(rel); continue
        seen[h] = [rel]
        w, lat, lon, tz, city = read(f)
        det = pd.DataFrame([metrics(w, lat, lon, tz, c) for c in OFFSETS])
        best = det.loc[det['corr'].idxmax()]
        std = det.loc[(det['offset_h'] + 0.5).abs().idxmin()]
        fe = det.loc[det['file_etr_mad'].idxmin()]                 # where the file's OWN top-of-atmosphere column (field 11) is centred
        rows.append(dict(file=rel, sha256=h[:16], city=city, tz=tz, best_offset_h=best['offset_h'],
                         shift_vs_standard_min=round((best['offset_h'] + 0.5) * 60),
                         file_own_etr_centre_h=fe['offset_h'], file_own_etr_mad_Wm2=fe['file_etr_mad'], corr_best=best['corr'], corr_standard=std['corr'],
                         impossible_h_standard=int(std['impossible_h']), impossible_h_best=int(best['impossible_h']),
                         kt_am_standard=std['kt_am'], kt_pm_standard=std['kt_pm'], kt_am_best=best['kt_am'], kt_pm_best=best['kt_pm']))
        if 'TMYx.2011-2025.epw' in rel and 'epw_all' in rel:
            det.to_csv(os.path.join(RES, f'weather_timing_detail_{city.replace(" ", "_")}.csv'), index=False)
        print(rows[-1]['city'], rel[-60:], 'best', best['offset_h'], 'shift', rows[-1]['shift_vs_standard_min'], 'min')
    out = pd.DataFrame(rows)
    out['identical_copies'] = [' | '.join(next(v for k, v in seen.items() if k.startswith(r['sha256']))[1:]) for _, r in out.iterrows()]
    out.to_csv(os.path.join(RES, 'weather_timing_scan.csv'), index=False)
    print(f'{len(files)} files, {len(out)} unique -> results/weather_timing_scan.csv')


if __name__ == '__main__':
    main()
