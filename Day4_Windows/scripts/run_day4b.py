"""
Day 4B sitting 1 - TRAINING RUNS for the learning model (plan: DAY4_PLAN.md section 8.1; agreed with Pratham 11-12 Dec 2026).

Each building in inputs/day4b_samples.csv is simulated 4 times (base / new glass x today / its future weather file),
with the Day 4A run engine (day4_runner.py). Resumable: finished runs are in results/day4b_runs.csv and are skipped
if you start again. Raw run folders go to ~/SkynovaX_runs (not backed up; can be re-made).

Usage:   python3 Day4_Windows/scripts/run_day4b.py            all buildings
         python3 Day4_Windows/scripts/run_day4b.py --first 2  only the first 2 buildings (8 runs, a quick test)
         python3 Day4_Windows/scripts/run_day4b.py --list     only print the job list
"""
import os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c
import day4_runner as R
import day4b_common as b4

SAMPLES = os.path.join(c.INPUTS, 'day4b_samples.csv')
OUT = os.path.join(c.RESULTS, 'day4b_runs.csv')
PREFIX = 'd4b'

if __name__ == '__main__':
    J, S = b4.jobs_from_samples(SAMPLES, PREFIX, '4b_lhs')
    if '--first' in sys.argv:
        k = int(sys.argv[sys.argv.index('--first') + 1])
        keep = set(S.sample_id[:k])
        J = [j for j in J if int(j['tower'][3:]) in keep]
    if '--list' in sys.argv:
        print(collections.Counter((j['climate'] == 'today', j['variant']) for j in J))
        print(f'{len(J)} runs')
        sys.exit()
    R.run_all(J, OUT, 'Day 4B training runs')
    print('\nwritten: Day4_Windows/results/day4b_runs.csv')
