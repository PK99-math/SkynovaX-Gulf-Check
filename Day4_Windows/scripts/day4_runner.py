"""
SkynovaX Day 4 - shared run engine: one EnergyPlus tower run -> one result row; resumable parallel runs.
Same model and same steps as Days 2-3 (EnergyPlus_Day2/scripts/run_tower.py). Raw run folders go to ~/SkynovaX_runs.
"""
import os, sys, csv, time, glob, shutil
from multiprocessing import Pool, cpu_count
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c

NPROC = min(cpu_count(), 12)
COLS = ['name', 'study', 'tower', 'city', 'climate', 'variant', 'product', 'cool_sizing', 'runtime_s',
        'elec_kWh_total', 'elec_kWh_Cooling', 'elec_kWh_Fans', 'elec_kWh_Heating', 'elec_kWh_Interior Lighting',
        'elec_kWh_Interior Equipment', 'elec_kWh_Pumps', 'elec_kWh_Exterior Equipment', 'peak_elec_W',
        'unmet_occ_cooling_h', 'unmet_occ_heating_h', 'floor_m2', 'facade_m2', 'summer_aft_MW', 'summer_aft_cool_MW',
        'DA300', 'UDI_100_2000', 'UDI_over2000', 'DGI_over22',
        'DA300_S', 'DA300_E', 'DA300_N', 'DA300_W', 'DGI_over22_S', 'DGI_over22_E', 'DGI_over22_N', 'DGI_over22_W',
        'DA300_3m', 'UDI_100_2000_3m', 'UDI_over2000_3m', 'DGI_over22_3m', 'DGI_median', 'DGI_median_3m',
        'max_indoor_C', 'hours_indoor_over_35C', 'cut_max_operative_C', 'cut_max_wetbulb_C', 'cut_max_heat_index_C',
        'cut_zone_hours_over_35C_op',
        'weather_file', 'error']

# ASHRAE 90.1 Appendix G: unmet load hours may not exceed 300 h/yr; if they do, sizing ratios are raised step by step
# and the building re-simulated (ASHRAE interpretation IC 90.1-2007-03; PNNL practice). Used for SELF-SIZED cases only.
SIZING_LADDER = (1.15, 1.35, 1.60)
UNMET_LIMIT_H = 300


def _cleanup(d, keep_csv=False):
    keep = {'eplustbl.htm', 'eplusout.err', 'eplusout.eio', 'eplusmtr.csv'} | ({'eplusout.csv'} if keep_csv else set())
    shutil.rmtree(os.path.join(d, 'sizing'), ignore_errors=True)
    for x in ('expanded.idf', 'sizing_pass.idf', 'expandedidf.err'):
        if os.path.exists(os.path.join(d, x)): os.remove(os.path.join(d, x))
    for f in glob.glob(os.path.join(d, 'out', '*')):
        if os.path.basename(f) not in keep:
            os.remove(f) if os.path.isfile(f) else shutil.rmtree(f, ignore_errors=True)


def _indoor_extremes(d, outage=None):
    """Hottest zone-hour and hours with any zone above 35 C (today-sized AC facing future heat). With a power cut:
    hottest operative temperature and heat index during the cut, and zone-hours above 35 C operative."""
    import pandas as pd
    df = pd.read_csv(os.path.join(d, 'out', 'eplusout.csv')); df.columns = [x.strip() for x in df.columns]
    T = df[[x for x in df.columns if 'Zone Air Temperature' in x]]
    r = dict(max_indoor_C=float(T.max().max()), hours_indoor_over_35C=int((T > 35).any(axis=1).sum()))
    if outage:
        dt = df['Date/Time'].str.strip()
        mo = dt.str.slice(0, 2).astype(int); dy = dt.str.slice(3, 5).astype(int); hr = dt.str.slice(7, 9).astype(int)
        cut = (mo == outage['month']) & (dy == outage['day']) & (hr > outage['start_h']) & (hr <= outage['start_h'] + outage['hours'])
        op = df.loc[cut, [x for x in df.columns if 'Zone Operative Temperature' in x]]
        hi = df.loc[cut, [x for x in df.columns if 'Zone Heat Index' in x]]
        # wet-bulb (Stull 2011) per zone-hour from air temperature and humidity: the heat-stress limit of the human body
        # is set by wet-bulb (about 31 C in tests on young adults, Vecellio et al. 2022); the heat index formula is not
        # valid far above its table, so it is kept only as a secondary number
        zones = [x.split(':')[0] for x in df.columns if 'Zone Air Relative Humidity' in x]
        wb = max(float(c.wet_bulb_stull(df.loc[cut, f'{z}:Zone Air Temperature [C](Hourly)'],
                                        df.loc[cut, f'{z}:Zone Air Relative Humidity [%](Hourly)']).max()) for z in zones)
        r.update(cut_max_operative_C=float(op.max().max()), cut_max_wetbulb_C=wb, cut_max_heat_index_C=float(hi.max().max()),
                 cut_zone_hours_over_35C_op=int((op > 35).sum().sum()))
    return r


