"""WeatherTiming_Check/PLAN.md step 5 - compare savings with the original vs the corrected Bahrain weather file.
Written 16 Dec 2026 BEFORE any EnergyPlus run of this check (rule fixed in PLAN.md, approved by Pratham 15 Dec 20:59).

Controls first: the 2 runs with the ORIGINAL file must reproduce the committed results (total electricity within 0.001 %);
if not, STOP - no comparison is used.
Pairs (saving = (before - after) / before x 100, % of the building's electricity):
  Day 2 : 6 towers x (coat_walls_new, window_upgrade, full_stack_new) vs their Part A baseline (original numbers from
          EnergyPlus_Day2/results/partA_baselines.csv + partB_cases.csv); + SkynovaX new: black walls -> coat_walls_new
          (the doc 00 comparison).
  Day 4A: 2 towers x 8 films on double tinted and on double clear glass + 2 new-glass units vs their base
          (original numbers from Day4_Windows/results/day4a_runs.csv).
Decision rule: if every pair moves by <= 0.2 percentage points -> recorded as a known limit with these numbers;
otherwise Pratham decides whether more runs are needed. The claims-table rows that use these savings are then checked
against rule A by hand and listed in the summary (rating changes are reported, nothing is changed automatically).
Usage: ~/skynovax-venv/bin/python WeatherTiming_Check/scripts/analyse_weather_timing.py"""
import os, sys, pandas as pd, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SKY = os.path.dirname(ROOT)
RES = os.path.join(ROOT, 'results')
LIMIT_PP, CTRL_TOL_PCT = 0.2, 0.001
w2 = pd.read_csv(os.path.join(RES, 'wt_day2_runs.csv')).drop_duplicates('name', keep='last').set_index('name')
w4 = pd.read_csv(os.path.join(RES, 'wt_day4a_runs.csv')).drop_duplicates('name', keep='last').set_index('name')
bad = list(w2[w2['error'].notna()].index) + list(w4[w4['error'].notna()].index)
if bad: sys.exit(f'STOP: {len(bad)} runs have errors (run the run script again): {bad[:5]}')
A = pd.read_csv(os.path.join(SKY, 'EnergyPlus_Day2', 'results', 'partA_baselines.csv')).set_index('case')
B = pd.read_csv(os.path.join(SKY, 'EnergyPlus_Day2', 'results', 'partB_cases.csv')).set_index('case')
D = pd.read_csv(os.path.join(SKY, 'Day4_Windows', 'results', 'day4a_runs.csv')).drop_duplicates('name', keep='last').set_index('name')
E = 'elec_kWh_total'

# ---- controls
ctrl = [('Day 2 skynovax_new baseline', float(w2.loc['wt_ctrl_d2_skynovax_new__base', E]), float(A.loc['skynovax_new', E])),
        ('Day 4A skynovax dual_tint base', float(w4.loc['wt_ctrl_d4a_skynovax_bahrain_today_dual_tint__none', E]),
         float(D.loc['d4a_skynovax_bahrain_today_dual_tint__none', E]))]
C = pd.DataFrame([dict(control=n, rerun_kWh=a, committed_kWh=b, diff_pct=100 * (a / b - 1), passed=abs(100 * (a / b - 1)) <= CTRL_TOL_PCT) for n, a, b in ctrl])
C.to_csv(os.path.join(RES, 'weather_timing_controls.csv'), index=False); print(C.to_string(index=False))
if not C['passed'].all(): sys.exit('STOP: a control run does not reproduce the committed result - no comparison is used.')

# ---- pairs
rows = []
def pair(study, tower, label, b0, a0, b1, a1):
    s0, s1 = 100 * (b0 - a0) / b0, 100 * (b1 - a1) / b1
    rows.append(dict(study=study, tower=tower, change=label, saving_original_pct=s0, saving_corrected_pct=s1, delta_pp=s1 - s0,
                     before_original_GWh=b0 / 1e6, before_corrected_GWh=b1 / 1e6, before_change_pct=100 * (b1 / b0 - 1)))
for t in ('skynovax', 'slender_glass', 'residential'):
    for e in ('new', 'existing'):
        b0, b1 = float(A.loc[f'{t}_{e}', E]), float(w2.loc[f'wt_d2_{t}_{e}__base', E])
        for lay in ('coat_walls_new', 'window_upgrade', 'full_stack_new'):
            pair('Day 2', f'{t}_{e}', lay, b0, float(B.loc[f'{t}_{e}__{lay}', E]), b1, float(w2.loc[f'wt_d2_{t}_{e}__{lay}', E]))
pair('Day 2', 'skynovax_new', 'black walls -> coat_walls_new (doc 00 comparison)',
     float(B.loc['skynovax_new__black_walls', E]), float(B.loc['skynovax_new__coat_walls_new', E]),
     float(w2.loc['wt_d2_skynovax_new__black_walls', E]), float(w2.loc['wt_d2_skynovax_new__coat_walls_new', E]))
for n in w4.index:
    if n.startswith('wt_ctrl_') or n.endswith('__none'): continue
    orig = n[3:]; base = orig.split('__')[0] + '__none'
    if orig.endswith(('SNX6227', 'SN4023')): base = orig.rsplit('__', 1)[0] + '__none'
    pair('Day 4A', orig.split('_bahrain')[0][4:], orig.split('today_')[1], float(D.loc[base, E]), float(D.loc[orig, E]),
         float(w4.loc['wt_' + base, E]), float(w4.loc[n, E]))
P = pd.DataFrame(rows).round(4)
P.to_csv(os.path.join(RES, 'weather_timing_effect.csv'), index=False)
mx = P['delta_pp'].abs().max(); worst = P.loc[P['delta_pp'].abs().idxmax()]
verdict = 'WITHIN LIMIT -> record as a known limit' if mx <= LIMIT_PP else 'OVER LIMIT -> Pratham decides on more runs'
L = ['# Weather-file sun timing - effect on savings (corrected vs original Bahrain file)', '',
     f'Controls: {"PASS" if C["passed"].all() else "FAIL"} (original-file re-runs vs committed results; limit {CTRL_TOL_PCT} %).',
     f'Pairs compared: {len(P)}. Largest change in saving: {mx:.3f} percentage points ({worst.study} {worst.tower}, {worst.change}).',
     f'Decision rule (fixed 15 Dec): <= {LIMIT_PP} points for every pair -> **{verdict}**.',
     f'Before-case electricity change: {P.before_change_pct.min():.2f} to {P.before_change_pct.max():.2f} %.', '',
     '| study | tower | change | saving original % | saving corrected % | change (points) |', '|---|---|---|---|---|---|']
L += [f'| {r.study} | {r.tower} | {r.change} | {r.saving_original_pct:.3f} | {r.saving_corrected_pct:.3f} | {r.delta_pp:+.3f} |' for r in P.itertuples()]
open(os.path.join(RES, 'WEATHER_TIMING_RESULTS.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[:6]))
