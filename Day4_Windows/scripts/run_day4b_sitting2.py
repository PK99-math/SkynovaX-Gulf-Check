"""
Day 4B sitting 2 - runs on its own (overnight). Plan: DAY4_PLAN.md section 8 (steps 4B.3-4B.6) + RUN_PLAN_4B.md.
Starts only after sitting 1 (analyse_day4b.py has written results/day4b_adopted.json).

Stages (each one writes its files and is skipped if they already exist, so the script can simply be started again):
  al1, al2, al3  ACTIVE LEARNING: 12 new buildings per round (48 EnergyPlus runs) where the adopted model is LEAST
                 sure (spread of 10 bootstrap copies of the model), chosen from 4,000 candidate buildings
  models         analyse_day4b.py again on all data (same pre-registered rules)
  explain        U5 Sobol indices (with error bars) and SHAP on the SAME 20 inputs, Spearman rank agreement;
                 U6 out-of-range detector tested on each left-out city
  search         U3/U4 multi-goal search on the model for 12 decision-guide cases (2 towers x 6 cities)
  confirm        the chosen designs re-run in EnergyPlus (48 runs) and compared with the model's 90 % interval
  summary        results/DAY4B_SITTING2.md + STATUS file

Usage:  ~/skynovax-venv/bin/python Day4_Windows/scripts/run_day4b_sitting2.py
Progress: results/day4b_sitting2_STATUS.txt (one line per finished stage) and the terminal.
"""
import os, sys, json, time, traceback
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c
import day4_runner as R
import day4b_common as b4
import analyse_day4b as A

RES = c.RESULTS
STATUS = os.path.join(RES, 'day4b_sitting2_STATUS.txt')
SEED = 20261213
AL_ROUNDS, AL_PER_ROUND, POOL_N, BOOT = 3, 12, 4000, 10
# Which model decides where the new runs go. Written plan (RUN_PLAN_4B.md, 16:55): spread of 10 bootstrap copies of the
# ADOPTED model. Sitting 1 adopted the straight line, which cannot tell where the learning is unsure, so (change agreed
# with Pratham after sitting 1, see RUN_PLAN_4B.md) the runs go where the Gaussian process - the most accurate model -
# is least sure (its own predictive standard deviation). Pass/fail rules are unchanged.
AL_GUIDE = 'gp'
DAYLIGHT_MIN = 50.0     # % of work hours >= 300 lux at 3 m. EN 17037 minimum level: 300 lux for half of daylight hours
FUTURE_CHECK = 'ssp585_2080'


def status(msg):
    line = f'{time.strftime("%Y-%m-%d %H:%M")}  {msg}'
    print(line, flush=True)
    open(STATUS, 'a').write(line + '\n')


def adopted():
    return json.load(open(os.path.join(RES, 'day4b_adopted.json')))


# ------------------------------------------------------------------ features for buildings (no simulation)
def features(B, climate_col='climate'):
    """B: DataFrame of physical buildings (to_building columns + 'climate'). Returns the model inputs."""
    B = B.copy()
    B['reheat'] = (B.vav_reheat == 'Electric').astype(float)
    B = b4.add_weather(B)
    ph = pd.read_csv(os.path.join(RES, 'day4b_weather_physics.csv'))
    B = B.merge(ph[['city', 'climate', 'H_vert_kWh_m2', 'DH24_kKh']], on=['city', 'climate'], how='left', validate='many_to_one')
    B['phys_kWh_m2'] = A.physics_estimate(B)
    return B


