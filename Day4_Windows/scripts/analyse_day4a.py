"""
Day 4A step 7 - analysis of the main run (results/day4a_runs.csv). No new simulation; every number below comes from
EnergyPlus results or from the sourced input tables in Day4_Windows/inputs/.

Outputs (results/):
  day4a_products.csv        every product x tower x city (today's weather): saving, daylight, glare, cost, payback, CO2
  day4a_product_ranking.csv products ranked by median saving over the 12 tower-city cases, with min-max
  day4a_climate.csv         climate stress test: raw and rebased future electricity and film saving, unmet hours
  day4a_powercut.csv        power cut: hottest operative temperature and wet-bulb, with/without film, x1 and x10 moisture
  day4a_chiller55.csv       effect of extending the chiller curves above 46.11 C
  day4a_noreheat.csv        film / glass saving with electric-reheat vs cooling-only VAV boxes
  day4a_headlines.csv       the headline numbers quoted in DAY4A_REVIEW.md, each with the file it comes from
  day4a_benchmark.csv       model energy use per m2 vs measured Gulf offices
  day4a_co2_day3.csv        Day 3 SkynovaX savings converted to CO2 with both grid factors
  DAY4A_RESULTS.md          summary with all pre-registered checks
Usage: python3 Day4_Windows/scripts/analyse_day4a.py
"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c
import build_tower_model as btm

R = c.RESULTS
FT2 = 10.7639                      # ft2 per m2
TOO_DARK_DA300_3M = 50.0           # pre-registered (RUN_PLAN_4A.md)
UNMET_LIMIT = 300

E = pd.read_csv(os.path.join(c.INPUTS, 'economics_and_grid.csv')).set_index('id')
def v(i, k='likely'):
    x = E.loc[i, k]
    return float(x) if str(x) not in ('', 'nan') else np.nan
GF_LO, GF_MID, GF_HI = (v('grid_factor_bahrain', k) for k in ('low', 'likely', 'high'))
USD_BHD = v('usd_per_bhd')
COST_KEY = {'PR70': 'film_cost_interior_spectrally_selective', 'CER40': 'film_cost_interior_spectrally_selective',
            'CC75': 'film_cost_interior_spectrally_selective', 'NV25': 'film_cost_interior_reflective_standard',
            'SP18': 'film_cost_interior_reflective_standard', 'PR70X': 'film_cost_exterior_spectrally_selective',
            'PR40X': 'film_cost_exterior_spectrally_selective', 'S15X': 'film_cost_exterior_spectrally_selective'}
EXTERIOR = {'PR70X', 'PR40X', 'S15X'}


def load():
    d = pd.read_csv(os.path.join(R, 'day4a_runs.csv'))
    d = d[d.error.isna()].drop_duplicates('name', keep='last').copy()
    d['code'] = d['product'].str.split('__').str[-1]
    d['base'] = d['product'].str.split('__').str[0]
    d['glass_m2'] = d.tower.map(lambda t: btm.TOWERS[t]['wwr']) * d.facade_m2
    d['EUI'] = d.elec_kWh_total / d.floor_m2
    return d


def money(row, kwh):
    """Cost, payback and CO2 for one product case. Returns likely / best / worst values."""
    code = row.code
    if row.base == 'new_glass':
        cost = {k: v('new_glass_cost', k) * row.glass_m2 for k in ('low', 'likely', 'high')}
        life = {k: v('new_glass_lifetime', k) for k in ('low', 'likely', 'high')}
    else:
        key = COST_KEY[code]
        cost = {k: v(key, k) * FT2 * row.glass_m2 for k in ('low', 'likely', 'high')}
        lk = 'film_lifetime_exterior' if code in EXTERIOR else 'film_lifetime_interior'
        life = {k: v(lk, k) for k in ('low', 'likely', 'high')}
    price = {k: v('economic_cost_of_electricity', k) / 1000 * USD_BHD for k in ('low', 'likely', 'high')}   # USD/kWh
    rate = {k: v('discount_rate', k) / 100 for k in ('low', 'likely', 'high')}
    def calc(cost_k, price_k, life_k, rate_k):
        save = kwh * price[price_k]
        n, r = life[life_k], rate[rate_k]
        ann = cost[cost_k] * r / (1 - (1 + r) ** -n)            # yearly cost of the investment
        return dict(cost=cost[cost_k], save=save, payback=cost[cost_k] / save if save > 0 else np.inf,
                    npv=save * (1 - (1 + r) ** -n) / r - cost[cost_k], ann=ann)
    L = calc('likely', 'likely', 'likely', 'likely')
    B = calc('low', 'high', 'high', 'low')       # best case for the product
    W = calc('high', 'low', 'low', 'high')       # worst case
    t_lo, t_mid, t_hi = kwh * GF_LO / 1000, kwh * GF_MID / 1000, kwh * GF_HI / 1000
    return {'cost_USD_likely': L['cost'], 'cost_USD_low': B['cost'], 'cost_USD_high': W['cost'],
            'saving_USD_per_yr_likely': L['save'],
            'payback_yr_likely': L['payback'], 'payback_yr_best': B['payback'], 'payback_yr_worst': W['payback'],
            'lifetime_yr_likely': life['likely'], 'pays_back_in_life_likely': L['payback'] <= life['likely'],
            'NPV_USD_likely': L['npv'], 'NPV_USD_best': B['npv'], 'NPV_USD_worst': W['npv'],
            'tCO2_per_yr_lowGF': t_lo, 'tCO2_per_yr_midGF': t_mid, 'tCO2_per_yr_highGF': t_hi,
            'net_USD_per_tCO2_likely_midGF': (L['ann'] - L['save']) / t_mid if t_mid > 0 else np.nan,
            'net_USD_per_tCO2_likely_lowGF': (L['ann'] - L['save']) / t_lo if t_lo > 0 else np.nan,
            'net_USD_per_tCO2_likely_highGF': (L['ann'] - L['save']) / t_hi if t_hi > 0 else np.nan}


def products(d):
    b = d[(d.study == 'b_products') | ((d.study == 'a_climate') & (d.climate == 'today'))]
    b = b[b.climate == 'today'].drop_duplicates('name')
    rows = []
    for (tw, city), g in b.groupby(['tower', 'city']):
        base = {r.base: r for r in g[g.code == 'none'].itertuples()}
        for r in g[g.code != 'none'].itertuples():
            ref = base['dual_tint' if r.base == 'new_glass' else r.base]
            kwh = ref.elec_kWh_total - r.elec_kWh_total
            row = dict(tower=tw, city=city, base_glass=ref.base, product=r.product, code=r.code,
                       saving_pct=100 * kwh / ref.elec_kWh_total, saving_MWh=kwh / 1000,
                       saving_kWh_per_m2_glass=kwh / r.glass_m2,
                       cooling_saving_pct=100 * (ref.elec_kWh_Cooling - r.elec_kWh_Cooling) / ref.elec_kWh_Cooling,
                       summer_aft_MW_cut=ref.summer_aft_MW - r.summer_aft_MW,
                       DA300=r.DA300, DA300_3m=r.DA300_3m, DA300_3m_base=ref.DA300_3m,
                       DGI_median=r.DGI_median, DGI_median_base=ref.DGI_median, DGI_over22=r.DGI_over22,
                       unmet_h=r.unmet_occ_cooling_h, unmet_h_base=ref.unmet_occ_cooling_h,
                       too_dark=r.DA300_3m < TOO_DARK_DA300_3M)
            row.update(money(r, kwh))
            rows.append(row)
    P = pd.DataFrame(rows)
    P.to_csv(os.path.join(R, 'day4a_products.csv'), index=False, float_format='%.4g')
    rk = P.groupby(['base_glass', 'code']).agg(
        n=('saving_pct', 'size'), saving_pct_median=('saving_pct', 'median'), saving_pct_min=('saving_pct', 'min'),
        saving_pct_max=('saving_pct', 'max'), DA300_3m_median=('DA300_3m', 'median'), too_dark_cases=('too_dark', 'sum'),
        payback_yr_likely_median=('payback_yr_likely', 'median'), payback_yr_best_min=('payback_yr_best', 'min'),
        payback_yr_worst_max=('payback_yr_worst', 'max'), pays_back_cases=('pays_back_in_life_likely', 'sum'),
        net_USD_per_tCO2_lowGF_median=('net_USD_per_tCO2_likely_lowGF', 'median'),
        net_USD_per_tCO2_midGF_median=('net_USD_per_tCO2_likely_midGF', 'median'),
        net_USD_per_tCO2_highGF_median=('net_USD_per_tCO2_likely_highGF', 'median')).reset_index()
    rk = rk.sort_values(['base_glass', 'saving_pct_median'], ascending=[True, False])
    rk.to_csv(os.path.join(R, 'day4a_product_ranking.csv'), index=False, float_format='%.4g')
    return P, rk


def stress_runs(d):
    """Part a runs plus today's base / Prestige 70 Exterior runs, which the run script shares with part b (run once)."""
    t = d[(d.study == 'b_products') & (d.climate == 'today') & (d.base == 'dual_tint') & d.code.isin(['none', 'PR70X'])]
    return pd.concat([d[d.study == 'a_climate'], t])


