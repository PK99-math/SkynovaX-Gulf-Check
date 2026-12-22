"""
Day 4B: plain summary of the EnergyPlus pairs themselves (no learning model): how much electricity the new window saves
across the 150 sampled towers, today and in their future climate. Reads results/day4b_pairs.csv (written by
analyse_day4b.py). Writes results/day4b_saving_summary.csv. Only the csv module is used, so any Python 3 can run it.
NOTE: the sampled windows are random (physically possible) glass changes, NOT real products - use Day 4A for products.

Usage:  python3 Day4_Windows/scripts/summarise_day4b_pairs.py
"""
import csv, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(os.path.dirname(HERE), 'results')


def pct(v, q):
    v = sorted(v); k = (len(v) - 1) * q; f = int(k); c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


rows = list(csv.DictReader(open(os.path.join(RES, 'day4b_pairs.csv'))))
out = []
for source in ('lhs', 'day4a'):
    for clim in ('all', 'today', 'future'):
        g = [r for r in rows if r['source'] == source and (clim == 'all' or (r['climate'] == 'today') == (clim == 'today'))]
        if not g:
            continue
        for t in ('saving_pct', 'base_EUI_kWh_m2'):
            v = [float(r[t]) for r in g]
            out.append(dict(source=source, climate=clim, output=t, n=len(v), min=min(v), P5=pct(v, .05), median=st.median(v),
                            P95=pct(v, .95), max=max(v), mean=st.mean(v), sd=st.pstdev(v)))
with open(os.path.join(RES, 'day4b_saving_summary.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader()
    for r in out:
        w.writerow({k: (round(x, 4) if isinstance(x, float) else x) for k, x in r.items()})
for r in out:
    print(r['source'], r['climate'], r['output'], r['n'], round(r['min'], 2), round(r['P5'], 2), round(r['median'], 2), round(r['P95'], 2), round(r['max'], 2))
print('written: Day4_Windows/results/day4b_saving_summary.csv')
