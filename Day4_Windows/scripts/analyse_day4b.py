"""
Day 4B step 4B.2 - learning models, tested against the PRE-REGISTERED pass/fail rules (DAY4_PLAN.md section 8.4).

No LLM makes any number here: every model learns only from our own EnergyPlus pairs and is tested against them.
Model settings are fixed in this file BEFORE any result is seen (no tuning on the test data).

Data:  training/test = Day 4B Latin Hypercube pairs (results/day4b_runs.csv + inputs/day4b_samples.csv,
       + active-learning rounds if present) and Day 4A pairs (results/day4a_runs.csv, parts a, b, e).
       Day 3 pairs (Day3_Uncertainty/results/day3_pairs.csv) = CHECK SET ONLY, never used for training.
Pass/fail is judged ONLY on held-out Day 4B Latin Hypercube buildings (agreed 12 Dec); Day 4A scores are reported apart.
Split (RUN_PLAN_4B.md): grouped 5-fold cross-validation repeated 3 times; pass/fail = mean over the repeats.

Writes (all in Day4_Windows/results/):
  day4b_pairs.csv            the training table (one row per pair, inputs + outputs)
  day4b_models.csv           every model: cross-validated and leave-one-city-out errors
  day4b_loco.csv             leave-one-city-out error per city, adopted model
  day4b_physics_rules.csv    physics-rule violation rates, every model
  day4b_learning_curve.csv   error vs amount of training data, adopted model
  day4b_coverage.csv         90 % prediction-interval coverage
  day4b_adopted_intervals.csv 95 % bootstrap intervals of the adopted model's error + Day 4A held-out score
  day4b_other_targets.csv    accuracy for the other outputs (resilience, demand, daylight, glare)
  day4b_day3_check.csv       Day 3 check set (out of domain - context only)
  day4b_checks.csv           every pre-registered rule: value, limit, PASS/FAIL, what happens next
  day4b_adopted.json         the adopted model and settings (used by sitting 2)
  DAY4B_MODELS.md            plain summary

Usage:  python Day4_Windows/scripts/analyse_day4b.py       (run with the venv python: ~/skynovax-venv/bin/python)
"""
import os, sys, json, glob, time, warnings
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c
import day4b_common as b4

warnings.filterwarnings('ignore', category=UserWarning)
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import RidgeCV
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel
from sklearn.exceptions import ConvergenceWarning
warnings.filterwarnings('ignore', category=ConvergenceWarning)

RES = c.RESULTS
SEED = 20261212
NFOLD = 5
NREP = 3          # repeated grouped CV: 3 different random 5-way splits (RUN_PLAN_4B.md, fixed 12 Dec 15:30)
NBOOT = 1000      # bootstrap resamples of whole buildings for the 95 % intervals
BUILD = ['plate_m', 'wwr', 'clg_setpoint', 'plug_mult', 'light_mult', 'occ_mult', 'infil_mult', 'chiller_COP',
         'wall_insul_m', 'wall_solar_abs', 'roof_solar_abs', 'reheat']
GLASS = ['base_U', 'base_SHGC', 'base_VT', 'new_U', 'new_SHGC', 'new_VT']
WEATHER = ['w_CDD18_3', 'w_JJA_mean_daily_max_C', 'w_JJA_mean_w_g_per_kg', 'w_GHI_kWh_m2', 'w_DNI_kWh_m2',
           'w_DHI_kWh_m2', 'w_mean_DB_C', 'H_vert_kWh_m2', 'DH24_kKh']
FEATURES = BUILD + GLASS + WEATHER
MONO = {'new_SHGC': -1, 'base_SHGC': +1}          # physics: lower new SHGC / higher old SHGC never lowers the saving
TARGET = 'saving_pct'
OTHER = {'unmet_new_h': 'cooling hours not met with the new glass (resilience)', 'peak_cut_pct': 'summer-afternoon demand cut, %',
         'DA300_3m_new': 'daylight at 3 m, % of work hours >= 300 lux', 'DGI_median_new': 'median glare index'}
