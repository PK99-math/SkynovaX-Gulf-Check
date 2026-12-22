"""
Day 4B - DIAGNOSIS: why did the learning models fail the pre-registered accuracy rules?

EXPLORATORY, written AFTER the sitting-1 results (12 Dec 2026, evening). Nothing here changes any pass/fail result, and no
model here is adopted or used for any number in the report's results. It only tests the likely reasons, so the report
can say "it failed, and here is why". Same data and same model settings as analyse_day4b.py.

Hypotheses tested (from the 12 Dec discussion; see NOTES_LOG.md):
  H1 too few buildings for ~20 changing inputs   -> Gaussian-process learning curve (does error still fall steeply?)
  H2 the % saving is a ratio (saving / whole-building energy) -> predict kWh/m2 saved instead, then divide by the
     building's own energy use; compare the % error
  H3 the air-system switch (reheat vs cooling-only) -> errors by air system; separate models per air system
  H4 air-conditioning at its limit (unmet hours)    -> errors by the base building's unmet cooling hours
  H5 the 0.3-point bar is very strict for this spread -> arithmetic: which R2 a 0.3-point error corresponds to
  H6 where the most accurate model breaks physics   -> are the broken test points far from the training buildings?
Also: errors by city, today vs future climate, floor plate, size of the glass change, building energy use, and
original sample vs active-learning buildings; and how the error of each model relates to each input.

To keep the run time about 45-60 min, only the FIRST of the 3 cross-validation repeats is used here (stated in the output).

Writes (Day4_Windows/results/):
  day4b_diag_errors_by_group.csv      MAE and bias (mean predicted - EnergyPlus) per group, per model
  day4b_diag_residual_vs_inputs.csv   Spearman rank correlation of each model's error with each input
  day4b_diag_gp_learning_curve.csv    H1
  day4b_diag_target_test.csv          H2 and H3 (separate models per air system)
  day4b_diag_strictness.csv           H5
  day4b_diag_physics_breaks.csv       H6
  DAY4B_DIAGNOSIS.md                  plain summary

Usage:  ~/skynovax-venv/bin/python Day4_Windows/scripts/diagnose_day4b.py
"""
import os, sys, time
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c
import analyse_day4b as A

RES = A.RES
MODELS = [('linear', False, 'straight line (adopted)'), ('nn', True, 'hybrid neural net (best that obeys physics)'),
          ('gp', False, 'Gaussian process (most accurate)')]


def log(msg, t0):
    print(f'{msg}   [{time.time() - t0:5.0f} s]', flush=True)


def cv1(df, kind, hybrid, target=A.TARGET, features=None):
    """Held-out predictions, cross-validation repeat 0 only (grouped by building, Day 4A pairs always train)."""
    feats = features or A.FEATURES
    lhs = df[df.source == 'lhs']; p = pd.Series(np.nan, index=lhs.index)
    for tr, te in A.cv_folds(df, 0):
        m = A.Model(kind, hybrid, A.SEED, A.MONO_BY_TARGET.get(target))
        old = A.FEATURES
        try:
            A.FEATURES = feats                      # Model reads the feature list from the module
            m.fit(tr[feats], tr[target], tr.phys_kWh_m2)
            p[te.index] = m.predict(te[feats], te.phys_kWh_m2)
        finally:
            A.FEATURES = old
    return p


def groups(lhs):
    g = {}
    g['air system'] = lhs.vav_reheat.map({'Electric': 'electric reheat', 'None': 'cooling-only'})
    g['base unmet cooling hours'] = pd.cut(lhs.unmet_base_h, [-1, 150, 300, 1e9], labels=['<=150 h', '150-300 h', '>300 h'])
    g['city'] = lhs.city
    g['climate'] = np.where(lhs.climate == 'today', 'today', 'future')
    g['floor plate'] = pd.qcut(lhs.plate_m.rank(method='first'), 3, labels=['small third', 'middle third', 'large third'])
    g['glass change (dSHGC x glass share)'] = pd.qcut(((lhs.base_SHGC - lhs.new_SHGC) * lhs.wwr).rank(method='first'), 3,
                                                       labels=['small third', 'middle third', 'large third'])
    g['building energy use (EUI)'] = pd.qcut(lhs.base_EUI_kWh_m2.rank(method='first'), 3, labels=['low third', 'middle third', 'high third'])
    g['sample'] = np.where(lhs.group.str.startswith('d4bal'), 'active-learning buildings', 'original 150 buildings')
    return g


