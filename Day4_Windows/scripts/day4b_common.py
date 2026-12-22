"""
SkynovaX Day 4B - shared parts: input ranges (inputs/day4b_parameters.csv), turning a 0-1 sample into a building,
the EnergyPlus jobs of one building, and the pair table the learning model is trained on.

One building = 4 EnergyPlus runs (same model and run engine as Day 4A, day4_runner.py):
  base glass, today's weather   AC sized for this building (ASHRAE 90.1 App. G unmet-hours ladder)
  new glass,  today's weather   keeps the AC of the base run (retrofit)
  base glass, future weather    keeps the AC of today's base run (AC sized for today, criticism R5)
  new glass,  future weather    same
-> 2 pairs (today, future). A pair = the same building with base glass vs new glass.
"""
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c

PARAMS = os.path.join(c.INPUTS, 'day4b_parameters.csv')
CITY_LIST = list(c.CITIES)                       # fixed order: Bahrain, Doha, Dubai, Kuwait, Muscat, Riyadh
AIR_LIST = ['Electric', 'None']                  # VAV reheat: electric reheat / cooling-only
FUT_LIST = list(c.FUTURES)                       # 8 future files
FLOORS, FLOOR_H = 50, 3.5


def ranges():
    P = pd.read_csv(PARAMS).set_index('name')
    return P


def sampled_names():
    P = ranges()
    return [n for n in P.index if not n.startswith('rule_')]


def to_building(u):
    """u: dict name -> value in [low, high] (as written in the samples file). Returns the physical building."""
    P = ranges()
    vt_max = float(P.loc['rule_VT_max', 'low']); shgc_min = float(P.loc['rule_SHGC_min', 'low'])
    b = {k: float(u[k]) for k in ('plate_m', 'wwr', 'clg_setpoint', 'plug_mult', 'light_mult', 'occ_mult', 'infil_mult',
                                  'chiller_COP', 'wall_insul_m', 'wall_solar_abs', 'roof_solar_abs')}
    b['city'] = CITY_LIST[min(int(float(u['city_u']) * len(CITY_LIST)), len(CITY_LIST) - 1)]
    b['vav_reheat'] = AIR_LIST[min(int(float(u['air_u']) * len(AIR_LIST)), len(AIR_LIST) - 1)]
    b['future'] = FUT_LIST[min(int(float(u['future_u']) * len(FUT_LIST)), len(FUT_LIST) - 1)]
    b['base_U'] = float(u['base_U']); b['base_SHGC'] = float(u['base_SHGC'])
    b['base_VT'] = min(float(u['base_LSG']) * b['base_SHGC'], vt_max)
    b['new_U'] = 1.0 + float(u['new_U_frac']) * (b['base_U'] - 1.0)
    b['new_SHGC'] = max(float(u['new_SHGC_ratio']) * b['base_SHGC'], shgc_min)
    b['new_VT'] = min(float(u['new_LSG']) * b['new_SHGC'], vt_max)
    for k in ('base', 'new'):
        b[f'{k}_LSG'] = b[f'{k}_VT'] / b[f'{k}_SHGC']
    return b


def params(b, glass_kind, climate):
    """EnergyPlus inputs for building b with 'base' or 'new' glass in a climate. Starts from the Day 2 EXISTING office
    tower (same as Day 4A), then sets the sampled values."""
    import build_tower_model as btm
    p = btm.variant('slender_glass', 'existing')
    p.update(Lx=b['plate_m'], Ly=b['plate_m'], floors=FLOORS, floor_height=FLOOR_H, wwr=b['wwr'])
    p['timestep'] = 6                                       # as Day 4A (Day 3 timestep check)
    p = c.city_params(p, b['city'], climate)
    p['clg_setpoint_occ'] = b['clg_setpoint']
    p['plugs_W_m2'] = btm.BASE['plugs_W_m2'] * b['plug_mult']
    p['lights_W_m2'] = btm.BASE['lights_W_m2'] * b['light_mult']
    p['m2_per_person'] = btm.BASE['m2_per_person'] / b['occ_mult']
    for k in ('infil_mult', 'chiller_COP', 'wall_insul_m', 'wall_solar_abs', 'roof_solar_abs'):
        p[k] = b[k]
    p['vav_reheat'] = b['vav_reheat']
    p.update(win_U=b[f'{glass_kind}_U'], win_SHGC=b[f'{glass_kind}_SHGC'], win_VT=b[f'{glass_kind}_VT'],
             win_SHGC_mult=1.0, win_VT_mult=1.0)
    p.update(daylighting=True, daylight_dimming=False, daylight_outputs=True)   # sensors only, as Day 4A
    return p