# physics direction for the other outputs (used only by the constrained model): more solar gain -> more unmet hours;
# more light through the glass -> more daylight and more glare
MONO_BY_TARGET = {TARGET: MONO, 'peak_cut_pct': MONO, 'unmet_new_h': {'new_SHGC': +1},
                  'DA300_3m_new': {'new_VT': +1}, 'DGI_median_new': {'new_VT': +1}}
TOL = 0.01                                          # a physics-rule step counts as broken only if it moves > 0.01 points


# ------------------------------------------------------------------ data
def load_pairs():
    parts = []
    for samples, runs, prefix in [(os.path.join(c.INPUTS, 'day4b_samples.csv'), os.path.join(RES, 'day4b_runs.csv'), 'd4b')] + \
            [(f, f.replace(c.INPUTS, RES).replace('_samples.csv', '_runs.csv'), os.path.basename(f).split('_samples')[0])
             for f in sorted(glob.glob(os.path.join(c.INPUTS, 'd4bal*_samples.csv')))]:
        if os.path.exists(runs):
            parts.append(b4.lhs_pairs(pd.read_csv(runs), pd.read_csv(samples), prefix))
    lhs = pd.concat(parts, ignore_index=True)
    lhs['source'] = 'lhs'
    a4 = b4.day4a_pairs(pd.read_csv(os.path.join(RES, 'day4a_runs.csv')))
    df = pd.concat([lhs, a4], ignore_index=True)
    df = b4.add_weather(df)
    phys = pd.read_csv(os.path.join(RES, 'day4b_weather_physics.csv'))
    df = df.merge(phys[['city', 'climate', 'H_vert_kWh_m2', 'DH24_kKh']], on=['city', 'climate'], how='left', validate='many_to_one')
    df['reheat'] = (df.vav_reheat == 'Electric').astype(float)
    df['phys_kWh_m2'] = physics_estimate(df)
    assert df[FEATURES + [TARGET]].notna().all().all(), df[FEATURES + [TARGET]].isna().sum()
    return df


def physics_estimate(df):
    """U1: electricity saved per m2 of floor from a hand calculation - solar heat kept out (change in SHGC x glass share
    x sun on the facade) + conduction (change in U x glass share x degree-hours above 24 C), turned into electricity by
    the chiller COP, spread over the floor area (facade per floor area = 4 x floor height / plate side)."""
    q = (df.base_SHGC - df.new_SHGC) * df.wwr * df.H_vert_kWh_m2 + (df.base_U - df.new_U) * df.wwr * df.DH24_kKh
    return q * (4 * b4.FLOOR_H / df.plate_m) / df.chiller_COP