def run_one(job):
    """job: dict(name, study, tower, city, climate, variant, product, p=params, needs=baseline run name or None,
    size_rule=True/False). Returns one result row (dict)."""
    import run_tower
    import analyse_partB as ab
    from config import RUNS
    t0 = time.time()
    row = {k: job.get(k, '') for k in COLS}
    try:
        p = dict(job['p'])
        if job.get('needs'):
            p['hard_size_from'] = os.path.join(RUNS, job['needs'])
        ladder = [s for s in SIZING_LADDER if s >= p.get('cool_sizing', 1.15) - 1e-9] if job.get('size_rule') else [None]
        for cs in ladder:
            if cs is not None: p['cool_sizing'] = cs
            s, d = run_tower.run(job['name'], **p)
            if s.get('unmet_occ_cooling_h', 0) <= UNMET_LIMIT_H: break
        row['cool_sizing'] = p.get('cool_sizing', 1.15)
        for k in COLS:
            if k in s and k not in ('name',): row[k] = s[k]
        row['floor_m2'] = p['Lx'] * p['Ly'] * p['floors']
        ds = ab.demand_stats(d)
        row['summer_aft_MW'] = ds.get('summer_afternoon_MW', ''); row['summer_aft_cool_MW'] = ds.get('summer_afternoon_cooling_MW', '')
        row.update(c.daylight_metrics(d) if p.get('daylight_outputs') else {})
        row.update(_indoor_extremes(d, p.get('outage')))
        _cleanup(d, keep_csv=job.get('keep_csv', False))
    except Exception as e:
        row['error'] = (type(e).__name__ + ': ' + str(e))[:300]
    row['runtime_s'] = round(time.time() - t0, 1)
    return {k: row.get(k, '') for k in COLS}


def done_names(outcsv):
    import pandas as pd
    if not os.path.exists(outcsv): return set()
    df = pd.read_csv(outcsv)
    return set(df[df['error'].isna()].name)


def run_all(J, outcsv, label):
    """Run all jobs not yet finished; jobs with 'needs' wait until the baseline they need is done. Resumable."""
    import pandas as pd
    names = [j['name'] for j in J]
    assert len(names) == len(set(names)), 'duplicate run names'
    done = done_names(outcsv)
    todo = [j for j in J if j['name'] not in done]
    print(f'{label}: {len(J)} runs in total, {len(done & set(names))} already done, {len(todo)} to run, '
          f'{NPROC} at a time', flush=True)
    new = not os.path.exists(outcsv)
    t0, n, total = time.time(), 0, len(todo)
    with open(outcsv, 'a', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        if new: w.writeheader()
        while todo:
            ready = [j for j in todo if not j.get('needs') or j['needs'] in done]
            if not ready:
                print('remaining runs need baselines that failed:', [j['name'] for j in todo][:5]); break
            with Pool(NPROC) as pool:
                for r in pool.imap_unordered(run_one, ready):
                    n += 1; w.writerow(r); fh.flush()
                    if not r['error']: done.add(r['name'])
                    el = (time.time() - t0) / 60
                    print(f"[{n:3d}/{total}] {r['name']:46s} " +
                          (f"ERROR {r['error'][:70]}" if r['error'] else f"{float(r['runtime_s']):6.0f}s") +
                          f"   {el:5.1f} min so far, about {(total - n) * el / n:4.0f} min left", flush=True)
            todo = [j for j in todo if j not in ready]
    df = pd.read_csv(outcsv)
    last = df.drop_duplicates('name', keep='last')
    bad = last[last.error.notna() & last.name.isin(names)]
    print(f'{label}: finished in {(time.time() - t0) / 60:.1f} min; {len(bad)} errors' +
          (' (run the same command again to retry them)' if len(bad) else ''), flush=True)
    return last[last.name.isin(names)]