def climate(d):
    a = stress_runs(d)
    K = pd.read_csv(os.path.join(R, 'climate_rebasing.csv')).set_index(['city', 'climate']).energy_scale_factor
    rows = []
    for (tw, city), g in a.groupby(['tower', 'city']):
        e = {(r.climate, r.code): r for r in g.itertuples()}
        miss = [(cl, p) for cl in c.CLIMATES for p in ('none', 'PR70X') if (cl, p) not in e]
        if miss:
            print(f'WARNING climate table: {tw} {city} missing {miss}'); continue
        def reb(cl, p):
            if cl in ('today', 'fwg_present'): return e[(cl, p)].elec_kWh_total
            k = K[(city, cl)]
            return e[('today', p)].elec_kWh_total + k * (e[(cl, p)].elec_kWh_total - e[('fwg_present', p)].elec_kWh_total)
        for cl in c.CLIMATES:
            b, f = e[(cl, 'none')], e[(cl, 'PR70X')]
            rows.append(dict(tower=tw, city=city, climate=cl,
                             base_MWh_raw=b.elec_kWh_total / 1000, base_MWh_rebased=reb(cl, 'none') / 1000,
                             base_change_vs_today_pct_raw=100 * (b.elec_kWh_total / e[('today', 'none')].elec_kWh_total - 1),
                             base_change_vs_today_pct_rebased=100 * (reb(cl, 'none') / e[('today', 'none')].elec_kWh_total - 1),
                             film_saving_pct_raw=100 * (1 - f.elec_kWh_total / b.elec_kWh_total),
                             film_saving_pct_rebased=100 * (1 - reb(cl, 'PR70X') / reb(cl, 'none')),
                             film_saving_MWh_raw=(b.elec_kWh_total - f.elec_kWh_total) / 1000,
                             unmet_h_base=b.unmet_occ_cooling_h, unmet_h_film=f.unmet_occ_cooling_h,
                             base_over_300h=b.unmet_occ_cooling_h > UNMET_LIMIT,
                             summer_aft_MW_base=b.summer_aft_MW, max_indoor_C_base=b.max_indoor_C))
    C = pd.DataFrame(rows)
    C.to_csv(os.path.join(R, 'day4a_climate.csv'), index=False, float_format='%.4g')
    return C


