"""R4: salt dose before washing and pit-growth failure times - own code, different random seeds / exact methods.
Salt: rain days >= 1 mm per month (airport normals 1991-2020) as (a) Poisson count placed on random days (as stated),
(b) independent daily Bernoulli with p = mean days / days in month (different model). Longest dry spell -> chloride dose.
Pitting: exact median from a fine deterministic grid over n (0.2-0.6) and d5 (13.6-20 um) / t_plateau (4-6 yr),
plus a Monte Carlo with a different seed."""
import numpy as np, pandas as pd, os
OUT = os.path.join(os.path.dirname(__file__), '..')
RD = np.array([2.5, 1.9, 2.5, 1.3, 0.3, 0, 0, 0, 0, 0.2, 1.6, 2.3]); ML = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
rng = np.random.default_rng(12345)
def longest(days):
    days = np.unique(days)
    if len(days) == 0: return 365
    return np.diff(np.concatenate([days, [days[0] + 365]])).max()
N = 20000
start = np.concatenate([[0], np.cumsum(ML)[:-1]])
LA, LB = np.zeros(N), np.zeros(N)
p_day = np.repeat(RD / ML, ML)
for i in range(N):
    dd = []
    for m in range(12):
        dd += list(start[m] + rng.integers(0, ML[m], rng.poisson(RD[m])))
    LA[i] = longest(np.array(dd))
    LB[i] = longest(np.nonzero(rng.random(365) < p_day)[0])
res = []
for lab, L in (('Poisson count, random days (as script)', LA), ('daily Bernoulli (different model)', LB)):
    med, p90 = np.median(L), np.percentile(L, 90)
    res.append(dict(model=lab, median_longest_dry_days=med, p90_days=p90, likely_dose_ug_cm2_median=round(18 * med * 0.1, 1),
                    likely_dose_p90=round(18 * p90 * 0.1, 1)))
print(pd.DataFrame(res).to_string(index=False)); pd.DataFrame(res).to_csv(os.path.join(OUT, 'r4_salt.csv'), index=False)
print('unit check: 1 mg/m2 = 1000 ug / 10000 cm2 = %.2f ug/cm2' % (1000 / 10000))
# ---- pitting
def tf_power(crit, n, d5): return np.where(crit < 80, 5 * (crit / d5) ** (1 / n), np.inf)
def tf_plateau(crit, n, tp): return np.where(crit < 80, tp * (crit / 80) ** (1 / n), np.inf)
G = 801
n = np.linspace(0.2, 0.6, G); a = np.linspace(13.6, 20, G); tp = np.linspace(4, 6, G)
nn, aa = np.meshgrid(n, a); _, tt = np.meshgrid(n, tp)
rows = []
rng2 = np.random.default_rng(99)
nm, am_, tm = rng2.uniform(0.2, 0.6, 200000), rng2.uniform(13.6, 20, 200000), rng2.uniform(4, 6, 200000)
for wire, D in (('bad', 0.10), ('likely', 0.15), ('good', 0.25)):
    crit = 0.5 * D * 1000
    for case, f, x, xm in (('anchored power law', tf_power, aa, am_), ('severe-site plateau', tf_plateau, tt, tm)):
        g = f(crit, nn, x).ravel(); m = f(crit, nm, xm)
        rows.append(dict(case=case, wire=wire, fail_depth_um=crit, median_grid=np.round(np.median(g), 1), median_mc=np.round(np.median(m), 1),
                         P25_grid=round(float((g <= 25).mean()), 4), P15_grid=round(float((g <= 15).mean()), 4)))
df = pd.DataFrame(rows); print(df.to_string(index=False)); df.to_csv(os.path.join(OUT, 'r4_pitting.csv'), index=False)
# plateau case: failure state depends only on fail depth vs 80 um? check: max failure time when crit<80 is tp_max * 1 = 6 yr
print('plateau case, crit just below 80 um (79.9): max time to failure over grid = %.2f yr' % tf_plateau(79.9, nn, tt).max())
print('anchor check: 5.2 * 5**0.6 = %.2f um ; 80/96**0.6 = %.2f um' % (5.2 * 5 ** 0.6, 80 / 96 ** 0.6))
# Rule B
def state(med, p25): return 'survives' if (med > 25 and p25 < 0.10) else ('fails' if med < 15 else 'in between')
lk = df[df.wire == 'likely']
st = {r.case: state(r.median_grid, r.P25_grid) for r in lk.itertuples()}
print('rule B states:', st, '->', 'RIGHT' if set(st.values()) == {'survives'} else 'WRONG' if set(st.values()) == {'fails'} else 'PARTLY')
# Sensitivity of the W15 rating to wire diameter under rule B
for D in (0.10, 0.12, 0.15, 0.159, 0.16, 0.161, 0.18, 0.20, 0.25):
    crit = 0.5 * D * 1000
    s = []
    for f, x in ((tf_power, aa), (tf_plateau, tt)):
        g = f(crit, nn, x).ravel(); s.append(state(np.median(g), (g <= 25).mean()))
    print('wire %.3f mm: power law %s, plateau %s -> %s' % (D, s[0], s[1], 'RIGHT' if set(s) == {'survives'} else 'WRONG' if set(s) == {'fails'} else 'PARTLY'))
