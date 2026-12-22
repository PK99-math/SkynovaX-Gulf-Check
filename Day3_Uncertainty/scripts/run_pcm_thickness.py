"""
Day 3 – PCM thickness check (closes a gap in the Day 3 plan: thickness was not varied).
Doc 03 claims 10-20 mm facade PCM. All earlier runs used 10 mm. Here: 20 mm, SkynovaX tower (new), CondFD 20/h,
outside the insulation and on the room side, with the original melting range (22-26 C) and the best Day 3 range (25-29 C),
plus one finer-grid twin of the best case (numerical check). Compared with the same no-PCM run as Day 3 study C.
Appends to results/day3_runs.csv (study 'C2', resumable) and writes results/day3_pcm_thickness.csv.
Usage:  python3 scripts/run_pcm_thickness.py      (about 15-20 min)
"""
import os, sys, csv, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pandas as pd
import run_day3 as r3

if __name__ == '__main__':
    import build_tower_model as btm
    base = btm.variant('skynovax', 'new'); base.update(algorithm='ConductionFiniteDifference', timestep=20)
    J = []
    for pos in ('outer', 'inner'):
        for sh in (0, 3):
            J.append(dict(name=f'd3C2_pcm_{pos}_{sh:02d}_20mm', study='C2', tower='skynovax', era='new', variant='pcm',
                          timestep=20, pcm_position=pos, pcm_shift_C=sh,
                          p=dict(base, pcm_position=pos, pcm_shift_C=float(sh), pcm_thick=0.020, pcm_outputs=True)))
    J.append(dict(name='d3C2_pcm_inner_03_20mm_finegrid', study='C2', tower='skynovax', era='new', variant='pcm',
                  timestep=20, pcm_position='inner', pcm_shift_C=3,
                  p=dict(base, pcm_position='inner', pcm_shift_C=3.0, pcm_thick=0.020, pcm_outputs=True, condfd_space_disc=0.5)))
    done = r3.done_names()
    todo = [j for j in J if j['name'] not in done]
    print(f'{len(todo)} runs to do (5 in total)', flush=True)
    t0 = time.time()
    with open(r3.OUTCSV, 'a', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=r3.COLS)
        with Pool(len(todo) or 1) as pool:
            for k, r in enumerate(pool.imap_unordered(r3.one, todo), 1):
                w.writerow(r); fh.flush()
                print(f"[{k}/{len(todo)}] {r['name']:36s} " + (f"ERROR {r['error'][:80]}" if r['error'] else f"{r['runtime_s']:.0f}s"), flush=True)
    R = pd.read_csv(r3.OUTCSV).drop_duplicates('name', keep='last')
    R = R[R.error.isna()]
    b = R[R.name == 'd3C_pcm_none'].iloc[0]
    T = R[R.name.isin([f'd3C_pcm_{p}_{s:02d}' for p in ('outer', 'inner') for s in (0, 3)]) | (R.study == 'C2')].copy()
    T['thickness_mm'] = T.name.str.contains('20mm').map({True: 20, False: 10})
    T['grid'] = T.name.str.contains('finegrid').map({True: 'fine (0.5)', False: 'normal (3)'})
    T['melting_range_C'] = T.pcm_shift_C.astype(float).map(lambda s: f'{22 + s:.0f}-{26 + s:.0f}')
    T['saved_pct_electricity'] = 100 * (b.elec_kWh_total - T.elec_kWh_total) / b.elec_kWh_total
    T['saved_GWh'] = (b.elec_kWh_total - T.elec_kWh_total) / 1e6
    T['summer_aft_cut_pct'] = 100 * (b.summer_aft_MW - T.summer_aft_MW) / b.summer_aft_MW
    T = T[['pcm_position', 'melting_range_C', 'thickness_mm', 'grid', 'saved_GWh', 'saved_pct_electricity', 'summer_aft_cut_pct',
           'pcm_full_cycle_pct_MayOct', 'pcm_stuck_melted_pct_MayOct']].sort_values(['pcm_position', 'melting_range_C', 'thickness_mm', 'grid'])
    T.round(4).to_csv(os.path.join(r3.RES, 'day3_pcm_thickness.csv'), index=False)
    print(T.round(3).to_string(index=False))
    print(f'done in {(time.time() - t0) / 60:.1f} min -> results/day3_pcm_thickness.csv')