def buildings_from_u(U, names):
    """Vectorised version of day4b_common.to_building for many samples at once (today's climate).
    Checked against to_building in the self-test (test_vectorised)."""
    P = b4.ranges(); col = {n: U[:, i] for i, n in enumerate(names)}
    vt_max = float(P.loc['rule_VT_max', 'low']); shgc_min = float(P.loc['rule_SHGC_min', 'low'])
    B = pd.DataFrame({k: col[k] for k in ('plate_m', 'wwr', 'clg_setpoint', 'plug_mult', 'light_mult', 'occ_mult', 'infil_mult',
                                          'chiller_COP', 'wall_insul_m', 'wall_solar_abs', 'roof_solar_abs', 'base_U', 'base_SHGC')})
    pick = lambda u, L: np.array(L)[np.minimum((u * len(L)).astype(int), len(L) - 1)]
    B['city'] = pick(col['city_u'], b4.CITY_LIST); B['vav_reheat'] = pick(col['air_u'], b4.AIR_LIST)
    B['base_VT'] = np.minimum(col['base_LSG'] * B.base_SHGC, vt_max)
    B['new_U'] = 1.0 + col['new_U_frac'] * (B.base_U - 1.0)
    B['new_SHGC'] = np.maximum(col['new_SHGC_ratio'] * B.base_SHGC, shgc_min)
    B['new_VT'] = np.minimum(col['new_LSG'] * B.new_SHGC, vt_max)
    B['climate'] = 'today'
    return B


_WCACHE = {}


def features_fast(B):
    """Same result as features(), with the weather columns looked up by dictionary (fast for millions of rows)."""
    if not _WCACHE:
        W = b4.weather_features().merge(pd.read_csv(os.path.join(RES, 'day4b_weather_physics.csv'))[
            ['city', 'climate', 'H_vert_kWh_m2', 'DH24_kKh']], on=['city', 'climate'])
        _WCACHE['W'] = W.set_index(['city', 'climate'])
    W = _WCACHE['W']
    key = pd.MultiIndex.from_arrays([B.city.values, B.climate.values])
    X = B.copy()
    for c_ in W.columns:
        X[c_] = W[c_].reindex(key).values
    X['reheat'] = (X.vav_reheat == 'Electric').astype(float)
    X['phys_kWh_m2'] = A.physics_estimate(X)
    return X


def test_vectorised():
    names = [n for n in b4.sampled_names() if n != 'future_u']
    S = pd.read_csv(os.path.join(c.INPUTS, 'day4b_samples.csv'))
    X1 = features_fast(buildings_from_u(S[names].values, names))
    X2 = features(pd.DataFrame([dict(b4.to_building(r), climate='today') for r in S.to_dict('records')]))
    d = np.abs(X1[A.FEATURES + ['phys_kWh_m2']].values - X2[A.FEATURES + ['phys_kWh_m2']].values).max()
    assert d < 1e-9, f'vectorised features differ by {d}'
    return d


def boot_models(df, ad, target=A.TARGET, n=BOOT):
    """n copies of the adopted model, each trained on buildings drawn with replacement (whole buildings)."""
    rng = np.random.default_rng(SEED)
    groups = df.group.unique(); M = []
    for i in range(n):
        g = rng.choice(groups, len(groups), replace=True)
        sub = pd.concat([df[df.group == x] for x in g])
        M.append(A.Model(ad['kind'], ad['hybrid'], SEED + i, A.MONO_BY_TARGET.get(target)).fit(sub[A.FEATURES], sub[target], sub.phys_kWh_m2))
    return M


def boot_predict(M, X):
    P = np.array([m.predict(X[A.FEATURES], X.phys_kWh_m2) for m in M])
    return P.mean(0), P.std(0)


# ------------------------------------------------------------------ active learning
def pool():
    f = os.path.join(c.INPUTS, 'day4b_al_pool.csv')
    if not os.path.exists(f):
        import make_day4b_samples as mk
        mk.make(POOL_N, seed=SEED, out=f)
    return pd.read_csv(f)