# ------------------------------------------------------------------ models (settings fixed in advance)
class Model:
    """kind: mean | linear | gbm | gbm_mono | nn | gp ; hybrid=True: first a physics line (target = a x phys_kWh_m2,
    fitted on the training data), then the model learns only what the physics line gets wrong."""
    def __init__(self, kind, hybrid=False, seed=0, mono=None):
        self.kind, self.hybrid, self.seed, self.mono = kind, hybrid, seed, (MONO if mono is None else mono)

    def _new(self):
        k, s = self.kind, self.seed
        if k == 'linear':
            return RidgeCV(alphas=np.logspace(-3, 3, 13))
        if k in ('gbm', 'gbm_mono'):
            cst = [self.mono.get(f, 0) for f in FEATURES] if k == 'gbm_mono' else None
            return HistGradientBoostingRegressor(max_iter=800, learning_rate=0.04, max_leaf_nodes=15, min_samples_leaf=8,
                                                 l2_regularization=1.0, monotonic_cst=cst, random_state=s)
        if k == 'gp':
            d = len(FEATURES)
            kern = ConstantKernel(1.0, (1e-2, 1e2)) * Matern(length_scale=np.ones(d) * 3, length_scale_bounds=(0.05, 1e3), nu=2.5) \
                + WhiteKernel(1e-2, (1e-6, 1.0))
            return GaussianProcessRegressor(kern, normalize_y=True, n_restarts_optimizer=0, random_state=s)
        raise ValueError(k)

    def fit(self, X, y, phys=None):
        X = np.asarray(X, float); y = np.asarray(y, float)
        self.a = float(np.dot(phys, y) / np.dot(phys, phys)) if self.hybrid else 0.0
        r = y - (self.a * phys if self.hybrid else 0)
        self.sx = StandardScaler().fit(X); Z = self.sx.transform(X)
        self.my, self.sy = r.mean(), r.std() + 1e-12
        if self.kind == 'mean':
            self.m = None
        elif self.kind == 'nn':
            self.m = [MLPRegressor(hidden_layer_sizes=(64, 64), alpha=1e-3, learning_rate_init=1e-3, max_iter=4000, early_stopping=True,
                                   n_iter_no_change=50, random_state=self.seed + i).fit(Z, (r - self.my) / self.sy) for i in range(5)]
        else:
            self.m = self._new().fit(X if self.kind.startswith('gbm') else Z, (r - self.my) / self.sy)
        return self

    def predict(self, X, phys=None, return_std=False):
        X = np.asarray(X, float); Z = self.sx.transform(X)
        base = self.a * np.asarray(phys, float) if self.hybrid else 0
        if self.kind == 'mean':
            out, sd = np.zeros(len(X)), np.zeros(len(X))
        elif self.kind == 'nn':
            P = np.array([m.predict(Z) for m in self.m]); out, sd = P.mean(0), P.std(0)
        elif self.kind == 'gp':
            out, sd = self.m.predict(Z, return_std=True)
        else:
            out, sd = self.m.predict(X if self.kind.startswith('gbm') else Z), np.zeros(len(X))
        pred = base + self.my + self.sy * out
        return (pred, sd * self.sy) if return_std else pred


KINDS = ['linear', 'gbm', 'gbm_mono', 'nn', 'gp']


def fit_predict(kind, hybrid, tr, te, target=TARGET):
    m = Model(kind, hybrid, SEED, MONO_BY_TARGET.get(target)).fit(tr[FEATURES], tr[target], tr.phys_kWh_m2)
    return m.predict(te[FEATURES], te.phys_kWh_m2), m


def scores(y, p):
    y, p = np.asarray(y), np.asarray(p)
    return dict(MAE=float(np.mean(np.abs(y - p))), R2=float(1 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)),
                max_err=float(np.max(np.abs(y - p))), n=int(len(y)))


def fold_of(df, rep):
    """Grouped 5-way split of the Latin Hypercube buildings for repeat 'rep': buildings shuffled with seed SEED + rep,
    then dealt into 5 groups of (about) 30. A building's today + future pairs always stay together."""
    lhs = df[df.source == 'lhs']
    g = np.array(sorted(lhs.group.unique()))
    np.random.default_rng(SEED + rep).shuffle(g)
    fold = {x: i % NFOLD for i, x in enumerate(g)}
    return lhs.group.map(fold)


def cv_folds(df, rep=0):
    """Each fold: train = everything except 30 held-out Latin Hypercube buildings (Day 4A pairs always train)."""
    lhs = df[df.source == 'lhs']; f = fold_of(df, rep)
    for k in range(NFOLD):
        te = lhs[f == k]
        yield df.drop(te.index), te


def cv_predict(df, kind, hybrid, target=TARGET, reps=NREP):
    """Held-out predictions for every Latin Hypercube pair, one column per repeat."""
    lhs = df[df.source == 'lhs']
    P = pd.DataFrame(index=lhs.index, columns=[f'r{r}' for r in range(reps)], dtype=float)
    for r in range(reps):
        for tr, te in cv_folds(df, r):
            P.loc[te.index, f'r{r}'] = fit_predict(kind, hybrid, tr, te, target)[0]
    return P


