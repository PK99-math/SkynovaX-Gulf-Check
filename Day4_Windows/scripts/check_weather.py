"""
Day 4A step 2 - weather checks (no EnergyPlus needed, ~1 min).

1. Design days: does every city's .ddy contain the 14 design days the model sizes with? (same list as Days 1-3)
2. Weather file health: 8760 hours, no missing-value codes.
3. Climate of every file (6 cities x 10 climates): temperatures, humidity, cooling degree-days, sun, and hours above
   the chiller curve limit (46.11 C).
4. Criticism R4 ("future weather files run hot"):
   a) FWG 'present-day' file minus TMYx 2011-2025 (same temperatures, but re-processed sun and sky infrared);
   b) the BASELINE MISMATCH that FWG itself reports in its manifests: the climate-model warming is measured from
      1985-2014 but added on top of TMYx 2011-2025, which already contains part of that warming. The part already in
      TMYx is estimated by linear interpolation of the same ensemble's warming between the reference-period centre
      (1999.5) and the 2036-2065 centre (2050.5) at the TMYx centre (2018.0): 18.5/51 = 0.363 of the 2050s warming
      (ASSUMPTION: near-linear warming 2000-2050; the 4 scenarios hardly differ before 2040, so their mean is used).
   c) check that each future file really contains the warming the climate models asked for.

Outputs (results/): design_day_check.csv, weather_by_climate.csv, weather_offset_fwg_vs_tmyx.csv,
                    climate_rebasing.csv, weather_summary.md
Usage: python3 Day4_Windows/scripts/check_weather.py
"""
import os, sys, math
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c
import idf_tools as t

TEST = '--test' in sys.argv     # (only for checking the script on a computer without all the weather files)


def read_epw(f):
    cols = ['yr', 'mo', 'dy', 'hr', 'mi', 'flags', 'db', 'dp', 'rh', 'p', 'etr', 'etrn', 'ir', 'ghi', 'dni', 'dhi']
    d = pd.read_csv(f, skiprows=8, header=None, usecols=range(16), names=cols)
    return d


def humidity_ratio(dp, p):
    pw = 610.94 * np.exp(17.625 * dp / (dp + 243.04))      # Magnus formula (Alduchov & Eskridge 1996), Pa
    return 0.621945 * pw / (p - pw)


def climate_stats(f):
    d = read_epw(f)
    daily = d.groupby(['mo', 'dy']).db.agg(['mean', 'max'])
    w = humidity_ratio(d.dp, d.p)
    hot = d.mo.isin([6, 7, 8])
    return dict(
        hours=len(d),
        missing_db=int((d.db >= 99.9).sum()), missing_dp=int((d.dp >= 99.9).sum()), missing_ghi=int((d.ghi >= 9999).sum()),
        mean_DB_C=d.db.mean(), JJA_mean_DB_C=d.db[hot].mean(), JJA_mean_daily_max_C=daily.loc[[6, 7, 8], 'max'].mean(),
        max_DB_C=d.db.max(), DB_99_6pct_C=d.db.quantile(0.996),
        mean_dewpoint_C=d.dp.mean(), JJA_mean_dewpoint_C=d.dp[hot].mean(), JJA_mean_w_g_per_kg=1000 * w[hot].mean(),
        CDD18_3=(daily['mean'] - 18.3).clip(lower=0).sum(),
        GHI_kWh_m2=d.ghi.sum() / 1000, DNI_kWh_m2=d.dni.sum() / 1000, DHI_kWh_m2=d.dhi.sum() / 1000,
        mean_sky_IR_W_m2=d.ir.mean(),
        hours_above_46_11C=int((d.db > c.CHILLER_CURVE_MAX_OAT).sum()), hours_above_50C=int((d.db > 50).sum()),
    )


REF_CENTRE, TMYX_CENTRE, FUT_CENTRE = (1985 + 2014) / 2, (2011 + 2025) / 2, (2036 + 2065) / 2
SHARE_IN_TMYX = (TMYX_CENTRE - REF_CENTRE) / (FUT_CENTRE - REF_CENTRE)      # 0.363


def fwg_signal(city, climate):
    """Ensemble (23 CMIP6 models) monthly temperature change vs 1985-2014 that FWG applied, from its own files."""
    pre = c.CITIES[city][:c.CITIES[city].index('.AP.') + 3]
    f = os.path.join(c.W_FUT, c.CITIES[city] + '_FutureWeatherGenerator', 'data', 'model_variables',
                     f'{pre}_Ensemble_{climate}_GridPointVariables.csv')
    d = pd.read_csv(f, comment='#')
    tas = d[d.Abbreviation == 'tas'].iloc[0]
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    m = np.array([float(tas[x]) for x in months]); sd = np.array([float(tas[x + ' (sd)']) for x in months])
    days = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
    return float((m * days).sum() / 365), float((sd * days).sum() / 365)


