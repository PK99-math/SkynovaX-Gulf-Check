"""
Day 4B numerical check: the 3 runs whose error file said 'warm-up did not converge after 25 days'
(day4b_errfile_check.csv) are run again with up to 50 warm-up days, everything else identical, under new names (_wu50).
The yearly electricity and unmet hours are compared with the original runs. The originals are not touched.
Writes results/day4b_warmup_check.csv.

Usage:  python3 Day4_Windows/scripts/check_day4b_warmup.py      (3 runs, about 4-5 min)
"""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c
import day4_runner as R
import day4b_common as b4
import check_day4b_errfiles as E
from config import RUNS as RUNS_DIR

SAMPLES = os.path.join(c.INPUTS, 'day4b_samples.csv')
RUNS = os.path.join(c.RESULTS, 'day4b_runs.csv')
OUT_RUNS = os.path.join(c.RESULTS, 'day4b_warmup_runs.csv')
OUT = os.path.join(c.RESULTS, 'day4b_warmup_check.csv')

if __name__ == '__main__':
    err = pd.read_csv(os.path.join(c.RESULTS, 'day4b_errfile_check.csv'))
    bad = set(err[err.warmup_not_converged == True].name)
    J0, _ = b4.jobs_from_samples(SAMPLES, 'd4b', '4b_lhs')
    J = []
    for j in J0:
        if j['name'] in bad:
            j = dict(j); j['p'] = dict(j['p'], max_warmup=50); j['name'] = j['name'] + '_wu50'; j['study'] = '4b_warmup50'
            if j.get('needs'):                # keep the ORIGINAL today base run as sizing reference (retrofit sizing)
                j['p']['hard_size_from'] = os.path.join(RUNS_DIR, j.pop('needs'))
            J.append(j)
    assert len(J) == len(bad), (len(J), bad)
    new = R.run_all(J, OUT_RUNS, 'Day 4B warm-up check').set_index('name')
    orig = pd.read_csv(RUNS).drop_duplicates('name', keep='last').set_index('name')
    rows = []
    for n in sorted(bad):
        a, b = orig.loc[n], new.loc[n + '_wu50']
        e = E.read_err(n + '_wu50')
        rows.append(dict(run=n, elec_kWh_25days=float(a.elec_kWh_total), elec_kWh_50days=float(b.elec_kWh_total),
                         elec_change_pct=100 * (float(b.elec_kWh_total) / float(a.elec_kWh_total) - 1),
                         unmet_h_25days=float(a.unmet_occ_cooling_h), unmet_h_50days=float(b.unmet_occ_cooling_h),
                         converged_with_50=not e.get('warmup_not_converged', True)))
    D = pd.DataFrame(rows); D.to_csv(OUT, index=False)
    print(D.to_string(index=False)); print('written: Day4_Windows/results/day4b_warmup_check.csv')