def al_round(k):
    out_s = os.path.join(c.INPUTS, f'd4bal{k}_samples.csv')
    out_r = os.path.join(RES, f'd4bal{k}_runs.csv')
    ad = adopted()
    df = A.load_pairs()
    if not os.path.exists(out_s):
        P = pool()
        used = set()
        for j in range(1, k):
            used |= set(pd.read_csv(os.path.join(c.INPUTS, f'd4bal{j}_samples.csv')).pool_id)
        P = P[~P.sample_id.isin(used)]
        Bt = pd.DataFrame([dict(pool_id=r['sample_id'], **b4.to_building(r), climate='today') for r in P.to_dict('records')])
        Bf = Bt.copy(); Bf['climate'] = Bf.future
        Xt, Xf = features(Bt), features(Bf)
        if AL_GUIDE == 'gp':
            g = A.Model('gp', False, SEED).fit(df[A.FEATURES], df[A.TARGET], df.phys_kWh_m2)
            _, st = g.predict(Xt[A.FEATURES], Xt.phys_kWh_m2, return_std=True)
            _, sf = g.predict(Xf[A.FEATURES], Xf.phys_kWh_m2, return_std=True)
        else:
            M = boot_models(df, ad)
            _, st = boot_predict(M, Xt); _, sf = boot_predict(M, Xf)
        score = (st + sf) / 2
        # pick the most uncertain, but not two near-identical buildings: each pick removes its 5 % nearest neighbours
        Z = features(Bt)[A.FEATURES].values; Z = (Z - Z.mean(0)) / (Z.std(0) + 1e-12)
        order, chosen, alive = np.argsort(-score), [], np.ones(len(Bt), bool)
        for i in order:
            if not alive[i]:
                continue
            chosen.append(i)
            d = np.linalg.norm(Z - Z[i], axis=1); alive[d <= np.quantile(d, 0.05)] = False
            if len(chosen) == AL_PER_ROUND:
                break
        S = P.iloc[chosen].copy()
        S['pool_id'] = S.sample_id; S['sample_id'] = 1000 * k + np.arange(len(S)); S['uncertainty'] = score[chosen]
        S.to_csv(out_s, index=False)
        status(f'al{k}: guide = {AL_GUIDE}; chose {len(S)} buildings, model spread {score[chosen].min():.2f}-{score[chosen].max():.2f} points '
               f'(pool median {np.median(score):.2f})')
    J, S = b4.jobs_from_samples(out_s, f'd4bal{k}', f'4b_al{k}')
    R.run_all(J, out_r, f'Day 4B active learning round {k}')
    # quick progress number: CV error of the adopted model on the Latin Hypercube buildings after this round
    df = A.load_pairs()
    P = A.cv_predict(df, ad['kind'], ad['hybrid'])
    s = A.cv_scores(df.loc[P.index, A.TARGET], P)
    row = dict(round=k, lhs_pairs=int((df.source == 'lhs').sum()), cv_MAE=s['MAE'], cv_R2=s['R2'])
    f = os.path.join(RES, 'day4b_active_learning.csv')
    pd.DataFrame([row]).to_csv(f, mode='a', header=not os.path.exists(f), index=False)
    status(f'al{k}: done; CV error now {s["MAE"]:.3f} points, R2 {s["R2"]:.3f}')