def run_name(prefix, sid, b, climate, glass_kind):
    return f'{prefix}_s{int(sid):04d}_{b["city"].lower()}_{climate}_{glass_kind}'


def building_jobs(prefix, sid, u, study='4b_lhs'):
    b = to_building(u)
    ref = run_name(prefix, sid, b, 'today', 'base')
    J = []
    for climate in ('today', b['future']):
        for g in ('base', 'new'):
            nm = run_name(prefix, sid, b, climate, g)
            j = dict(name=nm, study=study, tower=f'lhs{int(sid):04d}', city=b['city'], climate=climate,
                     variant=g, product=f'U{b[g + "_U"]:.3f}_SHGC{b[g + "_SHGC"]:.3f}_VT{b[g + "_VT"]:.3f}',
                     p=params(b, g, climate))
            if nm == ref:
                j['size_rule'] = True          # self-sized base building: 90.1 App. G ladder 1.15 / 1.35 / 1.60
            else:
                j['needs'] = ref               # retrofit sizing: keep the AC of today's base building
            J.append(j)
    return J


def jobs_from_samples(csv_path, prefix, study):
    S = pd.read_csv(csv_path)
    J = []
    for r in S.to_dict('records'):
        J += building_jobs(prefix, r['sample_id'], r, study)
    J.sort(key=lambda j: (0 if not j.get('needs') else 1))
    return J, S


# ------------------------------------------------------------------ features of a weather file (no simulation)
def weather_features():
    """Per city and climate: numbers that describe the weather file (from check_weather.py, results/weather_by_climate.csv).
    The model sees a city ONLY through these numbers, so it can be tested on a city it never saw (leave-one-city-out)."""
    W = pd.read_csv(os.path.join(c.RESULTS, 'weather_by_climate.csv'))
    keep = ['city', 'climate', 'CDD18_3', 'JJA_mean_daily_max_C', 'JJA_mean_w_g_per_kg', 'GHI_kWh_m2', 'DNI_kWh_m2',
            'DHI_kWh_m2', 'mean_DB_C']
    return W[keep].rename(columns={k: 'w_' + k for k in keep[2:]})


# ------------------------------------------------------------------ pairs (training table)
TARGETS = ['saving_pct', 'unmet_new_h', 'unmet_base_h', 'peak_cut_pct', 'DA300_3m_new', 'DGI_median_new']


def pair_row(base, new):
    """One pair from two finished runs (pandas Series)."""
    eb, en = float(base.elec_kWh_total), float(new.elec_kWh_total)
    r = dict(saving_pct=100 * (eb - en) / eb,
             unmet_base_h=float(base.unmet_occ_cooling_h), unmet_new_h=float(new.unmet_occ_cooling_h),
             peak_cut_pct=100 * (float(base.summer_aft_MW) - float(new.summer_aft_MW)) / float(base.summer_aft_MW),
             DA300_3m_base=float(base.DA300_3m), DA300_3m_new=float(new.DA300_3m),
             DGI_median_base=float(base.DGI_median), DGI_median_new=float(new.DGI_median),
             base_elec_kWh=eb, base_EUI_kWh_m2=eb / float(base.floor_m2))
    return r


