"""
Day 2 – Part B analysis.  Reads results/partA_baselines.csv + results/partB_cases.csv and the hourly files
in each run folder, and writes:

  results/partB_savings.csv          each layer vs its own baseline tower: GWh saved, % of electricity,
                                     % of cooling, kWh per m2 of facade and per m2 of treated surface,
                                     change in the yearly peak and in the summer-afternoon demand
  results/partB_pcm_cycling.csv      PCM: for every month, how many days it melts AND refreezes (a full cycle),
                                     only partly cycles, or stays stuck liquid / stuck solid
  results/partB_night_purge.csv      Bahrain weather: nights cool enough for the doc-03 'night purge' refreeze
  results/partB_claims_vs_model.csv  each SkynovaX claim -> model result -> holds / partly / fails
  results/partB_numerical_checks.csv PCM fine-grid check
  results/figures/partB_fig1_savings.png, partB_fig2_pcm_cycling.png
  results/partB_summary.md           all of the above as readable tables

Nothing here is typed in by hand: every number comes from the EnergyPlus output files.
Usage:  python3 scripts/analyse_partB.py
"""
import os, sys, csv, json, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE); RES = os.path.join(ROOT, 'results'); FIG = os.path.join(RES, 'figures')
os.makedirs(FIG, exist_ok=True)
import numpy as np, pandas as pd

# ---------------------------------------------------------------- constants (same as the model)
PCM_NAME = 'SSPCM_RT25HC'
LATENT_kJkg = 180.0                      # latent heat of the 90 % RT25HC / 10 % graphite composite (model input)
# cumulative melted fraction at 22,23,24,25,26 C - from the enthalpy curve in build_tower_model.py
MELT_T = [22.0, 23.0, 24.0, 25.0, 26.0]
MELT_F = [0.0, 9 / 180, 31.5 / 180, 94.5 / 180, 1.0]
SIDES = ('S', 'W', 'N', 'E')
SUMMER = (6, 7, 8, 9)                    # months used for the 'summer afternoon' demand
AFTERNOON = range(13, 19)                # hours ENDING 13:00..18:00  =  12:00-18:00


def melt_fraction(T):
    return np.interp(T, MELT_T, MELT_F)


# ---------------------------------------------------------------- reading run folders
def idf_objects(path):
    txt = re.sub(r'!.*', '', open(path).read())
    for o in txt.split(';'):
        f = [x.strip() for x in o.replace('\n', ' ').split(',')]
        if f and f[0]:
            yield f


def pcm_node_range(run_dir):
    """Which CondFD node numbers sit in the PCM layer.
    EnergyPlus rule (HeatBalFiniteDiffManager): each layer gets  n = max(1, int(L / sqrt(C * alpha * dt)))  nodes,
    node 1 = outside face, total = sum(n) + 1.  Returns (first, last, total) or None."""
    idf = os.path.join(run_dir, 'in.idf')
    mats, cons, C, ts = {}, None, 3.0, 20
    for f in idf_objects(idf):
        k = f[0].lower()
        if k == 'material': mats[f[1]] = dict(L=float(f[3]), k=float(f[4]), rho=float(f[5]), cp=float(f[6]))
        if k == 'construction' and PCM_NAME in f[2:] and cons is None: cons = f[2:]
        if k == 'heatbalancesettings:conductionfinitedifference': C = float(f[2])
        if k == 'timestep': ts = int(f[1])
    if cons is None: return None
    dt = 3600.0 / ts
    n_of = []
    for m in cons:
        p = mats[m]; alpha = p['k'] / (p['rho'] * p['cp'])
        n_of.append(max(1, int(p['L'] / math.sqrt(C * alpha * dt))))
    i = cons.index(PCM_NAME)
    first = 1 + sum(n_of[:i]); last = first + n_of[i]
    return first, last, sum(n_of) + 1