# ------------------------------------------------------------------ U5 + U6
def explain():
    from SALib.sample import sobol as sobol_sample
    from SALib.analyze import sobol
    import shap
    from scipy.stats import spearmanr
    ad = adopted(); df = A.load_pairs()
    names = [n for n in b4.sampled_names() if n != 'future_u']            # today's climate
    status(f'explain: vectorised inputs match the slow version (largest difference {test_vectorised():.1e})')
    Pr = b4.ranges()
    prob = dict(num_vars=len(names), names=names, bounds=[[float(Pr.loc[n, 'low']), float(Pr.loc[n, 'high'])] for n in names])
    fut0 = float(Pr.loc['future_u', 'low'])

    def f_u(U):
        return features_fast(buildings_from_u(np.asarray(U, float), names))
    M = boot_models(df, ad, n=5)
    U = sobol_sample.sample(prob, 512, calc_second_order=False, seed=SEED)   # Saltelli scheme, scrambled Sobol sequence
    X = f_u(U)
    S_all = []
    for i, m in enumerate(M):
        y = m.predict(X[A.FEATURES], X.phys_kWh_m2)
        s = sobol.analyze(prob, y, calc_second_order=False, seed=SEED)
        S_all.append(pd.DataFrame(dict(input=names, S1=s['S1'], S1_conf=s['S1_conf'], ST=s['ST'], ST_conf=s['ST_conf'], model=i)))
    S = pd.concat(S_all)
    Sg = S.groupby('input').agg(S1=('S1', 'mean'), ST=('ST', 'mean'), ST_conf_mean=('ST_conf', 'mean'),
                                ST_low_models=('ST', 'min'), ST_high_models=('ST', 'max')).reset_index()
    Sg['interaction_ST_minus_S1'] = Sg.ST - Sg.S1

    # SHAP on the same 20 inputs (model-agnostic permutation SHAP, background = 100 sample buildings)
    full = A.Model(ad['kind'], ad['hybrid'], SEED).fit(df[A.FEATURES], df[A.TARGET], df.phys_kWh_m2)
    S0 = pd.read_csv(os.path.join(c.INPUTS, 'day4b_samples.csv'))[names].values
    rng = np.random.default_rng(SEED)
    bg = S0[rng.choice(len(S0), 100, replace=False)]; ex = S0[rng.choice(len(S0), 150, replace=False)]
    def fpred(U):
        Xu = f_u(U)
        return full.predict(Xu[A.FEATURES], Xu.phys_kWh_m2)
    bg, ex = bg[:50], ex[:100]          # 50 background buildings, 100 explained, 5 permutations each (cost limit)
    sv = shap.PermutationExplainer(fpred, shap.maskers.Independent(bg, max_samples=50), seed=SEED)(ex, max_evals=5 * (2 * len(names) + 1))
    Sg = Sg.merge(pd.DataFrame(dict(input=names, mean_abs_SHAP=np.abs(sv.values).mean(0))), on='input')
    rho = spearmanr(Sg.ST, Sg.mean_abs_SHAP).correlation
    Sg = Sg.sort_values('ST', ascending=False)
    Sg.to_csv(os.path.join(RES, 'day4b_sobol_shap.csv'), index=False)
    pd.DataFrame([dict(spearman_ST_vs_SHAP=rho, must_reach=0.8, result='PASS' if rho >= 0.8 else 'FAIL')]).to_csv(
        os.path.join(RES, 'day4b_sobol_shap_check.csv'), index=False)
    status(f'explain: Sobol vs SHAP Spearman {rho:.2f} (rule >= 0.8); top inputs {list(Sg.input[:4])}')

    # U6 out-of-range detector: distance to the training buildings + disagreement of bootstrap copies.
    # Threshold = 95th percentile seen on ordinary held-out buildings (CV). Test: does it flag the worst-predicted
    # 20 % of each left-out city's buildings?
    lhs = df[df.source == 'lhs']
    td, ts, ref_d, ref_s = detector_thresholds(df, ad)
    rows = []
    for city in b4.CITY_LIST:
        te = lhs[lhs.city == city]; tr = df[df.city != city]
        if not len(te):
            continue
        p = A.fit_predict(ad['kind'], ad['hybrid'], tr, te)[0]
        err = np.abs(te[A.TARGET].values - p)
        d, s = detector(tr, te, ad)
        flag = (d > td) | (s > ts)
        worst = err >= np.quantile(err, 0.8)
        rows.append(dict(city=city, n=len(te), flagged_all_pct=100 * flag.mean(), flagged_worst20_pct=100 * flag[worst].mean(),
                         mean_err=err.mean(), mean_err_flagged=err[flag].mean() if flag.any() else np.nan,
                         mean_err_not_flagged=err[~flag].mean() if (~flag).any() else np.nan))
    D = pd.DataFrame(rows)
    D.to_csv(os.path.join(RES, 'day4b_out_of_range.csv'), index=False)
    fa = 100 * np.mean((np.array(ref_d) > td) | (np.array(ref_s) > ts))
    tot = (D.flagged_worst20_pct * D.n).sum() / D.n.sum()
    pd.DataFrame([dict(flags_worst20_pct=tot, must_reach=80, false_alarm_on_ordinary_pct=fa,
                       result='PASS' if tot >= 80 else 'FAIL (reported as weak)')]).to_csv(os.path.join(RES, 'day4b_out_of_range_check.csv'), index=False)
    status(f'explain: out-of-range detector flags {tot:.0f} % of worst-predicted left-out-city cases (rule >= 80 %), '
           f'false alarms on ordinary buildings {fa:.0f} %')