def ddy_check(city):
    objs = t.split_objects(open(c.ddy_path(city)).read())
    dds = {o.split(',')[1].strip(): [x.strip() for x in o.rstrip(';').split(',')] for cls, o in objs
           if cls == 'sizingperiod:designday'}
    row = dict(city=city)
    for want in c.DESIGN_DAYS:
        hit = [k for k in dds if want.lower() in k.lower()]
        row[want] = 'yes' if len(hit) == 1 else ('MISSING' if not hit else f'{len(hit)} matches')
    db = [v for k, v in dds.items() if 'Ann Clg .4% Condns DB=>MWB' in k][0]
    wb = [v for k, v in dds.items() if 'Ann Clg .4% Condns WB=>MDB' in k][0]
    ht = [v for k, v in dds.items() if 'Ann Htg 99.6% Condns DB' in k][0]
    row.update(clg_04pct_DB_C=float(db[5]), clg_04pct_MCWB_C=float(db[10]),
               clg_04pct_WB_C=float(wb[10]), clg_04pct_WB_MDB_C=float(wb[5]), htg_99_6pct_DB_C=float(ht[5]))
    loc = [o for cls, o in objs if cls == 'site:location'][0].rstrip(';').split(',')
    site, _ = c.epw_header(c.epw_path(city))
    row['ddy_vs_epw_location_km'] = 111.2 * math.hypot(float(loc[2]) - site[1],
                                                        (float(loc[3]) - site[2]) * math.cos(math.radians(site[1])))
    row['design_DB_above_chiller_curve_limit'] = 'YES' if row['clg_04pct_DB_C'] > c.CHILLER_CURVE_MAX_OAT else 'no'
    row['all_design_days_found'] = all(row[w] == 'yes' for w in c.DESIGN_DAYS)
    return row