def cv_scores(y, P):
    """Mean over repeats (used for pass/fail) + the best and worst repeat."""
    S = [scores(y, P[c]) for c in P.columns]
    mae = [x['MAE'] for x in S]; r2 = [x['R2'] for x in S]
    return dict(MAE=float(np.mean(mae)), MAE_best=float(min(mae)), MAE_worst=float(max(mae)),
                R2=float(np.mean(r2)), R2_worst=float(min(r2)), max_err=float(max(x['max_err'] for x in S)))


def boot_ci(y, P, groups):
    """95 % interval of the repeat-averaged MAE and R2: 1,000 resamples of whole buildings."""
    rng = np.random.default_rng(SEED)
    G = groups.values; ug = np.unique(G); idx = {g: np.where(G == g)[0] for g in ug}
    yv = np.asarray(y, float); Pv = P.values.astype(float)
    mae, r2 = [], []
    for _ in range(NBOOT):
        rows = np.concatenate([idx[g] for g in rng.choice(ug, len(ug), replace=True)])
        yy, pp = yv[rows], Pv[rows]
        mae.append(np.mean(np.abs(yy[:, None] - pp)))
        r2.append(np.mean([1 - np.sum((yy - pp[:, j]) ** 2) / np.sum((yy - yy.mean()) ** 2) for j in range(pp.shape[1])]))
    return dict(MAE_lo=float(np.percentile(mae, 2.5)), MAE_hi=float(np.percentile(mae, 97.5)),
                R2_lo=float(np.percentile(r2, 2.5)), R2_hi=float(np.percentile(r2, 97.5)))


def loco_predict(df, kind, hybrid, target=TARGET):
    p = pd.Series(np.nan, index=df.index)
    for city in b4.CITY_LIST:
        te = df[(df.source == 'lhs') & (df.city == city)]
        if len(te):
            p[te.index] = fit_predict(kind, hybrid, df[df.city != city], te, target)[0]
    return p.dropna()


def day4a_cv(df, kind, hybrid):
    """Reported apart: Day 4A pairs held out by group (tower x city x base glass), everything else trains."""
    a = df[df.source == 'day4a']; p = pd.Series(np.nan, index=a.index)
    for tr_i, te_i in GroupKFold(NFOLD).split(a, groups=a.group):
        te = a.iloc[te_i]
        p[te.index] = fit_predict(kind, hybrid, df.drop(te.index), te)[0]
    return scores(a[TARGET], p)


# ------------------------------------------------------------------ U2 physics rules
def physics_grid(df, n=200, steps=8):
    """Test points = real Latin Hypercube rows; along each, one glass value is moved in small steps inside the
    physical range: (R1) new SHGC down from the old SHGC to its lowest physical value; (R2) old SHGC up."""
    rng = np.random.default_rng(SEED)
    lhs = df[df.source == 'lhs']
    pts = lhs.iloc[rng.choice(len(lhs), min(n, len(lhs)), replace=False)]
    G = []
    for i, (_, r) in enumerate(pts.iterrows()):
        lo = max(0.08, r.new_VT / 2.5)
        for k, v in enumerate(np.linspace(r.base_SHGC, lo, steps)):          # R1: saving must not fall as new SHGC falls
            G.append(dict(rule='R1 lower new SHGC never lowers the saving', pt=i, step=k, **{**r[FEATURES].to_dict(), 'new_SHGC': v}))
        lo2, hi2 = max(0.25, r.new_SHGC, r.base_VT / 1.25), min(0.72, r.base_VT / 0.6)
        if hi2 > lo2:
            for k, v in enumerate(np.linspace(lo2, hi2, steps)):              # R2: saving must not fall as OLD SHGC rises
                G.append(dict(rule='R2 hotter old glass never lowers the saving', pt=i, step=k, **{**r[FEATURES].to_dict(), 'base_SHGC': v}))
    G = pd.DataFrame(G)
    G['phys_kWh_m2'] = physics_estimate(G)
    return G