def detector_thresholds(df, ad):
    """95th percentiles of distance and model spread on ordinary held-out buildings (CV repeat 0); saved to json."""
    ref_d, ref_s = [], []
    for tr, te in A.cv_folds(df, 0):
        d, s = detector(tr, te, ad); ref_d += list(d); ref_s += list(s)
    td, ts = float(np.quantile(ref_d, 0.95)), float(np.quantile(ref_s, 0.95))
    json.dump(dict(distance_threshold=td, spread_threshold=ts, rule='flag if distance > 95th percentile OR '
                   'model spread > 95th percentile of ordinary held-out buildings (CV, repeat 0)'),
              open(os.path.join(RES, 'day4b_detector.json'), 'w'), indent=1)
    return td, ts, ref_d, ref_s


def detector(tr, te, ad):
    Ztr = tr[A.FEATURES].values; mu, sd = Ztr.mean(0), Ztr.std(0) + 1e-12
    Ztr = (Ztr - mu) / sd; Zte = (te[A.FEATURES].values - mu) / sd
    d = np.array([np.sort(np.linalg.norm(Ztr - z, axis=1))[:5].mean() for z in Zte])
    M = boot_models(tr, ad, n=5)
    _, s = boot_predict(M, te)
    return d, s


# ------------------------------------------------------------------ U3 / U4 multi-goal search + confirmation
def case_buildings():
    """Decision-guide cases: the two Day 4A existing towers (same loads as Day 4A), double tinted glass, electric
    reheat (baseline), 6 cities."""
    import build_tower_model as btm
    ex = btm.variant('slender_glass', 'existing'); prod = c.load_products().loc['dual_tint__none']
    rows = []
    for tower in ('skynovax', 'slender_glass'):
        T = btm.TOWERS[tower]
        for city in b4.CITY_LIST:
            rows.append(dict(case=f'{tower}_{city}', tower=tower, city=city, vav_reheat='Electric', future=FUTURE_CHECK,
                             plate_m=T['Lx'], wwr=T['wwr'], clg_setpoint=ex['clg_setpoint_occ'],
                             plug_mult=ex['plugs_W_m2'] / btm.BASE['plugs_W_m2'], light_mult=ex['lights_W_m2'] / btm.BASE['lights_W_m2'],
                             occ_mult=1.0, infil_mult=ex['infil_mult'], chiller_COP=ex['chiller_COP'],
                             wall_insul_m=ex['wall_insul_m'], wall_solar_abs=ex['wall_solar_abs'], roof_solar_abs=ex['roof_solar_abs'],
                             base_U=float(prod.U_W_m2K), base_SHGC=float(prod.SHGC), base_VT=float(prod.VT)))
    return pd.DataFrame(rows)