if __name__ == '__main__':
    D = pd.DataFrame([ddy_check(city) for city in c.CITIES])
    D.to_csv(os.path.join(c.RESULTS, 'design_day_check.csv'), index=False, float_format='%.2f')
    rows = []
    for city in c.CITIES:
        for cl in c.CLIMATES:
            try:
                f = c.epw_path(city, cl)
            except AssertionError:
                if TEST: continue
                raise
            r = dict(city=city, climate=cl, file=os.path.basename(f)); r.update(climate_stats(f)); rows.append(r)
            print(f'{city:8s} {cl:12s} mean {r["mean_DB_C"]:5.2f} C  summer max {r["JJA_mean_daily_max_C"]:5.2f} C  '
                  f'hours>46.11 C {r["hours_above_46_11C"]:4d}', flush=True)
    W = pd.DataFrame(rows)
    W.to_csv(os.path.join(c.RESULTS, 'weather_by_climate.csv'), index=False, float_format='%.3f')
    bad = W[(W.hours != 8760) | (W.missing_db + W.missing_dp + W.missing_ghi > 0)]

    metrics = ['DNI_kWh_m2', 'DHI_kWh_m2', 'mean_sky_IR_W_m2', 'mean_DB_C', 'JJA_mean_DB_C', 'JJA_mean_daily_max_C', 'max_DB_C', 'mean_dewpoint_C', 'JJA_mean_w_g_per_kg',
               'CDD18_3', 'GHI_kWh_m2', 'hours_above_46_11C']
    off = []
    for city in c.CITIES:
        X = W[W.city == city].set_index('climate')
        if not {'today', 'fwg_present'} <= set(X.index): continue
        r = dict(city=city, comparison='FWG present-day minus TMYx 2011-2025')
        r.update({m: X.loc['fwg_present', m] - X.loc['today', m] for m in metrics}); off.append(r)
    O = pd.DataFrame(off)
    O.to_csv(os.path.join(c.RESULTS, 'weather_offset_fwg_vs_tmyx.csv'), index=False, float_format='%.3f')

    reb = []
    for city in c.CITIES:
        X = W[W.city == city].set_index('climate')
        try:
            d50 = np.mean([fwg_signal(city, f'ssp{s}_2050')[0] for s in ('126', '245', '370', '585')])
        except FileNotFoundError:
            if TEST: continue
            raise
        in_tmyx = SHARE_IN_TMYX * d50
        for cl in c.FUTURES:
            if cl not in X.index: continue
            req, sd = fwg_signal(city, cl)
            real = X.loc[cl, 'mean_DB_C'] - X.loc['today', 'mean_DB_C']
            reb.append(dict(city=city, climate=cl, warming_vs_1985_2014_C=req, model_spread_sd_C=sd,
                            warming_in_file_C=real, check_file_minus_requested_C=real - req,
                            warming_already_in_TMYx_C=in_tmyx, rebased_warming_vs_today_C=req - in_tmyx,
                            energy_scale_factor=(req - in_tmyx) / req,
                            future_minus_today_DNI_pct=100 * (X.loc[cl, 'DNI_kWh_m2'] / X.loc['today', 'DNI_kWh_m2'] - 1),
                            future_minus_today_DHI_pct=100 * (X.loc[cl, 'DHI_kWh_m2'] / X.loc['today', 'DHI_kWh_m2'] - 1),
                            future_minus_today_GHI_pct=100 * (X.loc[cl, 'GHI_kWh_m2'] / X.loc['today', 'GHI_kWh_m2'] - 1)))
    R = pd.DataFrame(reb)
    R.to_csv(os.path.join(c.RESULTS, 'climate_rebasing.csv'), index=False, float_format='%.3f')

    L = ['# Day 4A - weather checks', '', 'Script: `scripts/check_weather.py`. Data: TMYx 2011-2025 (climate.onebuilding.org) and '
         'Future Weather Generator (CMIP6 ensemble) files already in `EnergyPlus_Day1/`.', '',
         '## 1. Design days (sizing)', '',
         f'All 14 design days found in every city: **{bool(D.all_design_days_found.all())}**', '',
         D[['city', 'clg_04pct_DB_C', 'clg_04pct_WB_C', 'htg_99_6pct_DB_C', 'ddy_vs_epw_location_km',
            'design_DB_above_chiller_curve_limit']].pipe(c.md_table), '',
         '## 2. Weather file health', '',
         f'{len(W)} files read; files with != 8760 hours or missing-value codes: **{len(bad)}**', '',
         '## 3. Future Weather Generator present-day file minus TMYx (criticism R4)', '',
         O.pipe(c.md_table) if len(O) else '(not available)', '',
         'Positive = the FWG present-day file is higher than TMYx. Its temperatures and humidity are the same as TMYx, '
         'but FWG re-processes the sun (it reads the hour labels as hour-ends and splits global sun into direct and diffuse '
         'with its own model) and re-computes the sky infrared. So even with NO climate change the FWG files have different '
         'direct sun, diffuse sun and night-sky radiation. Consequence for Day 4: the effect of climate change is measured '
         'as (FWG future - FWG present-day), never as (FWG future - TMYx); and the window-film saving is reported for both '
         'TMYx and FWG present-day as a check of how much the sun-splitting method matters.', '',
         '## 3b. The real cause of "future files run hot": baseline mismatch', '',
         'FWG adds the CMIP6 warming measured from **1985-2014** to our TMYx **2011-2025** file and says so in its own '
         'manifests ("periodRelationship: MISMATCH, climateSignalRebased: False"). Part of that warming is already in '
         f'TMYx. Estimated share: {SHARE_IN_TMYX:.3f} of the 2050s warming (linear interpolation, ASSUMPTION). '
         'Day 4 reports future energy results raw AND rebased (climate effect scaled by energy_scale_factor).', '',
         R.pipe(c.md_table, digits=3) if len(R) else '(not available)', '',
         'check_file_minus_requested_C should be close to 0 (the file contains the warming the models asked for). '
         'DNI/DHI columns show how much the future files change the direct and diffuse sun; this changes window-film '
         'results and is reported, not corrected.', '',
         '## 4. Hours above the chiller curve limit (46.11 C)', '',
         'Above 46.11 C EnergyPlus holds the chiller capacity and efficiency at their 46.11 C values, so results for '
         'those hours are **optimistic** (real chillers lose more capacity and efficiency, or trip). Count per file:', '',
         W.pivot(index='city', columns='climate', values='hours_above_46_11C')[[x for x in c.CLIMATES if x in W.climate.unique()]]
          .pipe(c.md_table, index=True, digits=0), '']
    open(os.path.join(c.RESULTS, 'weather_summary.md'), 'w').write('\n'.join(L))
    print('\n'.join(L[8:]))
    print('\nwritten: results/design_day_check.csv, weather_by_climate.csv, weather_offset_fwg_vs_tmyx.csv,'
          ' climate_rebasing.csv, weather_summary.md')