def violations(model, G):
    G = G.copy(); G['pred'] = model.predict(G[FEATURES], G.phys_kWh_m2)
    out = []
    for rule, g in G.groupby('rule'):
        d = g.sort_values(['pt', 'step']).groupby('pt').pred.diff().dropna()
        bad_steps = (d < -TOL)
        bad_pts = bad_steps.groupby(g.loc[d.index, 'pt']).any()
        out.append(dict(rule=rule, steps=int(len(d)), broken_steps=int(bad_steps.sum()), pct_points_broken=100 * float(bad_pts.mean())))
    return out


# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    df = load_pairs()
    df.to_csv(os.path.join(RES, 'day4b_pairs.csv'), index=False)
    lhs = df[df.source == 'lhs']
    print(f'pairs: {len(lhs)} Latin Hypercube ({lhs.group.nunique()} buildings) + {int((df.source == "day4a").sum())} Day 4A', flush=True)

    # --- every model: CV (unseen buildings) and leave-one-city-out
    rows, preds = [], {}
    G = physics_grid(df)
    for kind in ['mean'] + KINDS:
        for hyb in ([False] if kind == 'mean' else [False, True]):
            name = kind + ('_hybrid' if hyb else '')
            P = cv_predict(df, kind, hyb); preds[name] = P
            s = cv_scores(lhs.loc[P.index, TARGET], P)
            l = loco_predict(df, kind, hyb); sl = scores(lhs.loc[l.index, TARGET], l)
            r = dict(model=name, kind=kind, hybrid=hyb, cv_MAE=s['MAE'], cv_MAE_best_repeat=s['MAE_best'],
                     cv_MAE_worst_repeat=s['MAE_worst'], cv_R2=s['R2'], cv_R2_worst_repeat=s['R2_worst'],
                     cv_max_err=s['max_err'], loco_MAE=sl['MAE'], loco_R2=sl['R2'])
            if kind != 'mean':
                full = Model(kind, hyb, SEED).fit(df[FEATURES], df[TARGET], df.phys_kWh_m2)
                for v in violations(full, G):
                    r[f'viol_{v["rule"][:2]}_pct_points'] = v['pct_points_broken']
                    r[f'viol_{v["rule"][:2]}_steps'] = v['broken_steps']
            rows.append(r)
            print(f'{name:16s} CV MAE {s["MAE"]:.3f} R2 {s["R2"]:.3f} | LOCO MAE {sl["MAE"]:.3f} | {time.time() - t0:5.0f} s', flush=True)
    M = pd.DataFrame(rows)
    M.to_csv(os.path.join(RES, 'day4b_models.csv'), index=False)

    # --- adoption, exactly as pre-registered (section 8.4)
    log = []
    fam = {}
    for kind in KINDS:
        pure, hyb = M[M.model == kind].iloc[0], M[M.model == kind + '_hybrid'].iloc[0]
        use_h = hyb.loco_MAE <= 0.9 * pure.loco_MAE
        fam[kind] = hyb if use_h else pure
        log.append(f'{kind}: hybrid LOCO MAE {hyb.loco_MAE:.3f} vs pure {pure.loco_MAE:.3f} -> {"hybrid" if use_h else "pure"} kept (rule: >= 10 % less)')
    best = min((fam[k] for k in ('gbm', 'gbm_mono', 'nn', 'gp')), key=lambda r: r.cv_MAE)
    vcols = [x for x in M.columns if x.startswith('viol_') and x.endswith('_steps')]
    if best[vcols].sum() > 0:
        log.append(f'{best.model} breaks physics rules ({int(best[vcols].sum())} steps) -> constrained model adopted (rule U2)')
        best = fam['gbm_mono']
    lin = fam['linear']
    beats = best.cv_MAE <= 0.7 * lin.cv_MAE
    if not beats:
        log.append(f'{best.model} is not >= 30 % better than linear ({best.cv_MAE:.3f} vs {lin.cv_MAE:.3f}) -> simpler (linear) model used')
        best = lin
    adopted = dict(kind=best.kind, hybrid=bool(best.hybrid), model=best.model)
    log.append(f'ADOPTED: {best.model}')
    ci = boot_ci(lhs.loc[preds[best.model].index, TARGET], preds[best.model], lhs.loc[preds[best.model].index, 'group'])
    a4 = day4a_cv(df, adopted['kind'], adopted['hybrid'])
    pd.DataFrame([dict(model=best.model, **ci, day4a_heldout_MAE=a4['MAE'], day4a_heldout_R2=a4['R2'])]).to_csv(
        os.path.join(RES, 'day4b_adopted_intervals.csv'), index=False)

    # --- leave-one-city-out per city, adopted model
    l = loco_predict(df, adopted['kind'], adopted['hybrid'])
    L = pd.DataFrame([dict(city=ct, **scores(lhs.loc[l.index][lhs.loc[l.index].city == ct][TARGET], l[lhs.loc[l.index].city == ct]))
                      for ct in b4.CITY_LIST if (lhs.loc[l.index].city == ct).any()])
    L.to_csv(os.path.join(RES, 'day4b_loco.csv'), index=False)

    # --- 90 % prediction intervals (split conformal, nested inside the CV: calibrated on the training part only)
    cov = []
    for tr, te in (f for r in range(NREP) for f in cv_folds(df, r)):
        res = []
        trl = tr[tr.source == 'lhs']
        for itr_i, ite_i in GroupKFold(NFOLD).split(trl, groups=trl.group):
            ite = trl.iloc[ite_i]
            p_in = fit_predict(adopted['kind'], adopted['hybrid'], tr.drop(ite.index), ite)[0]
            res += list(np.abs(ite[TARGET].values - p_in))
        n = len(res); q = float(np.quantile(res, min(1, np.ceil((n + 1) * 0.9) / n)))
        p = fit_predict(adopted['kind'], adopted['hybrid'], tr, te)[0]
        cov += [dict(half_width=q, inside=bool(abs(y - pp) <= q)) for y, pp in zip(te[TARGET], p)]
    C = pd.DataFrame(cov)
    coverage = 100 * C.inside.mean(); half = C.half_width.mean()
    pd.DataFrame([dict(target_pct=90, coverage_pct=coverage, mean_half_width_points=half, n=len(C))]).to_csv(
        os.path.join(RES, 'day4b_coverage.csv'), index=False)

    # --- learning curve: share of the Latin Hypercube training buildings used (Day 4A always in)
    LC = []
    for frac in (0.25, 0.5, 0.75, 1.0):
        e = []
        for k, (tr, te) in enumerate(f for r in range(NREP) for f in cv_folds(df, r)):
            trl = tr[tr.source == 'lhs']; gs = trl.group.unique()
            keep = np.random.default_rng(SEED + k).choice(gs, max(2, int(round(frac * len(gs)))), replace=False)
            sub = pd.concat([tr[tr.source != 'lhs'], trl[trl.group.isin(keep)]])
            e += list(np.abs(te[TARGET].values - fit_predict(adopted['kind'], adopted['hybrid'], sub, te)[0]))
        LC.append(dict(fraction=frac, lhs_buildings=int(round(frac * lhs.group.nunique() * (NFOLD - 1) / NFOLD)), MAE=float(np.mean(e)),
                       n_predictions=len(e)))
    LC = pd.DataFrame(LC); LC.to_csv(os.path.join(RES, 'day4b_learning_curve.csv'), index=False)

    # --- other outputs (no pass/fail rule was set for them: reported only)
    OT = []
    for t, label in OTHER.items():
        sub = df.dropna(subset=[t])
        P = cv_predict(sub, adopted['kind'], False, target=t)   # physics line is for the saving only
        s = cv_scores(sub.loc[P.index, t], P)
        OT.append(dict(target=t, meaning=label, cv_MAE=s['MAE'], cv_R2=s['R2'], range_low=float(sub[t].min()), range_high=float(sub[t].max())))
    pd.DataFrame(OT).to_csv(os.path.join(RES, 'day4b_other_targets.csv'), index=False)

    # --- Day 3 check set (never trained on). OUT OF DOMAIN: new self-sized towers, Bahrain only, dimming on,
    #     coatings on walls and roof included in the Day 3 'stack' -> context only, no pass/fail.
    d3 = day3_check(df, adopted)

    # --- the pre-registered table
    s_best = M[M.model == adopted['model']].iloc[0]
    lc_falls = LC.MAE.iloc[-1] <= 0.75 * LC.MAE.iloc[0]; lc_flat = LC.MAE.iloc[-1] >= 0.9 * LC.MAE.iloc[-2]
    vsum = int(s_best[vcols].sum())
    checks = [
        ('Accuracy on unseen buildings: R2', s_best.cv_R2, '>= 0.95', s_best.cv_R2 >= 0.95, 'more runs (active learning); still failing -> no surrogate results used'),
        ('Accuracy on unseen buildings: mean error (points)', s_best.cv_MAE, '<= 0.3', s_best.cv_MAE <= 0.3, 'same'),
        ('Leave-one-city-out mean error (points)', s_best.loco_MAE, '<= 0.5', s_best.loco_MAE <= 0.5, 'model reported for seen cities only'),
        ('Beats linear baseline (error vs linear)', s_best.cv_MAE / lin.cv_MAE, '<= 0.70', beats, 'simpler model used'),
        ('Physics rules broken (steps), adopted model', vsum, '= 0', vsum == 0, 'constrained model adopted; all rates reported'),
        ('90 % interval coverage (%)', coverage, '85-95', 85 <= coverage <= 95, 'recalibrated, stated'),
        ('Learning curve: error falls (MAE 100 % / MAE 25 %)', LC.MAE.iloc[-1] / LC.MAE.iloc[0], '<= 0.75', lc_falls, 'more runs'),
        ('Learning curve: flattens (last step improves < 10 %)', LC.MAE.iloc[-1] / LC.MAE.iloc[-2], '>= 0.90', lc_flat, 'more runs'),
    ]
    K = pd.DataFrame(checks, columns=['check', 'value', 'must_reach', 'pass', 'if_fails'])
    K['note'] = ''
    K.loc[0, 'note'] = f"mean of {NREP} repeats; worst repeat {s_best.cv_R2_worst_repeat:.3f}; 95 % interval {ci['R2_lo']:.3f}-{ci['R2_hi']:.3f}"
    K.loc[1, 'note'] = f"mean of {NREP} repeats; best/worst repeat {s_best.cv_MAE_best_repeat:.3f}/{s_best.cv_MAE_worst_repeat:.3f}; 95 % interval {ci['MAE_lo']:.3f}-{ci['MAE_hi']:.3f}"
    K['pass'] = K['pass'].map({True: 'PASS', False: 'FAIL'})
    K.to_csv(os.path.join(RES, 'day4b_checks.csv'), index=False)
    adopted.update(cv_MAE=s_best.cv_MAE, cv_R2=s_best.cv_R2, loco_MAE=s_best.loco_MAE, conformal_half_width=half,
                   coverage_pct=coverage, features=FEATURES, n_lhs_pairs=int(len(lhs)), n_day4a_pairs=int((df.source == 'day4a').sum()),
                   adoption_log=log)
    json.dump(adopted, open(os.path.join(RES, 'day4b_adopted.json'), 'w'), indent=1)
    write_md(df, M, K, L, LC, pd.DataFrame(OT), d3, log, coverage, half, ci, a4)
    print('\n'.join(log)); print(K.to_string(index=False)); print(f'done in {time.time() - t0:.0f} s')


