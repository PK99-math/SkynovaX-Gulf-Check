"""
Gap 3 - EXPLANATION of the result (written 13 Dec 2026 17:30, AFTER the results; changes no rule and no result).
1. The robustness share without the 12 slender-tower 'L250' comparisons, which are the Day 4A tower unchanged
   (announced in NOTES_LOG.md before step B).
2. Where the electricity goes (kWh per m2 of floor): base and Prestige 40 Exterior, cooling / fans / heating (= electric
   reheat in the VAV boxes) / pumps, median over the 6 cities, matched towers vs Day 4A. Shows WHY the saving changes.
Only the csv module is used. Writes results/gap3_explain_share.csv and results/gap3_explain_enduse.csv.
Usage:  python3 Gap3_Measured/scripts/explain_gap3.py
"""
import csv, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); G3 = os.path.dirname(HERE); SKY = os.path.dirname(G3)
RES = os.path.join(G3, 'results')
C = list(csv.DictReader(open(os.path.join(RES, 'gap3_comparison.csv'))))
H = [r for r in C if r['product'] in ('PR70X', 'PR40X')]
H2 = [r for r in H if not (r['tower'] == 'slender_glass' and r['route'] == 'L' and r['target'] == '250')]
ok = lambda R: sum(abs(float(r['delta_pct_points'])) <= 0.5 for r in R)
with open(os.path.join(RES, 'gap3_explain_share.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['comparisons', 'n', 'within_0.5_points', 'share'])
    w.writerow(['all 96 (the pre-registered rule)', len(H), ok(H), round(ok(H) / len(H), 4)])
    w.writerow(['without the 12 slender L250 (= Day 4A tower)', len(H2), ok(H2), round(ok(H2) / len(H2), 4)])
G = {r['name']: r for r in csv.DictReader(open(os.path.join(RES, 'gap3_runs.csv')))}
A = {r['name']: r for r in csv.DictReader(open(os.path.join(SKY, 'Day4_Windows', 'results', 'day4a_runs.csv')))}
USES = ['Cooling', 'Fans', 'Heating', 'Pumps', 'Interior Equipment']
CITIES = ['bahrain', 'doha', 'dubai', 'kuwait', 'muscat', 'riyadh']
rows = []
cases = [('day4a', t, '', '') for t in ('skynovax', 'slender_glass')] + \
        [(f'{ro}{tg}', t, ro, tg) for t in ('skynovax', 'slender_glass') for ro in ('L', 'H') for tg in ('250', '400')]
for label, tower, ro, tg in cases:
    for use in USES:
        base, film = [], []
        for city in CITIES:
            if label == 'day4a':
                b, f = A[f'd4a_{tower}_{city}_today_dual_tint__none'], A[f'd4a_{tower}_{city}_today_dual_tint__PR40X']
            else:
                b, f = G[f'g3_{tower}_{label}_{city}_none'], G[f'g3_{tower}_{label}_{city}_PR40X']
            base.append(float(b[f'elec_kWh_{use}']) / float(b['floor_m2'])); film.append(float(f[f'elec_kWh_{use}']) / float(f['floor_m2']))
        rows.append(dict(case=label, tower=tower, end_use=use, base_kWh_m2=round(st.median(base), 2),
                         with_PR40X_kWh_m2=round(st.median(film), 2), change_kWh_m2=round(st.median([f - b for f, b in zip(film, base)]), 2)))
with open(os.path.join(RES, 'gap3_explain_enduse.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    if r['end_use'] in ('Cooling', 'Heating', 'Fans'):
        print(f"{r['case']:6s} {r['tower']:13s} {r['end_use']:8s} base {r['base_kWh_m2']:7.2f}  film change {r['change_kWh_m2']:+6.2f}")
print(open(os.path.join(RES, 'gap3_explain_share.csv')).read())
print('written: gap3_explain_share.csv, gap3_explain_enduse.csv')