def lhs_pairs(runs, samples, prefix):
    """Pairs from the Day 4B Latin Hypercube runs."""
    ok = runs[runs.error.isna()].drop_duplicates('name', keep='last').set_index('name')
    rows = []
    for u in samples.to_dict('records'):
        b = to_building(u)
        for climate in ('today', b['future']):
            nb, nn = run_name(prefix, u['sample_id'], b, climate, 'base'), run_name(prefix, u['sample_id'], b, climate, 'new')
            if nb not in ok.index or nn not in ok.index:
                continue
            r = dict(source=prefix, group=f'{prefix}_{int(u["sample_id"])}', sample_id=int(u['sample_id']), climate=climate,
                     **{k: b[k] for k in ('city', 'vav_reheat', 'plate_m', 'wwr', 'clg_setpoint', 'plug_mult', 'light_mult',
                                          'occ_mult', 'infil_mult', 'chiller_COP', 'wall_insul_m', 'wall_solar_abs',
                                          'roof_solar_abs', 'base_U', 'base_SHGC', 'base_VT', 'new_U', 'new_SHGC', 'new_VT')})
            r['cool_sizing'] = float(ok.loc[run_name(prefix, u['sample_id'], b, 'today', 'base'), 'cool_sizing'])
            r.update(pair_row(ok.loc[nb], ok.loc[nn]))
            rows.append(r)
    return pd.DataFrame(rows)


def day4a_pairs(runs):
    """Pairs from the Day 4A runs (results/day4a_runs.csv): parts a (climates), b (products) and e (cooling-only).
    Parts c (power cut, short runs) and d (chiller curves extended - a different model setting) are not used."""
    import build_tower_model as btm
    prod = c.load_products()
    ok = runs[runs.error.isna()].drop_duplicates('name', keep='last')
    ok = ok[ok.study.isin(['a_climate', 'b_products', 'e_noreheat'])].set_index('name')
    ex = btm.variant('slender_glass', 'existing')
    rows = []
    for nm, r in ok.iterrows():
        if r.variant != 'product':
            continue
        tag = 'e' if r.study == 'e_noreheat' else ''
        base_glass = r['product'].split('__')[0] if not r['product'].startswith('new_glass') else 'dual_tint'
        nb = f'd4a{tag}_{r.tower}_{r.city.lower()}_{r.climate}_{base_glass}__none'
        if nb not in ok.index:
            continue
        T = btm.TOWERS[r.tower]
        gb, gn = prod.loc[f'{base_glass}__none'], prod.loc[r['product']]
        sizing_ref = f'd4a{tag}_{r.tower}_{r.city.lower()}_today_{base_glass}__none'
        row = dict(source='day4a', group=f'day4a_{tag}{r.tower}_{r.city}_{base_glass}', sample_id=-1, climate=r.climate,
                   city=r.city, vav_reheat='None' if tag == 'e' else 'Electric', plate_m=T['Lx'], wwr=T['wwr'],
                   clg_setpoint=ex['clg_setpoint_occ'], plug_mult=ex['plugs_W_m2'] / btm.BASE['plugs_W_m2'],
                   light_mult=ex['lights_W_m2'] / btm.BASE['lights_W_m2'], occ_mult=1.0, infil_mult=ex['infil_mult'],
                   chiller_COP=ex['chiller_COP'], wall_insul_m=ex['wall_insul_m'], wall_solar_abs=ex['wall_solar_abs'],
                   roof_solar_abs=ex['roof_solar_abs'], base_U=float(gb.U_W_m2K), base_SHGC=float(gb.SHGC),
                   base_VT=float(gb.VT), new_U=float(gn.U_W_m2K), new_SHGC=float(gn.SHGC), new_VT=float(gn.VT),
                   product=r['product'])
        row['cool_sizing'] = float(ok.loc[sizing_ref, 'cool_sizing']) if sizing_ref in ok.index else np.nan
        row.update(pair_row(ok.loc[nb], r))
        rows.append(row)
    return pd.DataFrame(rows).drop_duplicates(['group', 'climate', 'product'])


def add_weather(df):
    return df.merge(weather_features(), on=['city', 'climate'], how='left', validate='many_to_one')
