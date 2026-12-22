"""
Day 3 – uncertainty runs (EnergyPlus 26.2.0, Bahrain TMYx). Four studies:

  A  LHS uncertainty: for every sample (inputs/day3_samples_<tower>.csv) the tower is simulated twice,
     WITHOUT SkynovaX and WITH the realistic SkynovaX stack (coating walls + roof + window film; PCM left out because
     Day 2 showed it does nothing in Bahrain). Each run is sized for its own design (new-building view).
  B  Timestep check: the first 10 SkynovaX-tower samples again at 20 time steps per hour (A uses 6).
  C  PCM melting-point search: SkynovaX tower (new), PCM outside / room side, melting range moved up by 0-12 C (CondFD, 20/h).
  D  Retrofit check: 6 Day-2 towers, SkynovaX stack added to an EXISTING building that keeps its old zone air flows and
     chiller (vs re-sized as in Day 2).

Resumable: finished runs are listed in results/day3_runs.csv and skipped if you start the script again.
Bulky EnergyPlus files are deleted after each run (summary table, errors, eio and hourly meters are kept).
Usage:  python3 scripts/run_day3.py            (about 2-3 h on 12 cores)
        python3 scripts/run_day3.py --list     (only print the job list)
"""
import os, sys, csv, time, json, shutil, glob
from multiprocessing import Pool, cpu_count
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SKY = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(SKY, 'EnergyPlus_Day2', 'scripts'))
import pandas as pd
RES = os.path.join(ROOT, 'results'); os.makedirs(RES, exist_ok=True)
OUTCSV = os.path.join(RES, 'day3_runs.csv')
NPROC = min(cpu_count(), 12)
TOWERS = ('skynovax', 'slender_glass', 'residential')
# the realistic SkynovaX stack used for the Day 2 values (study D) - same numbers as Day 2 Part B
STACK_D2 = dict(coat_walls_abs=0.30, coat_roof_abs=0.30, win_SHGC_mult=0.75, win_VT_mult=0.85)
COLS = ['name', 'study', 'tower', 'era', 'sample_id', 'variant', 'timestep', 'pcm_position', 'pcm_shift_C', 'runtime_s',
        'elec_kWh_total', 'elec_kWh_Cooling', 'elec_kWh_Fans', 'elec_kWh_Heating', 'elec_kWh_Interior Lighting',
        'elec_kWh_Interior Equipment', 'elec_kWh_Pumps', 'peak_elec_W', 'unmet_occ_cooling_h', 'facade_m2', 'roof_m2',
        'summer_aft_MW', 'summer_aft_cool_MW', 'pcm_full_cycle_pct_MayOct', 'pcm_stuck_melted_pct_MayOct', 'error']


def sample_params(tower, row, variant, timestep=6):
    import build_tower_model as btm
    p = btm.variant(tower, 'new')
    p['timestep'] = timestep
    if p['use'] == 'residential':
        p['res_clg_C'] = row.clg_setpoint
    else:
        p['clg_setpoint_occ'] = row.clg_setpoint
    p['plugs_W_m2'] *= row.plug_mult
    p['lights_W_m2'] *= row.light_mult
    p['m2_per_person'] /= row.occ_mult
    for k in ('infil_mult', 'chiller_COP', 'wall_insul_m', 'win_SHGC', 'wwr', 'wall_solar_abs', 'roof_solar_abs'):
        p[k] = float(getattr(row, k))
    if variant == 'stack':
        for k in ('coat_walls_abs', 'coat_walls_emit', 'coat_roof_abs', 'win_SHGC_mult', 'win_VT_mult'):
            p[k] = float(getattr(row, k))
    return p


def jobs():
    import build_tower_model as btm
    J = []
    # C: PCM melting-point search (slowest first)
    base = btm.variant('skynovax', 'new'); base.update(algorithm='ConductionFiniteDifference', timestep=20)
    J.append(dict(name='d3C_pcm_none', study='C', tower='skynovax', era='new', variant='no_pcm', timestep=20, p=dict(base)))
    for pos in ('outer', 'inner'):
        for sh in (0, 3, 6, 9, 12):
            p = dict(base, pcm_position=pos, pcm_shift_C=float(sh), pcm_outputs=True)
            J.append(dict(name=f'd3C_pcm_{pos}_{sh:02d}', study='C', tower='skynovax', era='new', variant='pcm',
                          timestep=20, pcm_position=pos, pcm_shift_C=sh, p=p))
    # B: timestep check
    S = pd.read_csv(os.path.join(ROOT, 'inputs', 'day3_samples_skynovax.csv'))
    for row in S.head(10).itertuples():
        for var in ('base', 'stack'):
            J.append(dict(name=f'd3B_skynovax_{row.sample_id:03d}_{var}_ts20', study='B', tower='skynovax', era='sample',
                          sample_id=row.sample_id, variant=var, timestep=20, p=sample_params('skynovax', row, var, 20)))
    # A: LHS uncertainty (residential first: slowest)
    for tower in ('residential', 'skynovax', 'slender_glass'):
        S = pd.read_csv(os.path.join(ROOT, 'inputs', f'day3_samples_{tower}.csv'))
        for row in S.itertuples():
            for var in ('base', 'stack'):
                J.append(dict(name=f'd3A_{tower}_{row.sample_id:03d}_{var}', study='A', tower=tower, era='sample',
                              sample_id=row.sample_id, variant=var, timestep=6, p=sample_params(tower, row, var)))
    # D: retrofit check (phase 2 needs the 'base' runs first)
    for tower in TOWERS:
        for era in ('new', 'existing'):
            p = btm.variant(tower, era); p['timestep'] = 6
            J.append(dict(name=f'd3D_{tower}_{era}_base', study='D', tower=tower, era=era, variant='base', timestep=6, p=dict(p)))
            J.append(dict(name=f'd3D_{tower}_{era}_stack_resized', study='D', tower=tower, era=era, variant='stack_resized',
                          timestep=6, p=dict(p, **STACK_D2)))
            J.append(dict(name=f'd3D_{tower}_{era}_stack_retrofit', study='D', tower=tower, era=era, variant='stack_retrofit',
                          timestep=6, needs=f'd3D_{tower}_{era}_base', p=dict(p, **STACK_D2)))
    return J


