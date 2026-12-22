"""WeatherTiming_Check/PLAN.md step 4 - EnergyPlus runs with the CORRECTED Bahrain weather copy (written 16 Dec 2026).
Nothing in the model changes except the weather file. Same code paths as the original runs:
  Day 2 set  (worker = EnergyPlus_Day2/scripts/run_partB.py 'one' logic): the 6 Part A baseline towers
             (SkynovaX, slender glass, residential x new, existing) + 3 main layers on each (coat_walls_new,
             window_upgrade, full_stack_new, settings imported from run_partB.LAYERS) + skynovax_new black_walls = 25 runs
  Day 4A set (runner = Day4_Windows/scripts/day4_runner.py): part b 'real products', Bahrain, today's weather, both towers:
             double tinted + double clear base, 8 films on each, 2 new-glass units = 40 runs (retrofit sizing as in Day 4A)
  Controls   2 runs with the ORIGINAL file (Day 2 skynovax_new baseline; Day 4A skynovax dual_tint base): must reproduce the
             committed results exactly, or no comparison is used.
Resumable: finished runs are skipped if started again.
Usage (from the SkynovaX folder):
  ~/skynovax-venv/bin/python WeatherTiming_Check/scripts/run_weather_timing.py --list
  ~/skynovax-venv/bin/python WeatherTiming_Check/scripts/run_weather_timing.py"""
import os, sys, csv, time
from multiprocessing import Pool, cpu_count
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SKY = os.path.dirname(ROOT)
for p in ('Day4_Windows/scripts', 'EnergyPlus_Day2/scripts', 'EnergyPlus_Day1/scripts'):
    sys.path.insert(0, os.path.join(SKY, p))
RES = os.path.join(ROOT, 'results'); os.makedirs(RES, exist_ok=True)
EPW_FIX = os.path.join(ROOT, 'weather', 'BHR_MU_Bahrain.Intl.AP.411500_TMYx.2011-2025_sunshift30.epw')
OUT2, OUT4 = os.path.join(RES, 'wt_day2_runs.csv'), os.path.join(RES, 'wt_day4a_runs.csv')
NPROC = min(cpu_count(), 12)
D2_LAYERS = ('coat_walls_new', 'window_upgrade', 'full_stack_new')
COLS2 = ['name', 'tower', 'era', 'layer', 'weather', 'elec_kWh_total', 'elec_kWh_Cooling', 'unmet_occ_cooling_h', 'runtime_s', 'weather_file', 'error']


def day2_jobs():
    import run_partB as B
    J = []
    for t in ('skynovax', 'slender_glass', 'residential'):
        for e in ('new', 'existing'):
            J.append((f'wt_d2_{t}_{e}__base', t, e, 'base', {}, 'corrected'))
            for lay in D2_LAYERS:
                J.append((f'wt_d2_{t}_{e}__{lay}', t, e, lay, dict(B.LAYERS[lay]), 'corrected'))
    J.append(('wt_d2_skynovax_new__black_walls', 'skynovax', 'new', 'black_walls', dict(wall_solar_abs=0.95), 'corrected'))
    J.append(('wt_ctrl_d2_skynovax_new__base', 'skynovax', 'new', 'base', {}, 'original'))
    return J


def day2_one(job):
    name, tower, era, layer, over, wx = job
    import run_tower, build_tower_model as btm
    p = btm.variant(tower, era); p.update(over)
    if wx == 'corrected': p['epw'] = EPW_FIX
    t0 = time.time(); row = dict(name=name, tower=tower, era=era, layer=layer, weather=wx)
    try:
        s, d = run_tower.run(name, **p)
        row.update({k: s.get(k, '') for k in ('elec_kWh_total', 'elec_kWh_Cooling', 'unmet_occ_cooling_h', 'weather_file')})
    except Exception as ex:
        row['error'] = (type(ex).__name__ + ': ' + str(ex))[:300]
    row['runtime_s'] = round(time.time() - t0, 1)
    return {k: row.get(k, '') for k in COLS2}


def day4_jobs():
    import run_day4a_main as M
    J = []
    for j in M.jobs():
        if j['study'] == 'b_products' and j['city'] == 'Bahrain' and j['climate'] == 'today':
            k = dict(j); k['p'] = dict(j['p']); k['p']['epw'] = EPW_FIX
            k['name'] = 'wt_' + j['name']
            if j.get('needs'): k['needs'] = 'wt_' + j['needs']
            J.append(k)
            if j['name'] == 'd4a_skynovax_bahrain_today_dual_tint__none':
                c = dict(j); c['p'] = dict(j['p']); c['name'] = 'wt_ctrl_' + j['name']; J.append(c)
    return J


def run_day2(J):
    done = set()
    if os.path.exists(OUT2):
        done = {r['name'] for r in csv.DictReader(open(OUT2)) if not r['error']}
    todo = [j for j in J if j[0] not in done]
    todo.sort(key=lambda j: 0 if 'full_stack' in j[0] else 1)        # slow finite-difference (PCM) runs first
    print(f'Day 2 set: {len(J)} runs, {len(J) - len(todo)} already done, {len(todo)} to run, {NPROC} at a time', flush=True)
    new = not os.path.exists(OUT2); t0 = time.time(); n = 0
    with open(OUT2, 'a', newline='') as fh, Pool(NPROC) as pool:
        w = csv.DictWriter(fh, fieldnames=COLS2)
        if new: w.writeheader()
        for r in pool.imap_unordered(day2_one, todo):
            n += 1; w.writerow(r); fh.flush(); el = (time.time() - t0) / 60
            print(f"[{n:2d}/{len(todo)}] {r['name']:44s} " + (f"ERROR {r['error'][:60]}" if r['error'] else f"{float(r['runtime_s']):5.0f}s") + f"  {el:5.1f} min so far", flush=True)


if __name__ == '__main__':
    assert os.path.exists(EPW_FIX), 'run make_corrected_epw.py first'
    J2, J4 = day2_jobs(), day4_jobs()
    if '--list' in sys.argv:
        print(f'Day 2 set : {len(J2)} runs'); [print('  ', j[0], '(' + j[5] + ' file)') for j in J2]
        print(f'Day 4A set: {len(J4)} runs'); [print('  ', j['name']) for j in J4]
        print(f'total {len(J2) + len(J4)} runs'); sys.exit()
    t0 = time.time()
    run_day2(J2)
    import day4_runner as R
    R.run_all(J4, OUT4, 'Day 4A set')
    print(f'all done in {(time.time() - t0) / 60:.1f} min. Next: ~/skynovax-venv/bin/python WeatherTiming_Check/scripts/analyse_weather_timing.py')
