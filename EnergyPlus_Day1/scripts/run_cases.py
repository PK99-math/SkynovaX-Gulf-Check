"""
Day 1 batch runs: numerical checks + preliminary one-at-a-time sensitivity.
Runs in parallel on all CPU cores. Results -> results/day1_cases.csv

Usage:  python run_cases.py            (all cases)
        python run_cases.py numerics   (only numerical checks)
"""
import os, sys, json, csv, time
from multiprocessing import Pool, cpu_count
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import OUT

NUMERICS = {
    'base':            {},
    'base_repeat':     {},                                   # same inputs -> must give identical numbers
    'ts4':             dict(timestep=4),
    'ts12':            dict(timestep=12),
    'ts20':            dict(timestep=20),
    'warmup_long':     dict(min_warmup=20, max_warmup=50),
    'ctf_ts20':        dict(timestep=20),                    # reference for the CondFD comparison
    'condfd_ts20':     dict(timestep=20, algorithm='ConductionFiniteDifference'),
    'condfd_ts20_fine':dict(timestep=20, algorithm='ConductionFiniteDifference', condfd_space_disc=1.0),
    'no_monthly_dd':   dict(monthly_design_days=False),
}
SENS = {
    'plugs_low':       dict(plugs_W_m2=5.38),        # -33%
    'plugs_high':      dict(plugs_W_m2=10.76),       # DOE 2004 reference large office (1.0 W/ft2)
    'lights_high':     dict(lights_W_m2=10.76),      # DOE 2004 reference (pre-LED)
    'wwr_30':          dict(wwr=0.30),
    'wwr_60':          dict(wwr=0.60),
    'shgc_040':        dict(win_SHGC=0.40),
    'wall_abs_050':    dict(wall_solar_abs=0.50),
    'wall_abs_090':    dict(wall_solar_abs=0.90),
    'infil_x0.5':      dict(infil_mult=0.5),
    'infil_x2':        dict(infil_mult=2.0),
    'dense_10m2pp':    dict(m2_per_person=10.0),
    'setpoint_22.5':   dict(clg_setpoint_occ=22.5),
    'water_cooled':    dict(chiller_cond='WaterCooled', chiller_type='ElectricCentrifugalChiller', chiller_COP=6.28),
    'economizer':      dict(economizer='DifferentialDryBulb'),
    'no_daylighting':  dict(daylighting=False),
    'bundle_bad':      dict(plugs_W_m2=10.76, lights_W_m2=10.76, win_SHGC=0.40, clg_setpoint_occ=22.5,
                            infil_mult=2.0, wall_solar_abs=0.90, daylighting=False),
}
SENS['bundle_good'] = dict(plugs_W_m2=5.38, chiller_cond='WaterCooled', chiller_type='ElectricCentrifugalChiller',
                           chiller_COP=6.28, economizer='DifferentialDryBulb', infil_mult=0.5, wall_solar_abs=0.50)

def _one(item):
    name, over = item
    import run_model
    t0 = time.time()
    try:
        s, d = run_model.run('day1_' + name, **over)
        s['case'] = name; s['runtime_s'] = round(time.time() - t0, 1)
        # warm-up days actually used (from .eio)
        eio = open(os.path.join(d, 'out', 'eplusout.eio')).read()
        wu = [l for l in eio.splitlines() if l.startswith(' Environment:WarmupDays') or l.startswith('Environment:WarmupDays')]
        s['warmup_days_used'] = ';'.join(x.split(',')[-1].strip() for x in wu)
        return s
    except Exception as e:
        return {'case': name, 'error': str(e)}

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    cases = {}
    if which in ('all', 'numerics'): cases.update(NUMERICS)
    if which in ('all', 'sens'): cases.update(SENS)
    if which not in ('all', 'sens', 'numerics'):
        allc = dict(NUMERICS); allc.update(SENS)
        cases = {k: allc[k] for k in which.split(',')}
        which = 'rerun'
    with Pool(max(1, cpu_count())) as pool:
        res = pool.map(_one, list(cases.items()), chunksize=1)
    keys = []
    for r in res:
        for k in r:
            if k not in keys and k not in ('params',): keys.append(k)
    path = os.path.join(OUT, f'day1_cases_{which}.csv')
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore'); w.writeheader()
        for r in res:
            r = {k: (json.dumps(v) if isinstance(v, dict) else v) for k, v in r.items()}
            w.writerow(r)
    print('wrote', path)
    for r in res:
        print(r.get('case'), r.get('error') or f"EUI={r['EUI_kWh_m2']:.2f} unmet={r['unmet_occ_cooling_h']:.0f}h t={r['runtime_s']}s")