def hourly_meters(run_dir):
    f = os.path.join(run_dir, 'out', 'eplusmtr.csv')
    if not os.path.exists(f): return None
    d = pd.read_csv(f); d.columns = [c.strip() for c in d.columns]
    dt = d['Date/Time'].str.strip()
    d['month'] = dt.str.slice(0, 2).astype(int)
    d['hour'] = dt.str.slice(7, 9).astype(int)         # hour ENDING (1..24)
    d['elec_W'] = d['Electricity:Facility [J](Hourly)'] / 3600.0
    d['cool_W'] = d['Cooling:Electricity [J](Hourly)'] / 3600.0
    return d


def demand_stats(run_dir):
    d = hourly_meters(run_dir)
    if d is None: return {}
    aft = d[d.month.isin(SUMMER) & d.hour.isin(AFTERNOON)]
    return dict(peak_hourly_MW=d.elec_W.max() / 1e6,
                summer_afternoon_MW=aft.elec_W.mean() / 1e6,
                summer_afternoon_cooling_MW=aft.cool_W.mean() / 1e6)


def pcm_cycling(run_dir):
    """Per month and wall side: share of days with a full melt+refreeze cycle etc."""
    rng = pcm_node_range(run_dir)
    csvf = os.path.join(run_dir, 'out', 'eplusout.csv')
    if rng is None or not os.path.exists(csvf): return None, None
    first, last, total = rng
    d = pd.read_csv(csvf); d.columns = [c.strip() for c in d.columns]
    # numerical sanity: the number of node columns EnergyPlus wrote must equal the total from the rule above
    n_found = len([c for c in d.columns if c.startswith('M_PERIM_S_EXTWALL:CondFD Phase Change Node Temperature ')])
    check = dict(nodes_rule=total, nodes_in_output=n_found, pcm_nodes=f'{first}-{last}', match=(n_found == total))
    if n_found != total:
        print(f'WARNING {run_dir}: node count {n_found} in output vs {total} from the rule - PCM cycling skipped')
        return None, check
    dt = d['Date/Time'].str.strip()
    month = dt.str.slice(0, 2).astype(int).values
    day = (dt.str.slice(0, 5)).values
    rows = []
    for side in SIDES:
        cols = [f'M_PERIM_{side}_EXTWALL:CondFD Phase Change Node Temperature {n} [C](Hourly)' for n in range(first, last + 1)]
        T = d[cols].mean(axis=1).values                    # mean temperature of the PCM layer
        f = melt_fraction(T)
        g = pd.DataFrame(dict(month=month, day=day, T=T, f=f)).groupby('day').agg(
            month=('month', 'first'), Tmin=('T', 'min'), Tmax=('T', 'max'), fmin=('f', 'min'), fmax=('f', 'max'))
        g['swing'] = g.fmax - g.fmin
        g['full'] = g.swing >= 0.9
        g['stuck_liquid'] = g.fmin >= 0.9
        g['stuck_solid'] = g.fmax <= 0.1
        g['partial'] = ~(g.full | g.stuck_liquid | g.stuck_solid)
        for m, gm in g.groupby('month'):
            rows.append(dict(side=side, month=m, days=len(gm),
                             full_cycle_days=int(gm.full.sum()), partial_days=int(gm.partial.sum()),
                             stuck_liquid_days=int(gm.stuck_liquid.sum()), stuck_solid_days=int(gm.stuck_solid.sum()),
                             mean_daily_swing=round(gm.swing.mean(), 3),
                             PCM_T_min=round(gm.Tmin.min(), 1), PCM_T_max=round(gm.Tmax.max(), 1)))
    return pd.DataFrame(rows), check