def search():
    """Dense search on the model (3,000 window designs per case). Because the model is cheap to run, every candidate is
    simply evaluated - this finds the same best trade-offs a Bayesian search would, without its approximations.
    Goals: electricity saving (max), daylight at 3 m (max), unmet cooling hours in 2080s SSP5-8.5 (min)."""
    from scipy.stats import qmc
    ad = adopted(); df = A.load_pairs()
    Pr = b4.ranges(); vt_max = float(Pr.loc['rule_VT_max', 'low']); shgc_min = float(Pr.loc['rule_SHGC_min', 'low'])
    m_s = A.Model(ad['kind'], ad['hybrid'], SEED).fit(df[A.FEATURES], df[A.TARGET], df.phys_kWh_m2)
    other = {}
    for t in ('DA300_3m_new', 'unmet_new_h'):
        sub = df.dropna(subset=[t])
        other[t] = A.Model(ad['kind'], False, SEED, A.MONO_BY_TARGET.get(t)).fit(sub[A.FEATURES], sub[t], sub.phys_kWh_m2)
    half = ad['conformal_half_width']
    fdet = os.path.join(RES, 'day4b_detector.json')                      # written by the 'explain' stage
    if not os.path.exists(fdet):
        detector_thresholds(df, ad)                                       # explain failed: make the thresholds here
    det = json.load(open(fdet))
    Xtr = df[A.FEATURES].values; mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-12
    train_Z = ((Xtr - mu) / sd, mu, sd)
    M5 = boot_models(df, ad, n=5)
    U = qmc.Sobol(3, seed=SEED).random(3072)
    fronts, picks = [], []
    n_flag, n_all = 0, 0
    for cb in case_buildings().to_dict('records'):
        cand = []
        for kind in ('film', 'new_glass'):
            for u in U[:1536] if kind == 'film' else U[1536:]:
                nS = max((0.2 + 0.8 * u[0]) * cb['base_SHGC'], shgc_min)
                nV = min((0.3 + 2.2 * u[1]) * nS, vt_max)
                nU = cb['base_U'] if kind == 'film' else 1.0 + u[2] * (cb['base_U'] - 1.0)
                cand.append(dict(cb, kind=kind, new_U=nU, new_SHGC=nS, new_VT=nV))
        C = pd.DataFrame(cand)
        Xt = features(C.assign(climate='today')); Xf = features(C.assign(climate=FUTURE_CHECK))
        C['saving_pct'] = m_s.predict(Xt[A.FEATURES], Xt.phys_kWh_m2)
        C['DA300_3m'] = other['DA300_3m_new'].predict(Xt[A.FEATURES], Xt.phys_kWh_m2)
        C['unmet_2080_h'] = other['unmet_new_h'].predict(Xf[A.FEATURES], Xf.phys_kWh_m2)
        # U6: designs unlike the training data can NOT be chosen (Pratham, 12 Dec)
        C['flag_out_of_range'] = flags(train_Z, C, M5, det)
        C['pareto'] = False                                    # trade-off front among designs NOT flagged
        ok_ = ~C.flag_out_of_range
        C.loc[ok_, 'pareto'] = pareto(C.loc[ok_, ['saving_pct', 'DA300_3m']].values, -C.loc[ok_, 'unmet_2080_h'].values)
        fronts.append(C[C.pareto])
        n_flag += int(C.flag_out_of_range.sum()); n_all += len(C)
        for kind in ('film', 'new_glass'):
            ok = C[(C.kind == kind) & (C.DA300_3m >= DAYLIGHT_MIN) & ~C.flag_out_of_range]
            if len(ok):
                best = ok.loc[ok.saving_pct.idxmax()]
                picks.append(dict(best[['case', 'tower', 'city', 'kind', 'new_U', 'new_SHGC', 'new_VT', 'saving_pct', 'DA300_3m', 'unmet_2080_h']],
                                  saving_low90=best.saving_pct - half, saving_high90=best.saving_pct + half))
    F = pd.concat(fronts); F.to_csv(os.path.join(RES, 'day4b_pareto.csv'), index=False)
    Pk = pd.DataFrame(picks); Pk.to_csv(os.path.join(RES, 'day4b_search_picks.csv'), index=False)
    pd.DataFrame([dict(designs_checked=n_all, flagged_out_of_range=n_flag, flagged_pct=100 * n_flag / n_all)]).to_csv(
        os.path.join(RES, 'day4b_search_flagged.csv'), index=False)
    status(f'search: {n_all} designs checked, {n_flag} blocked as out of range; {len(F)} trade-off designs on the fronts; '
           f'{len(Pk)} designs chosen for EnergyPlus confirmation')


def flags(train_Z, C, M5, det):
    """U6 detector on candidate designs (today's weather): mean distance to the 5 nearest training pairs, and spread
    of 5 bootstrap copies of the model; flagged if either is above the threshold set in 'explain'."""
    Ztr, mu, sd = train_Z
    X = features(C.assign(climate='today'))
    Z = (X[A.FEATURES].values - mu) / sd
    d = np.empty(len(Z))
    for i in range(0, len(Z), 256):
        D = np.sqrt(((Z[i:i + 256, None, :] - Ztr[None, :, :]) ** 2).sum(-1))
        d[i:i + 256] = np.sort(D, axis=1)[:, :5].mean(1)
    _, s = boot_predict(M5, X)
    return (d > det['distance_threshold']) | (s > det['spread_threshold'])