def powercut(d):
    p = d[d.study == 'c_powercut'].copy()
    if p.empty: return p
    p['moisture'] = np.where(p.name.str.startswith('d4ac10'), 'x10', 'x1')
    cols = ['city', 'climate', 'moisture', 'code', 'cut_max_operative_C', 'cut_max_wetbulb_C', 'cut_zone_hours_over_35C_op',
            'cut_max_heat_index_C']
    P = p[cols].sort_values(['city', 'climate', 'moisture', 'code'])
    W = P.pivot_table(index=['city', 'climate', 'moisture'], columns='code',
                      values=['cut_max_operative_C', 'cut_max_wetbulb_C', 'cut_zone_hours_over_35C_op'])
    W.columns = [f'{a}__{b}' for a, b in W.columns]
    W = W.reset_index()
    if 'cut_max_operative_C__PR70X' in W:
        W['film_lowers_max_operative_C'] = W['cut_max_operative_C__none'] - W['cut_max_operative_C__PR70X']
    if 'cut_max_wetbulb_C__none' in W:
        W['wetbulb_over_31C_limit'] = W['cut_max_wetbulb_C__none'] > 31
    W.to_csv(os.path.join(R, 'day4a_powercut.csv'), index=False, float_format='%.4g')
    return W


def chiller55(d):
    x = d[d.study == 'd_chiller55']
    a = stress_runs(d).set_index(['tower', 'city', 'climate', 'code'])
    rows = []
    for r in x.itertuples():
        k = (r.tower, r.city, r.climate, r.code)
        if k not in a.index: continue
        q = a.loc[k]
        rows.append(dict(tower=r.tower, city=r.city, climate=r.climate, code=r.code,
                         elec_change_pct=100 * (r.elec_kWh_total / q.elec_kWh_total - 1),
                         cooling_change_pct=100 * (r.elec_kWh_Cooling / q.elec_kWh_Cooling - 1),
                         unmet_h_clamped=q.unmet_occ_cooling_h, unmet_h_extended=r.unmet_occ_cooling_h,
                         hours_above_46C=c.outdoor_hours_above(c.epw_path(r.city, r.climate))))
    X = pd.DataFrame(rows)
    if len(X):
        X.to_csv(os.path.join(R, 'day4a_chiller55.csv'), index=False, float_format='%.4g')
    return X


