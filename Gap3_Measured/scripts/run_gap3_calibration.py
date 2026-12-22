"""
Gap 3 step 1 - match the model's energy use to the measured level (GAP3_PLAN.md section 3; decisions 12 Dec 21:27).

For each tower (SkynovaX, slender glass) x route (L: equipment only; H: AC 24/7 + equipment) x target (250, 400 kWh/m2/yr):
Bahrain, today's weather, double tinted glass (the Day 4A base). Knob = plug-load density between 10.76 W/m2 and the cap
32.28 W/m2: run at 10.76; if not enough, run at the cap; then halve the interval; at most 5 EnergyPlus runs; accept within
+/- 5 % of the target. Each base building is sized for itself (ASHRAE 90.1 App. G unmet-hours ladder), as planned.
The 8 searches run side by side (one EnergyPlus run each at a time).

Writes results/gap3_calibration_runs.csv (every try) and results/gap3_calibration.csv (the chosen plug load per case).
Resumable: finished cases are skipped.
Usage:  python3 Gap3_Measured/scripts/run_gap3_calibration.py
"""
import os, sys, csv, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gap3_common as g

OUT_RUNS = os.path.join(g.RES, 'gap3_calibration_runs.csv')
OUT = os.path.join(g.RES, 'gap3_calibration.csv')
COLS = ['tower', 'route', 'target', 'plugs_W_m2', 'EUI_kWh_m2', 'status', 'tries', 'run_name', 'cool_sizing', 'unmet_occ_cooling_h', 'error']


def search(task):
    tower, route, target = task
    P = g.par(); tol = P['tol']; tries = []

    def run(plugs):
        name = f'g3cal_{tower}_{route}{int(target)}_p{plugs:.3f}'
        j = dict(name=name, study='g3_calibration', tower=tower, city='Bahrain', climate='today', variant='base',
                 product=g.BASE, p=g.params(tower, 'Bahrain', 'today', g.BASE, route, plugs), size_rule=True)
        r = g.R.run_one(j)
        r.update(route=route, target=target, plugs_W_m2=plugs, EUI_kWh_m2=g.eui(r) if not r['error'] else '')
        tries.append(r)
        return r

    def ok(r):
        return not r['error'] and abs(r['EUI_kWh_m2'] - target) <= tol * target

    lo, hi = P['lo'], P['cap']
    r = run(lo)
    if r['error']:
        return tries, dict(status='ERROR at 10.76', pick=r)
    if ok(r):
        return tries, dict(status='matched', pick=r)
    if r['EUI_kWh_m2'] > target * (1 + tol):
        return tries, dict(status='above target already at 10.76 W/m2 (knob cannot go lower)', pick=r)
    rh = run(hi)
    if rh['error']:
        return tries, dict(status='ERROR at cap', pick=r)
    if ok(rh):
        return tries, dict(status='matched', pick=rh)
    if rh['EUI_kWh_m2'] < target * (1 - tol):
        return tries, dict(status='cap reached, EUI below target', pick=rh)
    while len(tries) < P['max_tries']:
        mid = (lo + hi) / 2
        rm = run(mid)
        if rm['error']:
            break
        if ok(rm):
            return tries, dict(status='matched', pick=rm)
        if rm['EUI_kWh_m2'] < target:
            lo = mid
        else:
            hi = mid
    good = [t for t in tries if not t['error']]
    best = min(good, key=lambda t: abs(t['EUI_kWh_m2'] - target))
    return tries, dict(status=f'not within +/-{tol:.0%} after {len(tries)} runs (closest used)', pick=best)


def done_cases():
    if not os.path.exists(OUT):
        return set()
    return {(r['tower'], r['route'], float(r['target'])) for r in csv.DictReader(open(OUT)) if not r['status'].startswith('ERROR')}


if __name__ == '__main__':
    P = g.par()
    tasks = [(t, ro, tg) for t in g.TOWERS for ro in g.ROUTES for tg in P['targets']]
    done = done_cases()
    todo = [t for t in tasks if t not in done]
    print(f'Gap 3 calibration: {len(tasks)} cases, {len(tasks) - len(todo)} already done, {len(todo)} to search '
          f'(up to {P["max_tries"]} EnergyPlus runs each)', flush=True)
    t0 = time.time()
    new_runs = not os.path.exists(OUT_RUNS); new_out = not os.path.exists(OUT)
    with open(OUT_RUNS, 'a', newline='') as fr, open(OUT, 'a', newline='') as fo, Pool(min(8, max(1, len(todo)))) as pool:
        wr = csv.DictWriter(fr, fieldnames=['route', 'target', 'plugs_W_m2', 'EUI_kWh_m2'] + g.R.COLS, extrasaction='ignore')
        wo = csv.DictWriter(fo, fieldnames=COLS)
        if new_runs: wr.writeheader()
        if new_out: wo.writeheader()
        for (task, (tries, res)) in zip(todo, pool.imap(search, todo)):
            for t in tries:
                wr.writerow(t)
            pk = res['pick']
            wo.writerow(dict(tower=task[0], route=task[1], target=task[2], plugs_W_m2=pk['plugs_W_m2'],
                             EUI_kWh_m2=pk['EUI_kWh_m2'], status=res['status'], tries=len(tries), run_name=pk['name'],
                             cool_sizing=pk['cool_sizing'], unmet_occ_cooling_h=pk['unmet_occ_cooling_h'], error=pk['error']))
            fr.flush(); fo.flush()
            eu = f"{pk['EUI_kWh_m2']:.1f}" if pk['EUI_kWh_m2'] != '' else 'ERROR'
            print(f'{task[0]:13s} route {task[1]} target {task[2]:.0f}: plugs {pk["plugs_W_m2"]:.2f} W/m2 -> {eu} kWh/m2/yr  '
                  f'[{res["status"]}; {len(tries)} runs]   {(time.time() - t0) / 60:5.1f} min', flush=True)
    print('written: Gap3_Measured/results/gap3_calibration.csv (+ gap3_calibration_runs.csv)')