def pareto(maxcols, maxcol2):
    V = np.column_stack([maxcols, maxcol2])
    keep = np.ones(len(V), bool)
    for i in range(len(V)):
        if keep[i]:
            dom = np.all(V >= V[i], axis=1) & np.any(V > V[i], axis=1)
            if dom.any():
                keep[i] = False
    return keep


def confirm():
    """Each chosen design + its base building re-run in EnergyPlus (today; and 2080s SSP5-8.5 for the SkynovaX-tower
    film designs). Pre-registered check: >= 85 % of confirmed designs inside the model's 90 % interval."""
    Pk = pd.read_csv(os.path.join(RES, 'day4b_search_picks.csv'))
    CB = case_buildings().set_index('case')
    J, names = {}, []
    for i, pk in Pk.reset_index(drop=True).iterrows():
        cb = CB.loc[pk.case].to_dict()
        climates = ['today'] + ([FUTURE_CHECK] if (pk.tower == 'skynovax' and pk.kind == 'film') else [])
        b = dict(cb, city=cb['city'], new_U=pk.new_U, new_SHGC=pk.new_SHGC, new_VT=pk.new_VT)
        sid = 5000 + list(CB.index).index(pk.case)
        ref = b4.run_name('d4bconf', sid, b, 'today', 'base')
        for cl in climates:
            for g in ('base', 'new'):
                nm = b4.run_name('d4bconf', sid, b, cl, 'base') if g == 'base' else \
                    b4.run_name('d4bconf', sid, b, cl, f'new_{pk.kind}')
                j = dict(name=nm, study='4b_confirm', tower=pk.tower, city=cb['city'], climate=cl, variant=g,
                         product=f'{pk.kind}_U{pk.new_U:.3f}_SHGC{pk.new_SHGC:.3f}_VT{pk.new_VT:.3f}',
                         p=b4.params(b, g, cl))
                if nm == ref: j['size_rule'] = True
                else: j['needs'] = ref
                J.setdefault(nm, j)
            names.append((i, cl, b4.run_name('d4bconf', sid, b, cl, 'base'), b4.run_name('d4bconf', sid, b, cl, f'new_{pk.kind}')))
    J = sorted(J.values(), key=lambda j: (0 if not j.get('needs') else 1))
    runs = R.run_all(J, os.path.join(RES, 'd4bconf_runs.csv'), 'Day 4B confirmation runs').set_index('name')
    ad = adopted(); df = A.load_pairs()
    m = A.Model(ad['kind'], ad['hybrid'], SEED).fit(df[A.FEATURES], df[A.TARGET], df.phys_kWh_m2)
    rows = []
    for i, cl, nb, nn in names:
        if nb not in runs.index or nn not in runs.index or isinstance(runs.loc[nb, 'error'], str) or isinstance(runs.loc[nn, 'error'], str):
            continue
        pk = Pk.iloc[i]; cb = CB.loc[pk.case].to_dict()
        X = features(pd.DataFrame([dict(cb, new_U=pk.new_U, new_SHGC=pk.new_SHGC, new_VT=pk.new_VT, climate=cl)]))
        pred = float(m.predict(X[A.FEATURES], X.phys_kWh_m2)[0])
        e = b4.pair_row(runs.loc[nb], runs.loc[nn])
        rows.append(dict(case=pk.case, kind=pk.kind, climate=cl, model_saving_pct=pred, low90=pred - ad['conformal_half_width'],
                         high90=pred + ad['conformal_half_width'], energyplus_saving_pct=e['saving_pct'],
                         inside=abs(e['saving_pct'] - pred) <= ad['conformal_half_width'],
                         energyplus_DA300_3m=e['DA300_3m_new'], energyplus_unmet_new_h=e['unmet_new_h'], energyplus_unmet_base_h=e['unmet_base_h']))
    Cf = pd.DataFrame(rows); Cf.to_csv(os.path.join(RES, 'day4b_confirmation.csv'), index=False)
    pct = 100 * Cf.inside.mean() if len(Cf) else float('nan')
    pd.DataFrame([dict(designs=len(Cf), inside_90pct_interval_pct=pct, must_reach=85,
                       result='PASS' if pct >= 85 else 'FAIL (EnergyPlus numbers reported, model flagged)')]).to_csv(
        os.path.join(RES, 'day4b_confirmation_check.csv'), index=False)
    status(f'confirm: {len(Cf)} designs, {pct:.0f} % inside the model 90 % interval (rule >= 85 %)')