def main():
    t0 = time.time()
    df = A.load_pairs()
    df['saving_kWh_m2'] = df.saving_pct / 100 * df.base_EUI_kWh_m2
    lhs = df[df.source == 'lhs'].copy()
    y = lhs[A.TARGET]
    log(f'pairs: {len(lhs)} Latin Hypercube ({lhs.group.nunique()} buildings) + {int((df.source == "day4a").sum())} Day 4A', t0)

    # ---------- errors by group, and error vs inputs (repeat 0)
    P = {}
    for kind, hyb, label in MODELS:
        P[label] = cv1(df, kind, hyb)
        log(f'{label}: MAE {np.mean(np.abs(y - P[label])):.3f} points (repeat 0)', t0)
    G = groups(lhs); rows = []
    for label, p in P.items():
        e = p - y
        rows.append(dict(model=label, grouping='all', group='all', n=len(e), MAE=float(np.abs(e).mean()), bias=float(e.mean())))
        for gname, gv in G.items():
            for gval in pd.Series(gv, index=lhs.index).dropna().unique():
                m = pd.Series(gv, index=lhs.index) == gval
                rows.append(dict(model=label, grouping=gname, group=str(gval), n=int(m.sum()),
                                 MAE=float(np.abs(e[m]).mean()), bias=float(e[m].mean())))
    E = pd.DataFrame(rows); E.to_csv(os.path.join(RES, 'day4b_diag_errors_by_group.csv'), index=False)
    R = []
    for label, p in P.items():
        ae = np.abs(p - y)
        for f in A.FEATURES + ['unmet_base_h', 'base_EUI_kWh_m2', 'phys_kWh_m2']:
            rho = spearmanr(lhs[f], ae).correlation
            R.append(dict(model=label, input=f, spearman_abs_error=float(rho)))
    R = pd.DataFrame(R); R.to_csv(os.path.join(RES, 'day4b_diag_residual_vs_inputs.csv'), index=False)

    # ---------- H1 Gaussian-process learning curve (repeat 0)
    LC = []
    for frac in (1 / 3, 2 / 3, 1.0):
        e = []
        for k, (tr, te) in enumerate(A.cv_folds(df, 0)):
            trl = tr[tr.source == 'lhs']; gs = trl.group.unique()
            keep = np.random.default_rng(A.SEED + k).choice(gs, max(2, int(round(frac * len(gs)))), replace=False)
            sub = pd.concat([tr[tr.source != 'lhs'], trl[trl.group.isin(keep)]])
            e += list(np.abs(te[A.TARGET].values - A.fit_predict('gp', False, sub, te)[0]))
        n_b = int(round(frac * lhs.group.nunique() * 4 / 5))
        LC.append(dict(fraction=round(frac, 3), lhs_training_buildings=n_b, MAE=float(np.mean(e))))
        log(f'H1 GP learning curve: {n_b} buildings -> MAE {np.mean(e):.3f}', t0)
    LC = pd.DataFrame(LC)
    # power-law fit MAE = a * n^b on the 3 points; rough extrapolation, stated as such
    b, loga = np.polyfit(np.log(LC.lhs_training_buildings), np.log(LC.MAE), 1)
    LC['powerlaw_slope'] = b
    LC['rough_buildings_needed_for_0.3'] = float(np.exp((np.log(0.3) - loga) / b)) if b < 0 else np.nan
    LC.to_csv(os.path.join(RES, 'day4b_diag_gp_learning_curve.csv'), index=False)

    # ---------- H2 ratio: predict kWh/m2 saved; % = prediction / the building's own energy use
    T = []
    base_gp = float(np.mean(np.abs(y - P['Gaussian process (most accurate)'])))
    T.append(dict(test='GP predicts % saving directly (reference)', MAE_pct_points=base_gp, note='same as above'))
    p_abs = cv1(df, 'gp', False, target='saving_kWh_m2')
    T.append(dict(test='GP predicts kWh/m2 saved, divided by the building\'s energy use (from its base EnergyPlus run)',
                  MAE_pct_points=float(np.mean(np.abs(y - 100 * p_abs / lhs.base_EUI_kWh_m2))),
                  note='in real life the energy use would come from the building\'s bills'))
    log('H2 done', t0)
    p_eui = cv1(df, 'gp', False, features=A.FEATURES + ['base_EUI_kWh_m2'])
    T.append(dict(test='GP predicts % saving with the building\'s energy use as an extra input',
                  MAE_pct_points=float(np.mean(np.abs(y - p_eui))), note='same remark'))
    log('H2b done', t0)
    # ---------- H3 separate models per air system
    p_sep = pd.Series(np.nan, index=lhs.index)
    for air in ('Electric', 'None'):
        sub = df[df.vav_reheat == air]
        p_sep[sub[sub.source == 'lhs'].index] = cv1(sub, 'gp', False)
    T.append(dict(test='GP trained separately for each air system', MAE_pct_points=float(np.mean(np.abs(y - p_sep))),
                  note='own grouped 5-fold split inside each air system'))
    T = pd.DataFrame(T); T.to_csv(os.path.join(RES, 'day4b_diag_target_test.csv'), index=False)
    log('H3 done', t0)

    # ---------- H5 strictness of the 0.3-point bar
    sd = float(y.std(ddof=0)); sig = 0.3 / np.sqrt(2 / np.pi)       # MAE = sigma x sqrt(2/pi) for normal errors
    S = pd.DataFrame([dict(saving_sd_points=sd, MAE_bar=0.3, error_sd_if_normal=sig, R2_equivalent_to_MAE_bar=1 - sig ** 2 / sd ** 2,
                           R2_bar=0.95, MAE_equivalent_to_R2_bar=np.sqrt(0.05) * sd * np.sqrt(2 / np.pi))])
    S.to_csv(os.path.join(RES, 'day4b_diag_strictness.csv'), index=False)

    # ---------- H6 where the most accurate model breaks physics
    gp = A.Model('gp', False, A.SEED).fit(df[A.FEATURES], df[A.TARGET], df.phys_kWh_m2)
    Gr = A.physics_grid(df); Gr['pred'] = gp.predict(Gr[A.FEATURES], Gr.phys_kWh_m2)
    Xtr = df[A.FEATURES].values; mu, sdv = Xtr.mean(0), Xtr.std(0) + 1e-12; Ztr = (Xtr - mu) / sdv
    lhs_all = df[df.source == 'lhs']                                   # same test points as A.physics_grid
    pts = lhs_all.iloc[np.random.default_rng(A.SEED).choice(len(lhs_all), min(200, len(lhs_all)), replace=False)]
    grp = df.group.values
    out = []
    for rule, g in Gr.groupby('rule'):
        g = g.sort_values(['pt', 'step'])
        broken = g.groupby('pt').pred.apply(lambda s: bool((s.diff().dropna() < -A.TOL).any()))
        first = g.groupby('pt').first()
        Z = (first[A.FEATURES].values - mu) / sdv
        # distance to the 5 nearest training pairs of OTHER buildings (the point's own building is left out)
        dist = np.array([np.sort(np.linalg.norm(Ztr[grp != pts.iloc[i].group] - z, axis=1))[:5].mean()
                         for i, z in zip(first.index, Z)])
        for b_, lab in ((True, 'breaks the rule'), (False, 'obeys the rule')):
            m = broken.values == b_
            if m.any():
                out.append(dict(rule=rule, points=lab, n=int(m.sum()), mean_distance_to_5_nearest_training_pairs=float(dist[m].mean()),
                                mean_base_SHGC=float(first.base_SHGC.values[m].mean()), mean_new_SHGC=float(first.new_SHGC.values[m].mean()),
                                share_cooling_only=float((first.reheat.values[m] == 0).mean())))
    H6 = pd.DataFrame(out); H6.to_csv(os.path.join(RES, 'day4b_diag_physics_breaks.csv'), index=False)
    log('H6 done', t0)

    # ---------- summary
    md = ['# Day 4B diagnosis - why the learning models failed (EXPLORATORY; written by diagnose_day4b.py)', '',
          'Written after the sitting-1 results. Changes no pass/fail result; no model here is adopted or used for any result.',
          f'Cross-validation repeat 0 only (to keep the run short). {len(lhs)} Latin Hypercube pairs, {lhs.group.nunique()} buildings.',
          'All energy numbers are MODELLED (EnergyPlus). Every number below is in the csv named in the heading.', '',
          '## Errors by group (day4b_diag_errors_by_group.csv); bias = mean of (prediction - EnergyPlus), points', c.md_table(E, digits=3), '',
          '## Error vs inputs, top 6 per model (day4b_diag_residual_vs_inputs.csv)',
          c.md_table(R.assign(a=R.spearman_abs_error.abs()).sort_values(['model', 'a'], ascending=[True, False]).groupby('model').head(6).drop(columns='a'), digits=3), '',
          '## H1 Gaussian-process learning curve (day4b_diag_gp_learning_curve.csv) - extrapolation is ROUGH (3 points)', c.md_table(LC, digits=3), '',
          '## H2 / H3 other ways to set up the problem (day4b_diag_target_test.csv)', c.md_table(T, digits=3), '',
          '## H5 how strict the bar is (day4b_diag_strictness.csv)', c.md_table(S, digits=3), '',
          '## H6 where the Gaussian process breaks physics (day4b_diag_physics_breaks.csv)', c.md_table(H6, digits=3), '']
    open(os.path.join(RES, 'DAY4B_DIAGNOSIS.md'), 'w').write('\n'.join(md) + '\n')
    log('written: Day4_Windows/results/DAY4B_DIAGNOSIS.md', t0)


if __name__ == '__main__':
    main()
