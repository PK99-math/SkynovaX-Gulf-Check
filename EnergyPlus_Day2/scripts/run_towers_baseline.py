"""Day 2 step A: baseline towers (no SkynovaX layers yet). 2 tower types x 2 eras, in parallel.
Usage: python3 scripts/run_towers_baseline.py   -> results/towers_baseline.csv"""
import os, sys, csv, json, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CASES = [(t, e) for t in ('skynovax', 'slender_glass') for e in ('new', 'existing')]
OUT = os.path.join(os.path.dirname(HERE), 'results'); os.makedirs(OUT, exist_ok=True)

def one(te):
    import run_tower, build_tower_model as btm
    t0 = time.time()
    s, d = run_tower.run(f'tower_{te[0]}_{te[1]}', **btm.variant(*te))
    s['tower'], s['era'], s['runtime_s'] = te[0], te[1], round(time.time() - t0, 1)
    return s

if __name__ == '__main__':
    with Pool(len(CASES)) as pool:
        res = pool.map(one, CASES, chunksize=1)
    keys = [k for k in res[0] if k not in ('params', 'coil_design')]
    with open(os.path.join(OUT, 'towers_baseline.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore'); w.writeheader(); w.writerows(res)
    for r in res:
        print(f"{r['tower']:14s} {r['era']:9s} EUI={r['EUI_kWh_m2']:.1f} total={r['elec_kWh_total']/1e6:.1f} GWh unmet={r['unmet_occ_cooling_h']:.0f}h t={r['runtime_s']}s")