def summary():
    def rd(f):
        p = os.path.join(RES, f)
        return pd.read_csv(p) if os.path.exists(p) else pd.DataFrame()
    T = ['# Day 4B sitting 2 - results (written by run_day4b_sitting2.py; every number is in the csv named in each heading)', '',
         'All energy numbers are MODELLED (EnergyPlus 26.2.0), not measured. Model = learning model trained only on our EnergyPlus runs.', '']
    for title, f in [('Active learning (day4b_active_learning.csv)', 'day4b_active_learning.csv'),
                     ('Pre-registered checks after active learning (day4b_checks.csv)', 'day4b_checks.csv'),
                     ('Sobol vs SHAP (day4b_sobol_shap.csv)', 'day4b_sobol_shap.csv'),
                     ('Sobol vs SHAP check (day4b_sobol_shap_check.csv)', 'day4b_sobol_shap_check.csv'),
                     ('Out-of-range detector (day4b_out_of_range.csv)', 'day4b_out_of_range.csv'),
                     ('Out-of-range check (day4b_out_of_range_check.csv)', 'day4b_out_of_range_check.csv'),
                     ('Designs chosen by the search (day4b_search_picks.csv)', 'day4b_search_picks.csv'),
                     ('EnergyPlus confirmation (day4b_confirmation.csv)', 'day4b_confirmation.csv'),
                     ('Confirmation check (day4b_confirmation_check.csv)', 'day4b_confirmation_check.csv')]:
        d = rd(f)
        T += [f'## {title}', c.md_table(d, digits=3) if len(d) else '(not produced - see STATUS file)', '']
    open(os.path.join(RES, 'DAY4B_SITTING2.md'), 'w').write('\n'.join(T))
    status('summary: results/DAY4B_SITTING2.md written. Sitting 2 FINISHED.')


STAGES = [(f'al{k}', (lambda k=k: al_round(k)), [os.path.join(RES, 'day4b_active_learning.csv')]) for k in range(1, AL_ROUNDS + 1)] + [
    ('models', lambda: A.main(), []),
    ('explain', explain, [os.path.join(RES, 'day4b_out_of_range_check.csv')]),
    ('search', search, [os.path.join(RES, 'day4b_search_picks.csv')]),
    ('confirm', confirm, [os.path.join(RES, 'day4b_confirmation_check.csv')]),
    ('summary', summary, []),
]


def stage_done(name):
    if not os.path.exists(STATUS):
        return False
    return any(l.split('  ', 1)[-1].startswith(f'{name}: done') or l.split('  ', 1)[-1].startswith(f'STAGE {name} OK')
               for l in open(STATUS))


if __name__ == '__main__':
    assert os.path.exists(os.path.join(RES, 'day4b_adopted.json')), 'run analyse_day4b.py (sitting 1) first'
    status('sitting 2 started')
    for name, fn, _ in STAGES:
        if stage_done(name):
            print(f'{name}: already done, skipped'); continue
        t0 = time.time()
        try:
            fn()
            status(f'STAGE {name} OK ({(time.time() - t0) / 60:.0f} min)')
        except Exception as e:
            status(f'STAGE {name} FAILED: {type(e).__name__}: {e}')
            traceback.print_exc()
            open(os.path.join(RES, 'day4b_sitting2_errors.txt'), 'a').write(traceback.format_exc() + '\n')
            if name.startswith('al'):
                status('active learning stopped; later stages use the data so far')
    print('sitting 2 script ended - see', STATUS)