def day3_check(df, adopted):
    f = os.path.join(c.SKY, 'Day3_Uncertainty', 'results', 'day3_pairs.csv')
    d = pd.read_csv(f)
    d = d[d.tower.isin(['skynovax', 'slender_glass'])].copy()
    import build_tower_model as btm
    d['plate_m'] = d.tower.map({k: v['Lx'] for k, v in btm.TOWERS.items()})
    d['city'], d['climate'], d['reheat'] = 'Bahrain', 'today', 1.0
    d['base_U'] = d['new_U'] = btm.BASE['win_U']
    d['base_SHGC'] = d.win_SHGC; d['base_VT'] = btm.BASE['win_VT']
    d['new_SHGC'] = d.win_SHGC * d.win_SHGC_mult; d['new_VT'] = btm.BASE['win_VT'] * d.win_VT_mult
    d = b4.add_weather(d)
    phys = pd.read_csv(os.path.join(RES, 'day4b_weather_physics.csv'))
    d = d.merge(phys[['city', 'climate', 'H_vert_kWh_m2', 'DH24_kKh']], on=['city', 'climate'], how='left')
    d['phys_kWh_m2'] = physics_estimate(d)
    m = Model(adopted['kind'], adopted['hybrid'], SEED).fit(df[FEATURES], df[TARGET], df.phys_kWh_m2)
    d['pred_saving_pct'] = m.predict(d[FEATURES], d.phys_kWh_m2)
    d['day3_saving_pct'] = d.saved_pct_electricity
    out = d[['sample_id', 'tower', 'day3_saving_pct', 'pred_saving_pct']]
    out.to_csv(os.path.join(RES, 'day4b_day3_check.csv'), index=False)
    return scores(out.day3_saving_pct, out.pred_saving_pct)


