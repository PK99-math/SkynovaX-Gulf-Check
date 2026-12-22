"""
Day 2 – Part B: test each SkynovaX layer on the 6 baseline towers (3 tower types x new/existing).
Every case changes ONE thing vs the Part A baseline (except the 'full stack'), so any difference is caused by that layer.

Layer values (sources in inputs/inputs_and_sources_day2.csv):
  coating, new      : solar absorptance 0.30, thermal emittance 0.95   (doc 00 B1 / doc 01: SRI 80-90)
  coating, aged     : walls 0.47 (= reflectance 0.70 x 0.758 retention, UAE 3-yr study, 45-degree racks)
                      roof  0.52 (= 0.70 x 0.685 retention, UAE 3-yr study, 5-degree racks)
  window upgrade    : SHGC x 0.75, visible transmittance x 0.85        (ASSUMPTION: realistic clear spectrally
                      selective film/coating; a 'perfectly clear SRI 80+' window is not physically possible)
  PCM               : 10 mm shape-stabilised RT25HC composite (doc 03), outside the insulation ('outer', doc design)
                      or on the room side ('inner'); EnergyPlus conduction finite-difference solver
Usage:  python3 scripts/run_partB.py      -> results/partB_cases.csv  (then: python3 scripts/analyse_partB.py)
"""
import os, sys, csv, time
from multiprocessing import Pool, cpu_count
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(os.path.dirname(HERE), 'results'); os.makedirs(OUT, exist_ok=True)

NEW, AGED_WALL, AGED_ROOF = 0.30, 0.47, 0.52
NPROC = min(cpu_count(), 12)   # each run needs ~0.5-1 GB RAM; WSL gets about half the laptop's 24 GB
CFD = dict(algorithm='ConductionFiniteDifference')
LAYERS = {
    'coat_walls_new':     dict(coat_walls_abs=NEW),
    'coat_walls_aged':    dict(coat_walls_abs=AGED_WALL),
    'coat_walls_ESW_new': dict(coat_walls_abs=NEW, coat_sides=('S', 'E', 'W')),
    'coat_roof_new':      dict(coat_roof_abs=NEW),
    'coat_roof_aged':     dict(coat_roof_abs=AGED_ROOF),
    'window_upgrade':     dict(win_SHGC_mult=0.75, win_VT_mult=0.85),
    'pcm_outer':          dict(pcm_position='outer', pcm_outputs=True, **CFD),
    'pcm_inner':          dict(pcm_position='inner', pcm_outputs=True, **CFD),
    'full_stack_new':     dict(coat_walls_abs=NEW, coat_roof_abs=NEW, win_SHGC_mult=0.75, win_VT_mult=0.85,
                               pcm_position='outer', pcm_outputs=True, **CFD),
}
TOWERS = [(t, e) for t in ('skynovax', 'slender_glass', 'residential') for e in ('new', 'existing')]
CASES = [(f'{t}_{e}__{lay}', t, e, over) for (t, e) in TOWERS for lay, over in LAYERS.items()]
# reproduce the comparison used in doc 00 (B3): a BLACK wall (absorptance 0.95) as the 'before' case
CASES.append(('skynovax_new__black_walls', 'skynovax', 'new', dict(wall_solar_abs=0.95)))
# numerical check: the PCM result must not depend on how finely the wall is split into nodes.
# Space-discretisation constant 3 (normal) vs 0.25 (fine: 46 wall nodes, 3 of them in the 10 mm PCM instead of 2).
# The fine grid is slow, so both runs cover July only (the month that matters most).
for tag, C in (('normal', 3.0), ('fine', 0.25)):
    CASES.append((f'residential_new__check_pcm_grid_{tag}_july', 'residential', 'new',
                  dict(pcm_position='outer', pcm_outputs=True, condfd_space_disc=C, run_period=(7, 1, 7, 31), **CFD)))

def one(case):
    name, tower, era, over = case
    import run_tower, build_tower_model as btm
    p = btm.variant(tower, era); p.update(over)
    t0 = time.time()
    try:
        s, d = run_tower.run('partB_' + name, **p)
    except Exception as e:
        return dict(case=name, error=str(e))
    s.update(case=name, tower=tower, era=era, layer=name.split('__')[1], runtime_s=round(time.time() - t0, 1), run_dir=d)
    return s

if __name__ == '__main__':
    t0 = time.time()
    # slow finite-difference (PCM) cases first so the cores stay busy to the end
    todo = sorted(CASES, key=lambda c: 'algorithm' not in c[3])
    print(f'{len(todo)} simulations, {NPROC} at a time ...', flush=True)
    res = []
    with Pool(NPROC) as pool:
        for r in pool.imap_unordered(one, todo):
            res.append(r)
            print(f"[{len(res):2d}/{len(todo)}] {r['case']:42s} " +
                  (f"ERROR {r['error']}" if 'error' in r else f"EUI={r['EUI_kWh_m2']:6.1f} t={r['runtime_s']}s"), flush=True)
    keys = []
    for r in res:
        keys += [k for k in r if k not in keys and k not in ('params', 'coil_design')]
    with open(os.path.join(OUT, 'partB_cases.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore'); w.writeheader()
        w.writerows(sorted(res, key=lambda r: r['case']))
    print(f'all done in {(time.time()-t0)/60:.1f} min -> results/partB_cases.csv')