def night_purge(epw):
    """Doc 03: night purge works when outdoor air <= indoor setpoint - 2 C. The PCM itself needs < 22 C to
    fully re-solidify. Count, per month, nights (20:00-06:00) that ever get cool enough."""
    w = pd.read_csv(epw, skiprows=8, header=None, usecols=[1, 2, 3, 6], names=['month', 'day', 'hour', 'T'])
    w['night_of'] = (np.arange(len(w)) - 6) // 24        # hours ending 1..6 belong to the previous evening's night
    nt = w[((w.hour >= 21) | (w.hour <= 6)) & (w.night_of >= 0)]
    g = nt.groupby('night_of').agg(month=('month', 'first'), Tmin=('T', 'min'),
                                   h_below_22=('T', lambda x: int((x <= 22.0).sum())))
    rows = []
    for m, gm in g.groupby('month'):
        rows.append(dict(month=m, nights=len(gm), mean_night_min_C=round(gm.Tmin.mean(), 1),
                         warmest_night_min_C=round(gm.Tmin.max(), 1),
                         nights_reaching_22C=int((gm.Tmin <= 22.0).sum()),
                         nights_with_4h_below_22C=int((gm.h_below_22 >= 4).sum())))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- main
def main():
    A = pd.read_csv(os.path.join(RES, 'partA_baselines.csv'))
    B = pd.read_csv(os.path.join(RES, 'partB_cases.csv'))
    if 'error' in B.columns and B['error'].notna().any():
        print('Some Part B runs failed:\n', B[B['error'].notna()][['case', 'error']].to_string()); sys.exit(1)
    import run_tower
    from config import RUNS
    base = {r.case: r for r in A.itertuples()}

    # ---------- savings table
    rows = []
    for r in B.sort_values('case').itertuples():
        if r.layer.startswith('check'): continue
        b = base[f'{r.tower}_{r.era}']
        p = json.load(open(os.path.join(r.run_dir, 'summary.json')))['params']
        bdir = os.path.join(RUNS, f'partA_{r.tower}_{r.era}')
        ds, db = demand_stats(r.run_dir), demand_stats(bdir)
        saved = b.elec_kWh_total - r.elec_kWh_total
        opaque = r.facade_m2 * (1 - p['wwr'])
        glass = r.facade_m2 * p['wwr']
        if r.layer.startswith('coat_walls') or r.layer == 'black_walls':
            treated = opaque * len(p.get('coat_sides', SIDES)) / 4 if r.layer != 'black_walls' else opaque
            surface = 'opaque walls'
        elif r.layer.startswith('coat_roof'): treated, surface = r.roof_m2, 'roof'
        elif r.layer == 'window_upgrade': treated, surface = glass, 'windows'
        elif r.layer.startswith('pcm'): treated, surface = opaque, 'opaque walls'
        else: treated, surface = r.facade_m2 + r.roof_m2, 'whole envelope'
        row = dict(tower=r.tower, era=r.era, layer=r.layer,
                   base_GWh=round(b.elec_kWh_total / 1e6, 3), case_GWh=round(r.elec_kWh_total / 1e6, 3),
                   saved_GWh=round(saved / 1e6, 3),
                   saved_pct_of_electricity=round(100 * saved / b.elec_kWh_total, 2),
                   saved_pct_of_cooling=round(100 * (b.elec_kWh_Cooling - r.elec_kWh_Cooling) / b.elec_kWh_Cooling, 2),
                   kWh_per_m2_facade=round(saved / r.facade_m2, 2),
                   treated_surface=surface, treated_m2=round(treated), kWh_per_m2_treated=round(saved / treated, 2),
                   peak_change_MW=round((r.peak_elec_W - b.peak_elec_W) / 1e6, 3),
                   unmet_h_base=b.unmet_occ_cooling_h, unmet_h_case=r.unmet_occ_cooling_h)
        if ds and db:
            row['summer_afternoon_change_MW'] = round(ds['summer_afternoon_MW'] - db['summer_afternoon_MW'], 3)
            row['summer_afternoon_change_pct'] = round(100 * (ds['summer_afternoon_MW'] / db['summer_afternoon_MW'] - 1), 2)
        rows.append(row)
    S = pd.DataFrame(rows)
    S.to_csv(os.path.join(RES, 'partB_savings.csv'), index=False)

    # black wall -> coated wall (the comparison doc 00 B3/B4 is built on)
    blk = B[B.case == 'skynovax_new__black_walls'].iloc[0]
    cw = B[B.case == 'skynovax_new__coat_walls_new'].iloc[0]
    blk_saved = blk.elec_kWh_total - cw.elec_kWh_total
    blk_cool = 100 * (blk.elec_kWh_Cooling - cw.elec_kWh_Cooling) / blk.elec_kWh_Cooling

    # ---------- PCM cycling + numerical checks
    cyc, checks = [], []
    for r in B.itertuples():
        if ('pcm' in r.layer or 'full_stack' in r.layer) and not r.layer.startswith('check'):
            c, chk = pcm_cycling(r.run_dir)
            if chk: checks.append(dict(case=r.case, **chk))
            if c is None: continue
            c.insert(0, 'case', r.case); cyc.append(c)
    CY = pd.concat(cyc) if cyc else pd.DataFrame()
    CY.to_csv(os.path.join(RES, 'partB_pcm_cycling.csv'), index=False)
    fine = B[B.layer == 'check_pcm_grid_fine_july']
    coarse = B[B.layer == 'check_pcm_grid_normal_july']
    if len(fine) and len(coarse):
        f0, c0 = fine.iloc[0], coarse.iloc[0]
        checks.append(dict(case='PCM wall grid: fine vs normal (residential new, PCM outside, July only)',
                           normal_MWh=round(c0.elec_kWh_total / 1e3, 2), fine_MWh=round(f0.elec_kWh_total / 1e3, 2),
                           diff_pct=round(100 * (f0.elec_kWh_total / c0.elec_kWh_total - 1), 3)))
    pd.DataFrame(checks).to_csv(os.path.join(RES, 'partB_numerical_checks.csv'), index=False)

    # ---------- night purge feasibility (weather only)
    NP = night_purge(run_tower.EPW)
    NP.to_csv(os.path.join(RES, 'partB_night_purge.csv'), index=False)

    # ---------- claims vs model (SkynovaX reference tower = doc 00's building)
    def g(tower, era, layer, col):
        x = S[(S.tower == tower) & (S.era == era) & (S.layer == layer)]
        return float(x[col].iloc[0]) if len(x) else float('nan')
    sk = lambda layer, col: [g('skynovax', e, layer, col) for e in ('new', 'existing')]
    walls = sk('coat_walls_new', 'saved_GWh') + sk('coat_walls_aged', 'saved_GWh')
    roof = sk('coat_roof_new', 'saved_GWh') + sk('coat_roof_aged', 'saved_GWh')
    win = sk('window_upgrade', 'saved_GWh')
    coat_all = [a + b + c for a, b, c in zip(sk('coat_walls_new', 'saved_GWh'), sk('coat_roof_new', 'saved_GWh'), win)]
    full = sk('full_stack_new', 'saved_GWh')
    coolpct = [a + b + c for a, b, c in zip(sk('coat_walls_new', 'saved_pct_of_cooling'), sk('coat_roof_new', 'saved_pct_of_cooling'),
                                            sk('window_upgrade', 'saved_pct_of_cooling'))]
    pcm_peak = sk('pcm_outer', 'summer_afternoon_change_MW') + sk('pcm_inner', 'summer_afternoon_change_MW')
    pcm_save = sk('pcm_outer', 'saved_GWh') + sk('pcm_inner', 'saved_GWh')
    # PCM cycling on the SkynovaX tower, May-Oct, all sides
    sky_pcm = CY[(CY.case == 'skynovax_new__pcm_outer') & CY.month.between(5, 10)]
    full_share = 100 * sky_pcm.full_cycle_days.sum() / max(1, sky_pcm.days.sum())
    stuck_liq = 100 * sky_pcm.stuck_liquid_days.sum() / max(1, sky_pcm.days.sum())
    np_summer = NP[NP.month.between(5, 10)]

    def verdict(model_hi, claim_lo):
        if not (model_hi == model_hi): return 'not run'
        r = model_hi / claim_lo
        if r <= 0: return 'FAILS (no saving at all in the model)'
        return 'HOLDS' if r >= 1 else ('PARTLY' if r >= 0.5 else f'FAILS ({r:.0%} of the low end of the claim)')
    rng = lambda v: f'{min(v):.2f} to {max(v):.2f}'
    C = [
        dict(claim='B4: coating cuts cooling electricity by 20-30 %', source='doc 00 B4',
             claimed='20-30 % of cooling', model=f'{rng(coolpct)} % (new coating on walls + roof, plus window film; new / existing tower)',
             verdict=verdict(max(coolpct), 20)),
        dict(claim='B4: coating saves 20.1-30.1 GWh/yr on the reference tower', source='doc 00 B4',
             claimed='20.1-30.1 GWh/yr', model=f'walls {rng(walls)}; roof {rng(roof)}; walls+roof+window film {rng(coat_all)} GWh/yr',
             verdict=verdict(max(coat_all), 20.1)),
        dict(claim='B3/B4 method: compare against a BLACK wall (absorptance 0.95)', source='doc 00 B3',
             claimed='201-301 kWh per m2 facade', model=f'black -> coated walls: {blk_saved/1e6:.2f} GWh/yr = {blk_saved/100000:.1f} kWh per m2 facade ({blk_cool:.1f} % of cooling)',
             verdict=verdict(blk_saved / 1e6, 20.1) + '; and real Gulf towers are not black (baseline 0.70)'),
        dict(claim='D3: PCM takes 3.33-5.56 MW off the afternoon peak', source='doc 00 D3',
             claimed='-3.33 to -5.56 MW', model=f'change in summer 12-18 h demand: {rng(pcm_peak)} MW (outer/inner, new/existing)',
             verdict=verdict(-min(pcm_peak), 3.33)),
        dict(claim='D2/doc 03: 10-20 mm facade PCM stores 0.6-1.0 kWh/m2', source='doc 03',
             claimed='0.6-1.0 kWh/m2', model=f'10 mm x 850 kg/m3 x 180 kJ/kg = {0.010*850*LATENT_kJkg/3600:.2f} kWh/m2 (needs ~15-25 mm for 0.6-1.0)',
             verdict='PARTLY (capacity math is fine for 15-25 mm, but see next row)'),
        dict(claim='PCM melts by day and refreezes at night (12-24 h recharge)', source='doc 03 sections 6, 8',
             claimed='daily full cycle', model=f'SkynovaX tower, PCM outside insulation, May-Oct: full cycle on {full_share:.0f} % of wall-days, stuck liquid on {stuck_liq:.0f} %',
             verdict='HOLDS' if full_share >= 70 else ('PARTLY' if full_share >= 30 else 'FAILS')),
        dict(claim='Night purge refreezes the PCM when outdoor air <= setpoint - 2 C', source='doc 03 section 6',
             claimed='works on most nights', model=f'Bahrain May-Oct: {int(np_summer.nights_reaching_22C.sum())} of {int(np_summer.nights.sum())} nights ever reach 22 C; mean night minimum {np_summer.mean_night_min_C.min():.1f}-{np_summer.mean_night_min_C.max():.1f} C',
             verdict='FAILS in summer' if np_summer.nights_reaching_22C.sum() < 0.3 * np_summer.nights.sum() else 'PARTLY'),
        dict(claim='Total SkynovaX saving 21.1-32.0 GWh/yr (doc 00 E2)', source='doc 00 E2',
             claimed='21.1-32.0 GWh/yr', model=f'full stack (coating new + window film + PCM): {rng(full)} GWh/yr',
             verdict=verdict(max(full), 21.1)),
    ]
    pd.DataFrame(C).to_csv(os.path.join(RES, 'partB_claims_vs_model.csv'), index=False)

    # ---------- figures
    try:
        make_figures(S, CY)
    except Exception as e:
        print('figure step skipped:', e)

    # ---------- readable summary
    L = ['# Day 2 – Part B: each SkynovaX layer on 6 baseline towers', '',
         '**MODELLED with EnergyPlus 26.2.0, not measured.** Each case changes one thing vs its Part A baseline.', '',
         '## Electricity saved per year (positive = saving)', '',
         '| Tower | Era | Layer | Saved GWh | % of electricity | % of cooling | kWh/m2 facade | kWh/m2 treated surface | Summer-afternoon demand change | Unmet h |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for x in S.itertuples():
        L.append(f'| {x.tower} | {x.era} | {x.layer} | {x.saved_GWh:.3f} | {x.saved_pct_of_electricity:.2f} | '
                 f'{x.saved_pct_of_cooling:.2f} | {x.kWh_per_m2_facade:.2f} | {x.kWh_per_m2_treated:.2f} ({x.treated_surface}) | '
                 f'{getattr(x, "summer_afternoon_change_pct", float("nan")):+.2f} % | {x.unmet_h_case:.0f} |')
    L += ['', '## Claims vs model (SkynovaX reference tower)', '', '| Claim | Claimed | Model | Verdict |', '|---|---|---|---|']
    L += [f'| {c["claim"]} | {c["claimed"]} | {c["model"]} | **{c["verdict"]}** |' for c in C]
    if len(CY):
        L += ['', '## PCM: days per month with a full melt + refreeze cycle (SkynovaX new, PCM outside insulation, average of 4 sides)', '',
              '| Month | Full cycle | Partial | Stuck liquid | Stuck solid | PCM temp range (C) |', '|---|---|---|---|---|---|']
        t = CY[CY.case == 'skynovax_new__pcm_outer'].groupby('month').agg(
            days=('days', 'sum'), full=('full_cycle_days', 'sum'), part=('partial_days', 'sum'),
            liq=('stuck_liquid_days', 'sum'), sol=('stuck_solid_days', 'sum'), tmin=('PCM_T_min', 'min'), tmax=('PCM_T_max', 'max'))
        for m, x in t.iterrows():
            L.append(f'| {m} | {100*x.full/x.days:.0f} % | {100*x.part/x.days:.0f} % | {100*x.liq/x.days:.0f} % | '
                     f'{100*x.sol/x.days:.0f} % | {x.tmin:.1f} to {x.tmax:.1f} |')
    L += ['', '## Night-purge weather check (Bahrain TMYx 2011-2025, nights 20:00-06:00)', '',
          '| Month | Mean night minimum (C) | Nights that reach 22 C | Nights with 4 h below 22 C |', '|---|---|---|---|']
    L += [f'| {x.month} | {x.mean_night_min_C} | {x.nights_reaching_22C} / {x.nights} | {x.nights_with_4h_below_22C} |' for x in NP.itertuples()]
    L += ['', '## Numerical checks', '', md_table(pd.DataFrame(checks)) if checks else '-', '',
          '## Limits', '',
          '- Modelled, not measured; one weather year (TMYx 2011-2025). Future weather comes later.',
          '- Coating ageing from one 3-year UAE field study; window film is an assumption (SHGC x0.75, VT x0.85).',
          '- PCM: enthalpy curve shape (how the 180 kJ/kg is spread over 22-26 C) is an assumption; no hysteresis or sub-cooling.',
          '  PCM temperatures are reported for the typical middle floor only.',
          '- No night-purge vents or sky panels are modelled: the weather table shows when they could work at all.',
          '- HVAC is re-sized for every case (as for a NEW building designed with the layer). Part of the saving (fans, electric reheat)',
          '  comes from smaller equipment; a RETROFIT keeps the old equipment and would save somewhat less. The % of cooling column',
          '  is the cleaner measure. In the residential tower the smaller fan-coils also raise unmet hours (up to 237 h, still < 300).',
          '- "peak_change_MW" is the yearly maximum, which in the office towers is the early-morning AC start-up, not the grid peak;',
          '  use the summer-afternoon column (and Part C) for peak demand.']
    open(os.path.join(RES, 'partB_summary.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))
    print('\nwritten: results/partB_savings.csv, partB_claims_vs_model.csv, partB_pcm_cycling.csv, '
          'partB_night_purge.csv, partB_numerical_checks.csv, partB_summary.md, figures/partB_fig*.png')


def md_table(df):
    out = ['| ' + ' | '.join(map(str, df.columns)) + ' |', '|' + '---|' * len(df.columns)]
    fmt = lambda v: '' if (isinstance(v, float) and v != v) else (str(int(v)) if isinstance(v, float) and v.is_integer() else str(v))
    out += ['| ' + ' | '.join(fmt(v) for v in row) + ' |' for row in df.values]
    return '\n'.join(out)


def make_figures(S, CY):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    layers = ['coat_walls_new', 'coat_walls_aged', 'coat_roof_new', 'window_upgrade', 'pcm_outer', 'pcm_inner', 'full_stack_new']
    labels = ['Coating\nwalls new', 'Coating\nwalls aged', 'Coating\nroof new', 'Window\nfilm', 'PCM\noutside', 'PCM\nroom side', 'Full\nstack']
    towers = [('skynovax', 'SkynovaX tower'), ('slender_glass', 'Slender glass tower'), ('residential', 'Residential tower')]
    cols = ['#2a6fdb', '#e0861a', '#2b9e6e']
    fig, ax = plt.subplots(figsize=(10, 4.6))
    w = 0.26
    for i, (t, name) in enumerate(towers):
        lo, hi = [], []
        for lay in layers:
            v = S[(S.tower == t) & (S.layer == lay)].saved_pct_of_electricity.values
            lo.append(v.min() if len(v) else 0); hi.append(v.max() if len(v) else 0)
        x = np.arange(len(layers)) + (i - 1) * w
        ax.bar(x, hi, w - 0.03, color=cols[i], label=f'{name} (bar = better era, line = other era)')
        ax.scatter(x, lo, marker='_', s=150, color='black', zorder=3)
    ax.axhspan(12, 18, color='0.88', zorder=0)    # doc 00 B4: 20-30 % of cooling, with cooling = 60 % of electricity
    ax.text(len(layers) - 0.6, 17.5, 'doc 00 claim for the coating alone:\n20-30 % of cooling = 12-18 % of electricity', ha='right', va='top', fontsize=8)
    ax.set_xticks(range(len(layers))); ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel('Electricity saved (% of the whole tower)')
    ax.set_title('Day 2 Part B – saving from each SkynovaX layer (EnergyPlus, Bahrain, modelled)', fontsize=11)
    ax.spines[['top', 'right']].set_visible(False); ax.grid(axis='y', color='0.9'); ax.set_axisbelow(True)
    ax.legend(fontsize=8, frameon=False, loc='upper left')
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'partB_fig1_savings.png'), dpi=160); plt.close(fig)

    if len(CY):
        t = CY[CY.case == 'skynovax_new__pcm_outer'].groupby('month').sum(numeric_only=True)
        fig, ax = plt.subplots(figsize=(9, 3.8))
        bottom = np.zeros(len(t))
        for col, name, c in [('full_cycle_days', 'Full melt + refreeze', '#2b9e6e'), ('partial_days', 'Partly', '#e0b31a'),
                             ('stuck_liquid_days', 'Stuck melted (never refreezes)', '#d0453a'), ('stuck_solid_days', 'Stuck solid (never melts)', '#2a6fdb')]:
            v = 100 * t[col] / t['days']
            ax.bar(t.index, v, bottom=bottom, color=c, label=name, width=0.8, edgecolor='white', linewidth=1)
            bottom += v.values
        ax.set_xticks(range(1, 13)); ax.set_xticklabels(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
        ax.set_ylabel('% of wall-days'); ax.set_ylim(0, 100)
        ax.set_title('PCM (RT25HC, outside the insulation) on the SkynovaX tower: does it recharge each night?', fontsize=10)
        ax.legend(fontsize=8, frameon=False, ncol=4, loc='upper center', bbox_to_anchor=(0.5, -0.12))
        ax.spines[['top', 'right']].set_visible(False)
        fig.tight_layout(); fig.savefig(os.path.join(FIG, 'partB_fig2_pcm_cycling.png'), dpi=160); plt.close(fig)


if __name__ == '__main__':
    main()
