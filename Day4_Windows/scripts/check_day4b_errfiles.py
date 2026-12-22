"""
Day 4B numerical check: read the EnergyPlus error file (eplusout.err) of every Day 4B run and count warnings and
severe errors, and whether warm-up converged. Very large floor plates can need more than 25 warm-up days for the
ground-floor core (a known EnergyPlus message; it only affects the first days of the year).
Writes results/day4b_errfile_check.csv.

Usage:  python3 Day4_Windows/scripts/check_day4b_errfiles.py [results csv ...]   (default: results/day4b_runs.csv)
"""
import os, re, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c
sys.path.insert(0, os.path.join(c.SKY, 'EnergyPlus_Day1', 'scripts'))
from config import RUNS


def read_err(name):
    f = os.path.join(RUNS, name, 'out', 'eplusout.err')
    if not os.path.exists(f):
        return dict(name=name, err_file=False)
    t = open(f, errors='replace').read()
    m = re.search(r'Completed Successfully-- (\d+) Warning; (\d+) Severe', t)
    warm = re.findall(r'did not converge after (\d+) warmup days', t)
    zones = sorted(set(re.findall(r'Zone="([^"]+)" did not converge', t)))
    return dict(name=name, err_file=True, completed=bool(m), warnings=int(m.group(1)) if m else None,
                severe=int(m.group(2)) if m else None, warmup_not_converged=len(warm) > 0, warmup_zones=' '.join(zones),
                other_severe=(int(m.group(2)) - len(warm)) if m else None)


if __name__ == '__main__':
    files = sys.argv[1:] or [os.path.join(c.RESULTS, 'day4b_runs.csv')]
    names = pd.concat([pd.read_csv(f) for f in files]).drop_duplicates('name', keep='last')
    names = names[names.error.isna()].name
    E = pd.DataFrame([read_err(n) for n in names])
    E.to_csv(os.path.join(c.RESULTS, 'day4b_errfile_check.csv'), index=False)
    print(f'{len(E)} runs; completed {int(E.completed.sum())}; warm-up not converged in {int(E.warmup_not_converged.sum())} '
          f'(zones: {sorted(set(" ".join(E.warmup_zones.fillna("")).split()))}); other severe errors: {int(E.other_severe.fillna(0).sum())}')
    print('written: Day4_Windows/results/day4b_errfile_check.csv')
