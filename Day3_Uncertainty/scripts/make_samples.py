"""
Day 3 – make the Latin Hypercube samples (SALib, fixed seed) for the uncertainty runs.
Writes inputs/day3_samples_<tower>.csv. The files are committed, so run_day3.py always uses exactly these samples.
Usage:  python3 scripts/make_samples.py
"""
import os
import pandas as pd
from SALib.sample import latin

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
P = pd.read_csv(os.path.join(ROOT, 'inputs', 'day3_parameters.csv'))
N = {'skynovax': 120, 'slender_glass': 50, 'residential': 30}     # paired samples per tower (each = 2 simulations)
SEED = 20261203
USE = {'skynovax': 'office', 'slender_glass': 'office', 'residential': 'residential'}


def problem(tower):
    rows = []
    for name in dict.fromkeys(P.name):
        r = P[(P.name == name) & P.towers.isin([tower, USE[tower], 'all'])]
        assert len(r) == 1, (tower, name)
        rows.append(r.iloc[0])
    return dict(num_vars=len(rows), names=[r['name'] for r in rows], bounds=[[float(r.low), float(r.high)] for r in rows])


if __name__ == '__main__':
    for i, (tower, n) in enumerate(N.items()):
        pr = problem(tower)
        X = latin.sample(pr, n, seed=SEED + i)
        df = pd.DataFrame(X, columns=pr['names']).round(5)
        df.insert(0, 'sample_id', range(n))
        df.to_csv(os.path.join(ROOT, 'inputs', f'day3_samples_{tower}.csv'), index=False)
        print(tower, df.shape, 'min/max ok:', all(df[c].between(lo, hi).all() for c, (lo, hi) in zip(pr['names'], pr['bounds'])))
