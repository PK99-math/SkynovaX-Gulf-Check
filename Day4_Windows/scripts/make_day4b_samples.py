"""
Day 4B - Latin Hypercube samples of buildings and windows (SALib 1.5.1, fixed seed) for the training runs.
Ranges and sources: inputs/day4b_parameters.csv. Writes inputs/day4b_samples.csv (committed to git, so the runs
always use exactly these samples). Also writes the physical building of each sample, so it can be checked by eye.

Usage:  python3 Day4_Windows/scripts/make_day4b_samples.py [N]        (default N = 150 buildings = 600 runs)
"""
import os, sys
import pandas as pd
from SALib.sample import latin
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c
import day4b_common as b4

SEED = 20261212


def make(n, seed=SEED, out=os.path.join(c.INPUTS, 'day4b_samples.csv')):
    P = b4.ranges()
    names = b4.sampled_names()
    pr = dict(num_vars=len(names), names=names, bounds=[[float(P.loc[k, 'low']), float(P.loc[k, 'high'])] for k in names])
    X = latin.sample(pr, n, seed=seed)
    S = pd.DataFrame(X, columns=names).round(5)
    S.insert(0, 'sample_id', range(n))
    S.to_csv(out, index=False)
    B = pd.DataFrame([dict(sample_id=r['sample_id'], **b4.to_building(r)) for r in S.to_dict('records')])
    B.round(4).to_csv(out.replace('.csv', '_buildings.csv'), index=False)
    return S, B


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    S, B = make(n)
    print(f'{n} buildings written: Day4_Windows/inputs/day4b_samples.csv (+ _buildings.csv)')
    print('buildings per city:', B.city.value_counts().sort_index().to_dict())
    print('air system:', B.vav_reheat.value_counts().to_dict())
    print('future files:', B.future.value_counts().sort_index().to_dict())
    print(f'new SHGC {B.new_SHGC.min():.3f}-{B.new_SHGC.max():.3f}, new VT {B.new_VT.min():.3f}-{B.new_VT.max():.3f}, '
          f'new LSG max {B.new_LSG.max():.2f} (limit 2.5), VT capped at 0.80 in {int((B.new_VT >= 0.7999).sum())} samples')