def pcm_cycle_stats(run_dir, shift):
    """Share of May-Oct wall-days with a full melt+refreeze cycle / stuck melted (same method as Day 2, curve shifted)."""
    sys.path.insert(0, os.path.join(SKY, 'EnergyPlus_Day2', 'scripts'))
    import numpy as np
    import analyse_partB as ab
    rng = ab.pcm_node_range(run_dir)
    d = pd.read_csv(os.path.join(run_dir, 'out', 'eplusout.csv')); d.columns = [c.strip() for c in d.columns]
    month = d['Date/Time'].str.strip().str.slice(0, 2).astype(int).values
    day = d['Date/Time'].str.strip().str.slice(0, 5).values
    full = stuck = n = 0
    for side in ab.SIDES:
        cols = [f'M_PERIM_{side}_EXTWALL:CondFD Phase Change Node Temperature {k} [C](Hourly)' for k in range(rng[0], rng[1] + 1)]
        T = d[cols].mean(axis=1).values
        f = np.interp(T, [t + shift for t in ab.MELT_T], ab.MELT_F)
        g = pd.DataFrame(dict(m=month, day=day, f=f)).groupby('day').agg(m=('m', 'first'), lo=('f', 'min'), hi=('f', 'max'))
        g = g[g.m.between(5, 10)]
        full += int(((g.hi - g.lo) >= 0.9).sum()); stuck += int((g.lo >= 0.9).sum()); n += len(g)
    return 100 * full / n, 100 * stuck / n


def cleanup(d):
    keep = {'eplustbl.htm', 'eplusout.err', 'eplusout.eio', 'eplusmtr.csv'}
    for x in ('sizing', ):
        shutil.rmtree(os.path.join(d, x), ignore_errors=True)
    for x in ('expanded.idf', 'sizing_pass.idf', 'expandedidf.err'):
        if os.path.exists(os.path.join(d, x)): os.remove(os.path.join(d, x))
    for f in glob.glob(os.path.join(d, 'out', '*')):
        if os.path.basename(f) not in keep:
            os.remove(f) if os.path.isfile(f) else shutil.rmtree(f, ignore_errors=True)


def one(job):
    import run_tower
    import analyse_partB as ab
    from config import RUNS
    t0 = time.time()
    row = {k: job.get(k, '') for k in COLS}
    try:
        p = dict(job['p'])
        if job.get('needs'):
            p['hard_size_from'] = os.path.join(RUNS, job['needs'])
        s, d = run_tower.run(job['name'], **p)
        for k in COLS:
            if k in s: row[k] = s[k]
        ds = ab.demand_stats(d)
        row['summer_aft_MW'] = ds.get('summer_afternoon_MW', ''); row['summer_aft_cool_MW'] = ds.get('summer_afternoon_cooling_MW', '')
        if job.get('variant') == 'pcm':
            row['pcm_full_cycle_pct_MayOct'], row['pcm_stuck_melted_pct_MayOct'] = pcm_cycle_stats(d, job['pcm_shift_C'])
        cleanup(d)
    except Exception as e:
        row['error'] = str(e)[:300]
    row['runtime_s'] = round(time.time() - t0, 1)
    return row


def done_names():
    if not os.path.exists(OUTCSV): return set()
    df = pd.read_csv(OUTCSV)
    return set(df[df['error'].isna()].name)


if __name__ == '__main__':
    J = jobs()
    if '--list' in sys.argv:
        print(pd.Series([j['study'] for j in J]).value_counts().sort_index().to_string(), '\ntotal', len(J)); sys.exit()
    done = done_names()
    todo1 = [j for j in J if j['name'] not in done and not j.get('needs')]
    todo2 = [j for j in J if j['name'] not in done and j.get('needs')]
    print(f'{len(J)} runs in total, {len(done)} already done, {len(todo1) + len(todo2)} to run, {NPROC} at a time', flush=True)
    new = not os.path.exists(OUTCSV)
    t0, n = time.time(), 0
    with open(OUTCSV, 'a', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        if new: w.writeheader()
        for phase in (todo1, todo2):
            if not phase: continue
            with Pool(NPROC) as pool:
                for r in pool.imap_unordered(one, phase):
                    n += 1; w.writerow(r); fh.flush()
                    el = (time.time() - t0) / 60
                    left = (len(todo1) + len(todo2) - n) * el / n
                    print(f"[{n:3d}/{len(todo1) + len(todo2)}] {r['name']:42s} " +
                          (f"ERROR {r['error'][:80]}" if r['error'] else f"{r['runtime_s']:6.0f}s") +
                          f"   elapsed {el:5.1f} min, about {left:5.0f} min left", flush=True)
    df = pd.read_csv(OUTCSV)
    bad = df[df.error.notna()]
    print(f'all done in {(time.time() - t0) / 60:.1f} min; {len(bad)} errors' + (' (run the script again to retry them)' if len(bad) else ''))