def noreheat(d):
    """Part e: film / glass saving with cooling-only VAV boxes vs with electric reheat (part b), double tinted glass."""
    rows = []
    for study, sysname in (('b_products', 'electric_reheat'), ('e_noreheat', 'cooling_only')):
        x = d[(d.study == study) & (d.climate == 'today') & d.base.isin(['dual_tint', 'new_glass'])]
        for (tw, city), g in x.groupby(['tower', 'city']):
            b = g[g.code == 'none']
            if b.empty: continue
            b = b.iloc[0]
            for r in g[g.code != 'none'].itertuples():
                rows.append(dict(tower=tw, city=city, code=r.code, system=sysname,
                                 saving_pct=100 * (1 - r.elec_kWh_total / b.elec_kWh_total),
                                 saving_MWh=(b.elec_kWh_total - r.elec_kWh_total) / 1000,
                                 unmet_heating_h_base=b.unmet_occ_heating_h, unmet_cooling_h_base=b.unmet_occ_cooling_h))
    N = pd.DataFrame(rows)
    if N.empty or 'cooling_only' not in set(N.system): return pd.DataFrame()
    W = N.pivot_table(index=['tower', 'city', 'code'], columns='system', values=['saving_pct', 'saving_MWh']).reset_index()
    W.columns = ['_'.join([x for x in col if x]) for col in W.columns]
    W.to_csv(os.path.join(R, 'day4a_noreheat.csv'), index=False, float_format='%.4g')
    S = W.groupby(['tower', 'code'])[['saving_pct_electric_reheat', 'saving_pct_cooling_only']].median().reset_index()
    U = N[N.system == 'cooling_only'].groupby('tower')[['unmet_heating_h_base', 'unmet_cooling_h_base']].median().reset_index()
    return S, U