def write_md(df, M, K, L, LC, OT, d3, log, coverage, half, ci, a4):
    lhs = df[df.source == 'lhs']
    T = ['# Day 4B sitting 1 - learning models (written by analyse_day4b.py; every number is in a csv beside this file)', '',
         f'Training data: {len(lhs)} Day 4B Latin Hypercube pairs ({lhs.group.nunique()} buildings) + {int((df.source == "day4a").sum())} Day 4A pairs. '
         f'Pass/fail judged on held-out Day 4B buildings only: grouped 5-fold cross-validation repeated {NREP} times (every building tested {NREP} times), '
         'mean over repeats. All energy numbers are MODELLED (EnergyPlus), not measured.', '',
         f'Adopted model, 95 % bootstrap interval (1,000 resamples of buildings): mean error {ci["MAE_lo"]:.3f}-{ci["MAE_hi"]:.3f} points, '
         f'R2 {ci["R2_lo"]:.3f}-{ci["R2_hi"]:.3f}. Day 4A pairs held out (reported apart): mean error {a4["MAE"]:.3f}, R2 {a4["R2"]:.3f}.', '',
         '## Pre-registered checks (DAY4_PLAN.md 8.4)', c.md_table(K, digits=3), '',
         '## Every model (saving, % points)', c.md_table(M, digits=3), '',
         '## Adoption steps', *[f'- {x}' for x in log], '',
         '## Leave-one-city-out, adopted model', c.md_table(L, digits=3), '',
         f'## 90 % prediction intervals: coverage {coverage:.1f} %, half-width {half:.2f} points', '',
         '## Learning curve, adopted model', c.md_table(LC, digits=3), '',
         '## Other outputs (no pre-registered rule; reported only)', c.md_table(OT, digits=3), '',
         f'## Day 3 check set (out of domain: new self-sized towers, dimming on, coatings in the stack): MAE {d3["MAE"]:.2f} points, R2 {d3["R2"]:.2f} - context only']
    open(os.path.join(RES, 'DAY4B_MODELS.md'), 'w').write('\n'.join(T) + '\n')


if __name__ == '__main__':
    main()
