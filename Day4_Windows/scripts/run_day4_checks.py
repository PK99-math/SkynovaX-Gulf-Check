"""
Day 4A step 2 - check runs (11 EnergyPlus runs, about 10-15 min on 12 cores). Run AFTER check_weather.py.

  R1, R2  REPRODUCIBILITY: Bahrain SkynovaX and residential towers built through the new Day 4 city code path
          (location, ground and weather read from the files, daylight outputs on). Must give EXACTLY the Day 3
          study-D baseline electricity (Day3_Uncertainty/results/day3_runs.csv).
  C1-C5   Each other city, SkynovaX tower, today's weather: runs, sizes, unmet hours, daylight metrics, energy per m2.
  F1      Bahrain, FWG present-day file: same temperatures as TMYx but FWG's re-processed sun -> how much it matters.
  F2      Bahrain, 2080s SSP5-8.5, AC sized for today: does the today-sized AC still hold the temperature?
  S1      Residential fix (criticism R6): Day 3's worst residential sample (481 unmet hours) with the ASHRAE 90.1
          Appendix G sizing rule (cooling sizing 1.15 -> 1.35 -> 1.60 until unmet hours <= 300).
Results: results/day4_checks.csv and results/day4_checks_summary.md
Usage:   python3 Day4_Windows/scripts/run_day4_checks.py
"""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c
import day4_runner as R
import build_tower_model as btm

OUT = os.path.join(c.RESULTS, 'day4_checks.csv')


def tower(tw, city, climate='today', **extra):
    p = btm.variant(tw, 'new'); p['timestep'] = 6          # 6 steps/hour as Day 3 study A/D (checked on Day 3)
    p = c.city_params(p, city, climate); p['daylight_outputs'] = True; p.update(extra)
    return p


def jobs():
    J = [dict(name='d4chk_R1_bahrain_skynovax', study='check', tower='skynovax', city='Bahrain', climate='today',
              variant='base', p=tower('skynovax', 'Bahrain')),
         dict(name='d4chk_R2_bahrain_residential', study='check', tower='residential', city='Bahrain', climate='today',
              variant='base', p=tower('residential', 'Bahrain'))]
    for city in c.CITIES:
        if city != 'Bahrain':
            J.append(dict(name=f'd4chk_C_{city.lower()}_skynovax', study='check', tower='skynovax', city=city,
                          climate='today', variant='base', p=tower('skynovax', city)))
    J.append(dict(name='d4chk_F1_bahrain_skynovax_fwgpresent', study='check', tower='skynovax', city='Bahrain',
                  climate='fwg_present', variant='base', p=tower('skynovax', 'Bahrain', 'fwg_present')))
    J.append(dict(name='d4chk_F2_bahrain_skynovax_ssp585_2080', study='check', tower='skynovax', city='Bahrain',
                  climate='ssp585_2080', variant='base', p=tower('skynovax', 'Bahrain', 'ssp585_2080')))
    # Day 3 residential sample 3 (inputs/day3_samples_residential.csv) - same edits as Day 3's sample_params()
    S = pd.read_csv(os.path.join(c.SKY, 'Day3_Uncertainty', 'inputs', 'day3_samples_residential.csv'))
    row = S[S.sample_id == 3].iloc[0]
    p = tower('residential', 'Bahrain')
    p['res_clg_C'] = row.clg_setpoint
    p['plugs_W_m2'] *= row.plug_mult; p['lights_W_m2'] *= row.light_mult; p['m2_per_person'] /= row.occ_mult
    for k in ('infil_mult', 'chiller_COP', 'wall_insul_m', 'win_SHGC', 'wwr', 'wall_solar_abs', 'roof_solar_abs'):
        p[k] = float(row[k])
    J.append(dict(name='d4chk_S1_residential_sample3_rule', study='check', tower='residential', city='Bahrain',
                  climate='today', variant='base', size_rule=True, p=p))
    return J


def summary(df):
    d3 = pd.read_csv(os.path.join(c.SKY, 'Day3_Uncertainty', 'results', 'day3_runs.csv'))
    ref = {r.name: r for r in d3.itertuples()}
    L = ['# Day 4A step 2 - check runs', '', f'Runs: {len(df)}, errors: {int(df.error.notna().sum())}', '']
    L += ['## Reproducibility (new city code path vs Day 3)', '', '| run | Day 4 kWh | Day 3 kWh | difference % | pass (<0.01 %) |',
          '|---|---|---|---|---|']
    for nm, d3n in (('d4chk_R1_bahrain_skynovax', 'd3D_skynovax_new_base'), ('d4chk_R2_bahrain_residential', 'd3D_residential_new_base')):
        a = df.set_index('name').loc[nm, 'elec_kWh_total']; b = ref[d3n].elec_kWh_total
        diff = 100 * (a - b) / b
        L.append(f'| {nm} | {a:,.0f} | {b:,.0f} | {diff:+.4f} | {"PASS" if abs(diff) < 0.01 else "FAIL"} |')
    df = df.copy()
    df['EUI_kWh_m2'] = df.elec_kWh_total / df.floor_m2
    cols = ['name', 'city', 'climate', 'EUI_kWh_m2', 'unmet_occ_cooling_h', 'cool_sizing', 'DA300', 'UDI_100_2000',
            'UDI_over2000', 'DGI_over22', 'max_indoor_C', 'summer_aft_MW', 'runtime_s']
    L += ['', '## All check runs', '', df[cols].pipe(c.md_table), '',
          'EUI = site electricity per m2 of floor. DA300 = % of occupied daylight hours with >= 300 lux at the middle-floor '
          'sensors; UDI = useful daylight 100-2000 lux; DGI_over22 = % of hours with discomfort glare above the limit.', '']
    open(os.path.join(c.RESULTS, 'day4_checks_summary.md'), 'w').write('\n'.join(L))
    print('\n'.join(L))


if __name__ == '__main__':
    J = jobs()
    if '--list' in sys.argv:
        print('\n'.join(j['name'] for j in J)); sys.exit()
    df = R.run_all(J, OUT, 'Day 4 check runs')
    if df.error.notna().any():
        print(df[df.error.notna()][['name', 'error']].to_string()); sys.exit(1)
    summary(df)
    print('\nwritten: results/day4_checks.csv, results/day4_checks_summary.md')