def benchmark(d):
    b = d[(d.code == 'none') & (d.climate == 'today') & (d.study == 'b_products')]
    B = b.groupby(['tower', 'base']).EUI.agg(['min', 'median', 'max']).reset_index()
    B.to_csv(os.path.join(R, 'day4a_benchmark.csv'), index=False, float_format='%.4g')
    return B


def co2_day3():
    f = os.path.join(c.SKY, 'Day3_Uncertainty', 'results', 'day3_runs.csv')
    d = pd.read_csv(f); d = d[(d.study == 'A') & d.error.isna()]
    rows = []
    for tw, g in d.groupby('tower'):
        w = g.pivot_table(index='sample_id', columns='variant', values='elec_kWh_total').dropna()
        s = (w['base'] - w['stack']) / 1e6     # GWh/yr
        for qn, q in (('P5', .05), ('P50', .5), ('P95', .95)):
            g_ = float(s.quantile(q))
            rows.append(dict(tower=tw, quantile=qn, saving_GWh=g_, tCO2_lowGF=g_ * 1e6 * GF_LO / 1000,
                             tCO2_midGF=g_ * 1e6 * GF_MID / 1000, tCO2_highGF=g_ * 1e6 * GF_HI / 1000))
    X = pd.DataFrame(rows)
    X.to_csv(os.path.join(R, 'day4a_co2_day3.csv'), index=False, float_format='%.4g')
    return X


