"""
Gap 3 extra check - analysis (GAP3_PLAN.md section 9). Only the csv module.
For each route-H tower (SkynovaX / slender x H250 / H400) and, for context, the Day 4A towers:
% electricity saving of Prestige 70 Ext., Prestige 40 Ext. and SN 40/23 (median, min, max of 6 cities), WITH electric
reheat vs WITHOUT (cooling-only boxes); base energy use; unmet cooling hours; end-use change for Prestige 40 Ext.
Writes results/gap3_noreheat_summary.csv, results/gap3_noreheat_enduse.csv, results/GAP3_NOREHEAT.md.
Usage:  python3 Gap3_Measured/scripts/analyse_gap3_noreheat.py [runs.csv]   (optional path = test with other data)
"""
import csv, os, sys, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); G3 = os.path.dirname(HERE); SKY = os.path.dirname(G3)
RES = os.path.join(G3, 'results')
NR_PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, 'gap3_noreheat_runs.csv')
def last(path):
    D = {}
    for r in csv.DictReader(open(path)):
        D[r['name']] = r                      # last row per name wins (resumed runs)
    return D
NR, G, A = last(NR_PATH), last(os.path.join(RES, 'gap3_runs.csv')), last(os.path.join(SKY, 'Day4_Windows', 'results', 'day4a_runs.csv'))
CITIES = ['bahrain', 'doha', 'dubai', 'kuwait', 'muscat', 'riyadh']
PRODS = ['dual_tint__PR70X', 'dual_tint__PR40X', 'new_glass__SN4023']
short = lambda pid: pid.split('__')[1]
bad = [n for n, r in NR.items() if r.get('error')]
assert not bad, f'runs with errors: {bad[:5]}'
def name(src, tower, case, city, pid):
    if src == 'nr': return f'g3nr_{tower}_{case}_{city}_{short(pid)}'
    if src == 'g3': return f'g3_{tower}_{case}_{city}_{short(pid)}'
    if src == 'd4a': return f'd4a_{tower}_{city}_today_dual_tint__{short(pid)}'   # Day 4A run names (as analyse_gap3.py)
    if src == 'd4ae': return f'd4ae_{tower}_{city}_today_dual_tint__{short(pid)}'
SRC = {'nr': NR, 'g3': G, 'd4a': A, 'd4ae': A}
CASES = [('AC 24/7, ~250', 'H250', 'g3', 'nr'), ('AC 24/7, high', 'H400', 'g3', 'nr'), ('Day 4A model', '', 'd4a', 'd4ae')]
eui = lambda r: float(r['elec_kWh_total']) / float(r['floor_m2'])
summ, enduse = [], []
for tower in ('skynovax', 'slender_glass'):
    for label, case, s_with, s_without in CASES:
        for reheat, src in (('electric reheat', s_with), ('cooling-only', s_without)):
            D = SRC[src]
            bases = [D[name(src, tower, case, c, 'dual_tint__none')] for c in CITIES]
            row = dict(tower=tower, case=label, air_boxes=reheat, source=src,
                       base_EUI_kWh_m2=round(st.median(eui(b) for b in bases), 1),
                       max_unmet_cooling_h=max(float(b['unmet_occ_cooling_h']) for b in bases))
            for pid in PRODS:
                sv = [100 * (1 - eui(D[name(src, tower, case, c, pid)]) / eui(b)) for c, b in zip(CITIES, bases)]
                row[f'{short(pid)}_pct_median'] = round(st.median(sv), 2)
                row[f'{short(pid)}_pct_min'] = round(min(sv), 2); row[f'{short(pid)}_pct_max'] = round(max(sv), 2)
            summ.append(row)
            for use in ('Cooling', 'Fans', 'Heating', 'Pumps'):
                ch = [(float(D[name(src, tower, case, c, 'dual_tint__PR40X')][f'elec_kWh_{use}']) - float(b[f'elec_kWh_{use}']))
                      / float(b['floor_m2']) for c, b in zip(CITIES, bases)]
                bb = [float(b[f'elec_kWh_{use}']) / float(b['floor_m2']) for b in bases]
                enduse.append(dict(tower=tower, case=label, air_boxes=reheat, end_use=use, base_kWh_m2=round(st.median(bb), 2),
                                   PR40X_change_kWh_m2=round(st.median(ch), 2)))
for fn, rows in (('gap3_noreheat_summary.csv', summ), ('gap3_noreheat_enduse.csv', enduse)):
    with open(os.path.join(RES, fn), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
L = ['# Gap 3 extra check - cooling-only air boxes (modelled, EnergyPlus 26.2.0)', '',
     f'Source of the new runs: {os.path.relpath(NR_PATH, SKY)} ({len(NR)} runs, 0 errors). Plan: GAP3_PLAN.md section 9.',
     'Film saving = % of yearly electricity, median (min-max) of 6 cities. Does NOT change the gap 3 verdict (NOT ROBUST).', '',
     '| Tower | Case | Air boxes | Base energy use | Prestige 70 Ext. | Prestige 40 Ext. | SN 40/23 | max unmet cooling h |',
     '|---|---|---|---|---|---|---|---|']
for r in summ:
    f = lambda k: f"{r[k+'_pct_median']} ({r[k+'_pct_min']} to {r[k+'_pct_max']})"
    L.append(f"| {r['tower']} | {r['case']} | {r['air_boxes']} | {r['base_EUI_kWh_m2']} | {f('PR70X')} | {f('PR40X')} | {f('SN4023')} | {r['max_unmet_cooling_h']} |")
L += ['', 'End-use change with Prestige 40 Ext. (kWh per m2 of floor per year, median of 6 cities): results/gap3_noreheat_enduse.csv']
open(os.path.join(RES, 'GAP3_NOREHEAT.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L)); print('written: gap3_noreheat_summary.csv, gap3_noreheat_enduse.csv, GAP3_NOREHEAT.md')
