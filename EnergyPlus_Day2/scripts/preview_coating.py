"""PREVIEW (not the full Day 2 test): coat the opaque walls only, solar absorptance 0.70 -> 0.30,
thermal emittance 0.90 -> 0.95 (doc 01/00: SRI 80-90 -> absorptance 0.28-0.35, emittance 0.95)."""
import os, sys, csv, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CASES = [(t, e) for t in ('skynovax', 'slender_glass') for e in ('new', 'existing')]
OUT = os.path.join(os.path.dirname(HERE), 'results')
def one(te):
    import run_tower, build_tower_model as btm
    p = btm.variant(*te); p.update(wall_solar_abs=0.30, wall_thermal_emit=0.95)
    s, d = run_tower.run(f'tower_{te[0]}_{te[1]}_coatwalls', **p)
    s['tower'], s['era'] = te
    return s
if __name__ == '__main__':
    with Pool(4) as pool: res = pool.map(one, CASES, chunksize=1)
    base = {(r['tower'], r['era']): r for r in csv.DictReader(open(os.path.join(OUT, 'towers_baseline.csv')))}
    rows = []
    for r in res:
        b = base[(r['tower'], r['era'])]
        dE = float(b['elec_kWh_total']) - r['elec_kWh_total']; dC = float(b['elec_kWh_Cooling']) - r['elec_kWh_Cooling']
        rows.append(dict(tower=r['tower'], era=r['era'], base_GWh=float(b['elec_kWh_total'])/1e6, coated_GWh=r['elec_kWh_total']/1e6,
                         saved_GWh=dE/1e6, saved_pct_total=100*dE/float(b['elec_kWh_total']),
                         cooling_saved_pct=100*dC/float(b['elec_kWh_Cooling']),
                         saved_kWh_per_m2_facade=dE/r['facade_m2'],
                         peak_saved_pct=100*(float(b['peak_elec_W'])-r['peak_elec_W'])/float(b['peak_elec_W'])))
    with open(os.path.join(OUT, 'preview_coating_walls.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for x in rows: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in x.items()})
