"""
Day 2 – Part A: the OFFICIAL baseline towers for all Day 2 tests (no SkynovaX layers).
  3 tower types (SkynovaX, slender glass office, residential) x 2 eras (new code, typical existing)
  + 2 numerical checks on the SkynovaX tower: timestep 6 vs 20 per hour, and CTF vs CondFD (the PCM solver).
All at 20 timesteps/hour, with furniture thermal mass (DOE/PNNL prototype values).
Runs on all CPU cores.   Usage:  python3 scripts/run_partA.py   ->  results/partA_baselines.csv
"""
import os, sys, csv, time
from multiprocessing import Pool, cpu_count
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(os.path.dirname(HERE), 'results'); os.makedirs(OUT, exist_ok=True)

CASES = [(f'{t}_{e}', t, e, {}) for t in ('skynovax', 'slender_glass', 'residential') for e in ('new', 'existing')]
CASES += [('check_skynovax_new_ts6', 'skynovax', 'new', dict(timestep=6)),
          ('check_skynovax_new_condfd', 'skynovax', 'new', dict(algorithm='ConductionFiniteDifference'))]

def one(case):
    name, tower, era, over = case
    import run_tower, build_tower_model as btm
    p = btm.variant(tower, era); p.update(over)
    t0 = time.time()
    try:
        s, d = run_tower.run('partA_' + name, **p)
    except Exception as e:
        return dict(case=name, error=str(e))
    s.update(case=name, tower=tower, era=era, runtime_s=round(time.time() - t0, 1))
    return s

if __name__ == '__main__':
    t0 = time.time()
    with Pool(min(len(CASES), cpu_count())) as pool:
        res = pool.map(one, CASES, chunksize=1)
    keys = []
    for r in res:
        keys += [k for k in r if k not in keys and k not in ('params', 'coil_design')]
    with open(os.path.join(OUT, 'partA_baselines.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore'); w.writeheader(); w.writerows(res)
    for r in res:
        if 'error' in r: print(r['case'], 'ERROR', r['error']); continue
        print(f"{r['case']:28s} EUI={r['EUI_kWh_m2']:6.1f}  total={r['elec_kWh_total']/1e6:6.2f} GWh  "
              f"unmet={r['unmet_occ_cooling_h']:5.0f}h  t={r['runtime_s']}s")
    print(f'all done in {time.time()-t0:.0f} s -> results/partA_baselines.csv')