if __name__ == '__main__':
    d = load()
    print(f'{len(d)} finished runs read')
    P, rk = products(d)
    C = climate(d)
    W = powercut(d)
    X = chiller55(d)
    B = benchmark(d)
    NR = noreheat(d)
    D3 = co2_day3()
    f = lambda df, dg=2: c.md_table(df, digits=dg)
    L = ['# Day 4A results (generated by scripts/analyse_day4a.py - do not edit by hand)', '',
         f'Finished runs: {len(d)}. Inputs and sources: inputs/*.csv. Plan and pre-registered rules: RUN_PLAN_4A.md.', '',
         '## 1. Real window products (today\'s weather, existing tower, AC kept)', '',
         'Saving = % of the whole building\'s electricity. Median and range over 2 towers x 6 cities. '
         f'"too dark" = daylight at 3 m from the window (DA300) below {TOO_DARK_DA300_3M:.0f} % of working hours.', '',
         f(rk[['base_glass', 'code', 'n', 'saving_pct_median', 'saving_pct_min', 'saving_pct_max', 'DA300_3m_median',
               'too_dark_cases', 'payback_yr_likely_median', 'payback_yr_best_min', 'payback_yr_worst_max',
               'pays_back_cases', 'net_USD_per_tCO2_lowGF_median', 'net_USD_per_tCO2_midGF_median',
               'net_USD_per_tCO2_highGF_median']]), '',
         'Payback: likely = likely cost, price and lifetime; best/worst = all ranges in the product\'s favour / against it. '
         'Prices are US installed prices (local Bahrain quote pending). Net $/tCO2 < 0 means the product saves money '
         'over its life while cutting CO2.', '']
    if len(C):
        s = C[C.climate.isin(['today', 'ssp245_2050', 'ssp585_2080'])]
        L += ['## 2. Climate stress test (3M Prestige 70 Exterior, AC sized for today)', '',
              f(s[['tower', 'city', 'climate', 'base_change_vs_today_pct_raw', 'base_change_vs_today_pct_rebased',
                   'film_saving_pct_raw', 'film_saving_pct_rebased', 'unmet_h_base', 'base_over_300h']]), '',
              'Full table for all 10 climates: results/day4a_climate.csv. "rebased" removes the warming already in TMYx '
              '(results/weather_summary.md) and measures climate change from the FWG present-day file.', '',
              f'Sun-processing check (TMYx vs FWG present-day, same temperatures): film saving differs by '
              f'{(C[C.climate=="fwg_present"].film_saving_pct_raw.values - C[C.climate=="today"].film_saving_pct_raw.values).round(2).tolist()} '
              'percentage points (tower-city cases in table order).', '']
    if len(W):
        L += ['## 3. Power cut (8 h, hottest workday, SkynovaX tower)', '', f(W, 1), '',
              'Operative temperature is the main result (as Day 2). Wet-bulb depends on room moisture buffering (x1 = '
              'EnergyPlus default, x10 = furniture and walls soak up moisture); the measured human limit is about 31 C '
              'wet-bulb (Vecellio et al. 2022).', '']
    if len(X):
        L += ['## 4. Chiller curves extended above 46.11 C', '', f(X), '',
              'elec_change_pct = extended minus clamped (held at 46.11 C) electricity. Positive = clamped results were '
              'optimistic by this much.', '']
    if len(NR):
        L += ['## 4b. Air-conditioning type: electric reheat (US baseline) vs cooling-only VAV boxes (no reheat)', '',
              'Median saving (% of electricity) over 6 cities, double tinted glass base:', '', f(NR[0]), '',
              'Cooling-only base building, median over cities (too-cold hours show the comfort cost of no reheat):', '',
              f(NR[1], 0), '',
              'The true saving of a real Gulf tower lies between the two columns, depending on its air system. How '
              'common each system is in Gulf offices was NOT found in a source (open question). Cooling-only with a fixed '
              '12.8 C supply over-cools rooms (too-cold hours above), so it is an upper bound. '
              'Full table: results/day4a_noreheat.csv.', '']
    L += ['## 5. Model vs measured Gulf offices (energy use per m2 of floor)', '', f(B, 1), '',
          'Measured Gulf offices: inputs/benchmarks_measured.csv (232-410 kWh/m2/yr in the studies found).', '',
          '## 6. CO2: Day 3 SkynovaX savings with three grid factors', '', f(D3, 3), '',
          f'Grid factors (kg CO2/kWh): low {GF_LO} (IFI default for efficiency projects, 2019); middle {GF_MID} (Bahrain\'s own '
          'UN report, Figure 24, 2022 gas use per GWh, see results/grid_factor_bahrain_from_btr1.csv); high '
          f'{GF_HI} (Ember lifecycle 2024, the value used in doc 00, includes upstream gas emissions).', '',
          'Day 3 Part 0 check: the tower emissions there (125,286 t/yr) used 0.902. With the middle factor they are '
          f'{125286 / 0.902 * GF_MID:,.0f} t/yr, so the claimed carbon capture (79.5 t/yr) is '
          f'{100 * 79.5 / (125286 / 0.902 * GF_MID):.2f} % of them instead of {100 * 79.5 / 125286:.2f} % - '
          'the Part 0 conclusion does not change.', '']
    H = []
    def h(name, value, unit, source):
        H.append(dict(headline=name, value=value, unit=unit, from_file=source))
    h('runs finished without error', len(d), 'runs', 'day4a_runs.csv')
    for code in ('PR70', 'PR70X', 'PR40X', 'SP18', 'S15X', 'SN4023', 'SNX6227'):
        r = rk[(rk.code == code) & (rk.base_glass.isin(['dual_tint', 'new_glass']))]
        if len(r):
            r = r.iloc[0]
            h(f'{code} on tinted glass: saving median / min / max', f'{r.saving_pct_median:.2f} / {r.saving_pct_min:.2f} / '
              f'{r.saving_pct_max:.2f}', '% of electricity', 'day4a_product_ranking.csv')
            h(f'{code}: likely payback median', round(r.payback_yr_likely_median, 1), 'years', 'day4a_product_ranking.csv')
            h(f'{code}: cases too dark (DA300 at 3 m < 50 %)', int(r.too_dark_cases), 'of 12', 'day4a_product_ranking.csv')
    if len(C):
        fut = C[~C.climate.isin(['today', 'fwg_present'])]
        h('future base cases with > 300 unmet cooling hours (AC sized for today)', int((fut.unmet_h_base > 300).sum()),
          f'of {len(fut)}', 'day4a_climate.csv')
        h('same cases with Prestige 70 Exterior', int((fut.unmet_h_film > 300).sum()), f'of {len(fut)}', 'day4a_climate.csv')
        fp = C[C.climate == 'fwg_present']
        h('FWG present-day file (NO warming) base cases with > 300 unmet hours - part of the future failures comes from '
          'FWG sun/sky processing, not warming', int((fp.unmet_h_base > 300).sum()), f'of {len(fp)}', 'day4a_climate.csv')
        td = C[C.climate == 'today']
        h('today (TMYx) base unmet cooling hours: min / max (little spare AC capacity even today, sizing factor 1.15)',
          f'{td.unmet_h_base.min():.0f} / {td.unmet_h_base.max():.0f}', 'hours', 'day4a_climate.csv')
        h('film saving, future climates, rebased: min / median / max',
          f'{fut.film_saving_pct_rebased.min():.2f} / {fut.film_saving_pct_rebased.median():.2f} / '
          f'{fut.film_saving_pct_rebased.max():.2f}', '% of electricity', 'day4a_climate.csv')
        h('base electricity change by 2080s SSP5-8.5, rebased: min / max',
          f'{C[C.climate=="ssp585_2080"].base_change_vs_today_pct_rebased.min():.1f} / '
          f'{C[C.climate=="ssp585_2080"].base_change_vs_today_pct_rebased.max():.1f}', '%', 'day4a_climate.csv')
        dd = (C[C.climate == 'fwg_present'].film_saving_pct_raw.values - C[C.climate == 'today'].film_saving_pct_raw.values)
        h('film saving, FWG present-day minus TMYx (sun processing): min / max', f'{dd.min():.2f} / {dd.max():.2f}',
          'percentage points', 'day4a_climate.csv')
    if len(W):
        h('power cut: film lowers hottest operative temperature by min / max',
          f'{W.film_lowers_max_operative_C.min():.1f} / {W.film_lowers_max_operative_C.max():.1f}', 'C', 'day4a_powercut.csv')
        h('power cut: hottest operative temperature without film, min / max',
          f'{W.cut_max_operative_C__none.min():.1f} / {W.cut_max_operative_C__none.max():.1f}', 'C', 'day4a_powercut.csv')
    if len(X):
        h('chiller curves extended to 55 C: largest change in electricity', round(X.elec_change_pct.max(), 2), '%',
          'day4a_chiller55.csv')
    if len(NR):
        n = NR[0]
        for tw in ('skynovax', 'slender_glass'):
            q = n[(n.tower == tw) & (n.code == 'PR70X')]
            if len(q):
                h(f'{tw} PR70X saving: electric reheat vs cooling-only (median of cities)',
                  f'{q.saving_pct_electric_reheat.iloc[0]:.2f} vs {q.saving_pct_cooling_only.iloc[0]:.2f}', '%',
                  'day4a_noreheat.csv')
    for r in B.itertuples():
        h(f'model energy use per m2, {r.tower}, {r.base} glass: min / median / max', f'{r.min:.0f} / {r.median:.0f} / {r.max:.0f}',
          'kWh/m2/yr', 'day4a_benchmark.csv')
    pd.DataFrame(H).to_csv(os.path.join(R, 'day4a_headlines.csv'), index=False)
    open(os.path.join(R, 'DAY4A_RESULTS.md'), 'w').write('\n'.join(L))
    print('\n'.join(L))
    print('\nwritten: results/day4a_products.csv, day4a_product_ranking.csv, day4a_climate.csv, day4a_powercut.csv, '
          'day4a_chiller55.csv, day4a_noreheat.csv, day4a_benchmark.csv, day4a_co2_day3.csv, day4a_headlines.csv, DAY4A_RESULTS.md')
