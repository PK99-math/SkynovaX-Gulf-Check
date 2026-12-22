"""
Day 2 – Part C: POWER CUT on the hottest workday.

For each of the 6 baseline towers, with and without each SkynovaX layer, the grid fails for 8 hours
(12:00-20:00) on the hottest workday of the Bahrain weather year. During the cut the AC (chiller, fans, fan-coils),
lights, plugs and lifts are off; people STAY inside (worst case). We measure how hot the rooms get.
(The hottest-day PEAK DEMAND part of Part C needs no new runs: analyse_partC.py reads it from the Part A/B runs.)

Each run covers 18-26 July (7 days of normal operation first, so the walls and floors start at a realistic temperature).
Layer values are exactly those of Part B (imported from run_partB.py).

Extra check: the baseline towers again with 10x zone-air moisture capacitance (furniture, carpets and walls soak up
some moisture; EnergyPlus's default ignores this, which can over-state the humidity rise and so the heat index).

Usage:  python3 scripts/run_partC.py   -> results/partC_cases.csv   (then: python3 scripts/analyse_partC.py)
"""
import os, sys, csv, time, datetime as dt
from multiprocessing import Pool, cpu_count
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(os.path.dirname(HERE), 'results'); os.makedirs(OUT, exist_ok=True)
from run_partB import LAYERS, TOWERS
NPROC = min(cpu_count(), 12)

CUT_START_H, CUT_HOURS = 12, 8


def hottest_workday():
    """Hottest Sun-Thu day (highest daily max, then highest daily mean) in the weather file, Jan 1 = Sunday."""
    import run_tower
    rows = {}
    for line in open(run_tower.EPW).read().splitlines()[8:]:
        f = line.split(',')
        m, d, T = int(f[1]), int(f[2]), float(f[6])
        rows.setdefault((m, d), []).append(T)
    best = max(((max(v), sum(v) / len(v), k) for k, v in rows.items()
                if dt.date(2017, *k).weekday() in (6, 0, 1, 2, 3)))   # Sun..Thu
    return best[2], best[0], best[1]


(M, D), TMAX, TMEAN = hottest_workday()
OUTAGE = dict(month=M, day=D, start_h=CUT_START_H, hours=CUT_HOURS)
START = dt.date(2017, M, D) - dt.timedelta(days=7)
RUN_PERIOD = (START.month, START.day, M, D + 1)

VARS = {'baseline': {}}
for lay in ('coat_walls_new', 'coat_roof_new', 'window_upgrade', 'pcm_outer', 'pcm_inner', 'full_stack_new'):
    v = dict(LAYERS[lay]); v.pop('pcm_outputs', None); VARS[lay] = v
CASES = [(f'{t}_{e}__{lay}', t, e, dict(over, outage=OUTAGE, run_period=RUN_PERIOD))
         for (t, e) in TOWERS for lay, over in VARS.items()]
CASES += [(f'{t}_{e}__check_humidity_cap10', t, e, dict(outage=OUTAGE, run_period=RUN_PERIOD, humidity_cap_mult=10.0))
          for (t, e) in TOWERS]


def one(case):
    name, tower, era, over = case
    import run_tower, build_tower_model as btm
    p = btm.variant(tower, era); p.update(over)
    t0 = time.time()
    try:
        s, d = run_tower.run('partC_' + name, **p)
    except Exception as e:
        return dict(case=name, error=str(e))
    s.update(case=name, tower=tower, era=era, layer=name.split('__')[1], runtime_s=round(time.time() - t0, 1), run_dir=d,
             cut_date=f'{M:02d}/{D:02d}', cut_start_h=CUT_START_H, cut_hours=CUT_HOURS)
    return s


if __name__ == '__main__':
    t0 = time.time()
    print(f'Power cut on {D}/{M} (hottest workday: max {TMAX:.1f} C, daily mean {TMEAN:.1f} C), '
          f'{CUT_START_H}:00-{CUT_START_H + CUT_HOURS}:00', flush=True)
    todo = sorted(CASES, key=lambda c: 'algorithm' not in c[3])
    print(f'{len(todo)} short simulations, {NPROC} at a time ...', flush=True)
    res = []
    with Pool(NPROC) as pool:
        for r in pool.imap_unordered(one, todo):
            res.append(r)
            print(f"[{len(res):2d}/{len(todo)}] {r['case']:44s} " + (f"ERROR {r['error']}" if 'error' in r else f"t={r['runtime_s']}s"), flush=True)
    keys = []
    for r in res:
        keys += [k for k in r if k not in keys and k not in ('params', 'coil_design')]
    with open(os.path.join(OUT, 'partC_cases.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore'); w.writeheader()
        w.writerows(sorted(res, key=lambda r: r['case']))
    print(f'all done in {(time.time()-t0)/60:.1f} min -> results/partC_cases.csv')
