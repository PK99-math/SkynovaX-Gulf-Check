"""
Day 3 – analysis of the uncertainty runs (results/day3_runs.csv). Writes:
  results/day3_pairs.csv              one row per LHS sample: inputs + outputs without / with SkynovaX (also = AI training data)
  results/day3_uncertainty.csv        bad / likely / good (P5 / P50 / P95) of every result, per tower, with bootstrap 90 % CIs
  results/day3_sensitivity.csv        which inputs matter most: Borgonovo delta + first-order S1 (SALib), standardised
                                      regression coefficients (SRC, with R2) and Spearman rank correlations
  results/day3_timestep_check.csv     6 vs 20 time steps per hour on 10 paired samples
  results/day3_pcm_melting_point.csv  PCM with higher melting points (saving and recharge)
  results/day3_retrofit_check.csv     re-sized (new building) vs retrofit (old air flows + chiller kept)
  results/day3_claims.csv             probability that the doc 00 claims are met
  results/figures/day3_fig*.png, results/day3_summary.md
Usage:  python3 scripts/analyse_day3.py
"""
import os, sys, json
import numpy as np, pandas as pd
if not hasattr(np, 'trapezoid'):      # numpy < 2.0 (Ubuntu 24.04) calls it trapz; SALib 1.5 uses the new name
    np.trapezoid = np.trapz
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SKY = os.path.dirname(ROOT)
RES = os.path.join(ROOT, 'results'); FIG = os.path.join(RES, 'figures'); os.makedirs(FIG, exist_ok=True)
sys.path.insert(0, HERE)
from make_samples import problem
from scipy import stats
from SALib.analyze import delta, rbd_fast

GRID = 0.90224            # kg CO2/kWh, doc 00 [S2] (same factor as Day 2 and Part 0)
R = pd.read_csv(os.path.join(RES, 'day3_runs.csv'))
R = R.drop_duplicates('name', keep='last')
ERR = R[R.error.notna()]
R = R[R.error.isna()]
TOWERS = ('skynovax', 'slender_glass', 'residential')
LABEL = {'skynovax': 'SkynovaX tower', 'slender_glass': 'Slender glass tower', 'residential': 'Residential tower'}
rng = np.random.default_rng(1)


def md(df):
    def f(x):
        if isinstance(x, (float, np.floating)):
            return '' if x != x else (f'{x:,.0f}' if abs(x) >= 1000 else f'{x:.3g}')
        return str(x)
    return '\n'.join(['| ' + ' | '.join(map(str, df.columns)) + ' |', '|' + '---|' * len(df.columns)] +
                     ['| ' + ' | '.join(f(x) for x in r) + ' |' for r in df.itertuples(index=False)])


def pair_table(study, tower, ts):
    a = R[(R.study == study) & (R.tower == tower) & (R.timestep == ts)]
    b, s = a[a.variant == 'base'].set_index('sample_id'), a[a.variant == 'stack'].set_index('sample_id')
    ids = sorted(set(b.index) & set(s.index))
    b, s = b.loc[ids], s.loc[ids]
    out = pd.DataFrame(index=ids)
    out['base_GWh'] = b.elec_kWh_total / 1e6
    out['saved_GWh'] = (b.elec_kWh_total - s.elec_kWh_total) / 1e6
    out['saved_pct_electricity'] = 100 * (b.elec_kWh_total - s.elec_kWh_total) / b.elec_kWh_total
    out['saved_pct_cooling'] = 100 * (b.elec_kWh_Cooling - s.elec_kWh_Cooling) / b.elec_kWh_Cooling
    out['saved_kWh_per_m2_facade'] = (b.elec_kWh_total - s.elec_kWh_total) / b.facade_m2
    out['saved_t_CO2'] = (b.elec_kWh_total - s.elec_kWh_total) * GRID / 1000
    out['summer_aft_cut_pct'] = 100 * (b.summer_aft_MW - s.summer_aft_MW) / b.summer_aft_MW
    out['unmet_h_base'] = b.unmet_occ_cooling_h; out['unmet_h_stack'] = s.unmet_occ_cooling_h
    out.index.name = 'sample_id'
    return out


# ------------------------------------------------------------------ A: pairs, uncertainty, sensitivity
A2 = pd.read_csv(os.path.join(SKY, 'EnergyPlus_Day2', 'results', 'partA_baselines.csv')).set_index('case')
FLOOR = {tw: float(A2.loc[f'{tw}_new', 'area_m2']) for tw in TOWERS}       # building floor area (same geometry as Day 2)
pairs, UA, SA = [], [], []
NOISE = {}
OUTS = ['base_EUI_kWh_m2', 'saved_pct_electricity', 'saved_pct_cooling', 'saved_GWh', 'saved_kWh_per_m2_facade',
        'saved_t_CO2', 'summer_aft_cut_pct']
for tw in TOWERS:
    P = pair_table('A', tw, 6)
    if not len(P): continue
    P['base_EUI_kWh_m2'] = P.base_GWh * 1e6 / FLOOR[tw]
    X = pd.read_csv(os.path.join(ROOT, 'inputs', f'day3_samples_{tw}.csv')).set_index('sample_id').loc[P.index]
    D = X.join(P); D.insert(0, 'tower', tw); pairs.append(D.reset_index())
    for o in OUTS:
        y = P[o].dropna().values
        boot = np.array([np.percentile(rng.choice(y, len(y)), [5, 50, 95]) for _ in range(1000)])
        q = np.percentile(y, [5, 50, 95])
        UA.append(dict(tower=tw, n_samples=len(y), result=o, bad_P5=q[0], likely_P50=q[1], good_P95=q[2],
                       mean=y.mean(), min=y.min(), max=y.max(),
                       P50_CI90=f'{np.percentile(boot[:, 1], 5):.3g} to {np.percentile(boot[:, 1], 95):.3g}'))
    pr = problem(tw)
    Xv = X[pr['names']].values
    for o in ('base_EUI_kWh_m2', 'saved_pct_electricity'):      # baseline first: it sets the delta noise floor
        y = P[o].values
        Z = (Xv - Xv.mean(0)) / Xv.std(0); yz = (y - y.mean()) / y.std()
        beta, *_ = np.linalg.lstsq(np.c_[np.ones(len(yz)), Z], yz, rcond=None)
        r2 = 1 - ((yz - np.c_[np.ones(len(yz)), Z] @ beta) ** 2).sum() / (yz ** 2).sum()
        try:
            dl = delta.analyze(pr, Xv, y, num_resamples=200, seed=1, print_to_console=False)
        except Exception as e:
            print(f'WARNING: SALib delta failed for {tw}/{o}: {e}')
            dl = dict(delta=[np.nan] * len(pr['names']), delta_conf=[np.nan] * len(pr['names']), S1=[np.nan] * len(pr['names']))
        try:
            rb = rbd_fast.analyze(pr, Xv, y, seed=1, print_to_console=False)['S1']
        except Exception as e:
            print(f'WARNING: SALib rbd_fast failed for {tw}/{o}: {e}')
            rb = [np.nan] * len(pr['names'])
        # inputs that CANNOT affect the baseline (SkynovaX layer values) show the estimator's noise level at this sample size
        inactive = [i for i, nm in enumerate(pr['names']) if nm in ('coat_walls_abs', 'coat_walls_emit', 'coat_roof_abs',
                                                                      'win_SHGC_mult', 'win_VT_mult')]
        floor = float(np.nanmax([dl['delta'][i] for i in inactive])) if o == 'base_EUI_kWh_m2' else NOISE.get(tw, np.nan)
        NOISE[tw] = floor if o == 'base_EUI_kWh_m2' else NOISE.get(tw, np.nan)
        for i, nm in enumerate(pr['names']):
            SA.append(dict(tower=tw, n_samples=len(y), output=o, input=nm, variance_share_SRC2=beta[i + 1] ** 2, SRC=beta[i + 1],
                           SRC_R2=r2, spearman=stats.spearmanr(Xv[:, i], y)[0], delta=dl['delta'][i], delta_conf=dl['delta_conf'][i],
                           delta_noise_floor=floor, S1_delta=dl['S1'][i], S1_rbd_fast=rb[i]))
PAIRS = pd.concat(pairs) if pairs else pd.DataFrame()
VALID = []
if len(PAIRS):
    for tw, g in PAIRS.groupby('tower'):
        for lab, gg in (('all samples', g), ('only samples with <= 300 unmet h', g[(g.unmet_h_base <= 300) & (g.unmet_h_stack <= 300)])):
            q = np.percentile(gg.saved_pct_electricity, [5, 50, 95])
            VALID.append(dict(tower=tw, samples=lab, n=len(gg), saved_pct_P5=q[0], saved_pct_P50=q[1], saved_pct_P95=q[2]))
VALID = pd.DataFrame(VALID); VALID.round(3).to_csv(os.path.join(RES, 'day3_unmet_hours_check.csv'), index=False)
PAIRS.round(5).to_csv(os.path.join(RES, 'day3_pairs.csv'), index=False)
UA = pd.DataFrame(UA); UA.round(4).to_csv(os.path.join(RES, 'day3_uncertainty.csv'), index=False)
SA = pd.DataFrame(SA)
if len(SA):
    SA['rank'] = SA.groupby(['tower', 'output']).variance_share_SRC2.rank(ascending=False).astype('Int64')
    SA.sort_values(['tower', 'output', 'rank']).round(4).to_csv(os.path.join(RES, 'day3_sensitivity.csv'), index=False)

# ------------------------------------------------------------------ B: timestep check
B20 = pair_table('B', 'skynovax', 20)
TS = pd.DataFrame()
if len(B20):
    A6 = pair_table('A', 'skynovax', 6).loc[B20.index]
    TS = pd.DataFrame({'sample_id': B20.index, 'base_GWh_ts6': A6.base_GWh.values, 'base_GWh_ts20': B20.base_GWh.values,
                       'base_diff_pct': 100 * (A6.base_GWh.values / B20.base_GWh.values - 1),
                       'saved_pct_ts6': A6.saved_pct_electricity.values, 'saved_pct_ts20': B20.saved_pct_electricity.values,
                       'saved_pct_diff_points': A6.saved_pct_electricity.values - B20.saved_pct_electricity.values})
    TS.round(4).to_csv(os.path.join(RES, 'day3_timestep_check.csv'), index=False)

# ------------------------------------------------------------------ C: PCM melting point
C = R[R.study == 'C']
PCM = pd.DataFrame()
if len(C) and (C.variant == 'no_pcm').any():
    b = C[C.variant == 'no_pcm'].iloc[0]
    PCM = C[C.variant == 'pcm'].copy()
    PCM['melting_range_C'] = PCM.pcm_shift_C.astype(float).map(lambda s: f'{22 + s:.0f}-{26 + s:.0f}')
    PCM['saved_pct_electricity'] = 100 * (b.elec_kWh_total - PCM.elec_kWh_total) / b.elec_kWh_total
    PCM['saved_GWh'] = (b.elec_kWh_total - PCM.elec_kWh_total) / 1e6
    PCM['summer_aft_cut_pct'] = 100 * (b.summer_aft_MW - PCM.summer_aft_MW) / b.summer_aft_MW
    PCM = PCM[['pcm_position', 'pcm_shift_C', 'melting_range_C', 'saved_GWh', 'saved_pct_electricity', 'summer_aft_cut_pct',
               'pcm_full_cycle_pct_MayOct', 'pcm_stuck_melted_pct_MayOct']].sort_values(['pcm_position', 'pcm_shift_C'])
    PCM.round(4).to_csv(os.path.join(RES, 'day3_pcm_melting_point.csv'), index=False)

# ------------------------------------------------------------------ D: retrofit
Dd = R[R.study == 'D']
RET = []
for (tw, era), g in Dd.groupby(['tower', 'era']):
    g = g.set_index('variant')
    if not {'base', 'stack_resized', 'stack_retrofit'} <= set(g.index): continue
    b = g.loc['base']
    rs = 100 * (b.elec_kWh_total - g.loc['stack_resized'].elec_kWh_total) / b.elec_kWh_total
    rt = 100 * (b.elec_kWh_total - g.loc['stack_retrofit'].elec_kWh_total) / b.elec_kWh_total
    RET.append(dict(tower=tw, era=era, saved_pct_resized=rs, saved_pct_retrofit=rt, retrofit_vs_resized=rt / rs if rs else np.nan,
                    unmet_h_base=b.unmet_occ_cooling_h, unmet_h_retrofit=g.loc['stack_retrofit'].unmet_occ_cooling_h))
RET = pd.DataFrame(RET); RET.round(4).to_csv(os.path.join(RES, 'day3_retrofit_check.csv'), index=False)

# ------------------------------------------------------------------ claims (doc 00) vs the uncertainty
CL = []
if len(PAIRS):
    sk = PAIRS[PAIRS.tower == 'skynovax']
    for claim, col, thr in (('Coating cuts cooling electricity >= 20 % (doc 00 B4)', 'saved_pct_cooling', 20.0),
                            ('Saves >= 20.1 GWh/yr on the reference tower (doc 00 B4)', 'saved_GWh', 20.1),
                            ('Total >= 21.1 GWh/yr (doc 00 E2; capture + water add < 0.2 GWh, Part 0)', 'saved_GWh', 21.1)):
        CL.append(dict(claim=claim, samples=len(sk), samples_meeting_claim=int((sk[col] >= thr).sum()),
                       best_sample=sk[col].max(), P50=sk[col].median(), needed=thr))
CL = pd.DataFrame(CL); CL.round(3).to_csv(os.path.join(RES, 'day3_claims.csv'), index=False)

# ------------------------------------------------------------------ figures
try:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    cols = {'skynovax': '#2a6fdb', 'slender_glass': '#e0861a', 'residential': '#2b9e6e'}
    fig, ax = plt.subplots(figsize=(8.5, 4))
    for i, tw in enumerate(TOWERS):
        y = PAIRS[PAIRS.tower == tw].saved_pct_electricity if len(PAIRS) else []
        if not len(y): continue
        ax.scatter(np.full(len(y), i) + rng.uniform(-0.15, 0.15, len(y)), y, s=12, color=cols[tw], alpha=0.6, edgecolor='none')
        q = np.percentile(y, [5, 50, 95])
        ax.plot([i - 0.3, i + 0.3], [q[1]] * 2, color='black', lw=2)
        ax.plot([i, i], [q[0], q[2]], color='black', lw=1)
    ax.axhspan(12, 18, color='0.9', zorder=0)
    ax.text(2.45, 17.5, 'doc 00 claim for the coating:\n20-30 % of cooling (= 12-18 % of electricity)', ha='right', va='top', fontsize=8)
    ax.set_xticks(range(3)); ax.set_xticklabels([LABEL[t] for t in TOWERS])
    ax.set_ylabel('Electricity saved by SkynovaX (%)\n(coating walls + roof + window film)')
    ax.set_title('Day 3 – saving over hundreds of possible buildings (dots); bar = median, line = P5-P95', fontsize=10)
    ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'day3_fig1_saving_uncertainty.png'), dpi=160); plt.close(fig)
    if len(SA):
        fig, axs = plt.subplots(1, 2, figsize=(11, 4.6))
        for ax, o, ttl in zip(axs, ('saved_pct_electricity', 'base_EUI_kWh_m2'),
                              ('What decides the SkynovaX SAVING (%)', 'What decides the tower energy WITHOUT SkynovaX')):
            s = SA[(SA.tower == 'skynovax') & (SA.output == o)].sort_values('variance_share_SRC2')
            ax.barh(s.input, 100 * s.variance_share_SRC2, color='#2a6fdb', height=0.6)
            ax.set_xlabel('share of the spread explained (%)', fontsize=8)
            ax.set_title(ttl + f'\n(SkynovaX tower, 120 buildings; linear fit R2 = {s.SRC_R2.iloc[0]:.2f})', fontsize=9)
            ax.spines[['top', 'right']].set_visible(False); ax.tick_params(labelsize=8)
        fig.tight_layout(); fig.savefig(os.path.join(FIG, 'day3_fig2_sensitivity.png'), dpi=160); plt.close(fig)
    if len(PCM):
        fig, ax = plt.subplots(figsize=(7, 3.8))
        for pos, mk in (('outer', 'o-'), ('inner', 's--')):
            g = PCM[PCM.pcm_position == pos]
            ax.plot(22 + g.pcm_shift_C.astype(float) + 2, g.saved_pct_electricity, mk, label=f'PCM {"outside insulation" if pos == "outer" else "room side"}')
        ax.axhline(0, color='0.6', lw=0.8)
        ax.set_xlabel('PCM melting temperature (middle of range, C)'); ax.set_ylabel('Electricity saved (%)')
        ax.set_title('Day 3 – does a higher melting point rescue the PCM? (SkynovaX tower)', fontsize=10)
        ax.legend(frameon=False, fontsize=8); ax.spines[['top', 'right']].set_visible(False)
        fig.tight_layout(); fig.savefig(os.path.join(FIG, 'day3_fig3_pcm_melting_point.png'), dpi=160); plt.close(fig)
except Exception as e:
    print('figures skipped:', e)

# ------------------------------------------------------------------ summary
L = ['# Day 3 – uncertainty and sensitivity (EnergyPlus 26.2.0, Bahrain TMYx; MODELLED)', '',
     f'Runs used: {len(R)} finished, {len(ERR)} with errors.', '',
     '## 1. Uncertainty: bad (P5) / likely (P50) / good (P95) over the sampled buildings', '',
     'Each sample is a different possible building (setpoint, loads, glass, insulation, colours, chiller...) and a different',
     'quality of SkynovaX layers (coating new-aged, film strength). SkynovaX = coating walls + roof + window film.', '',
     md(UA.round(3)) if len(UA) else '-', '',
     '## 2. Claims vs the whole uncertainty range (SkynovaX tower)', '', md(CL) if len(CL) else '-', '',
     '## 3. Which inputs matter most (top 6)', '',
     'Ranked by share of variance (SRC squared): valid because a linear model explains >= 95 % of the variance (R2 column).',
     'Borgonovo delta and Spearman are shown as cross-checks. delta_noise_floor = the largest delta of inputs that CANNOT matter',
     '(SkynovaX layer values for the baseline): a delta below it is noise at this sample size.', '']
if len(SA):
    for (tw, o), g in SA.groupby(['tower', 'output']):
        g = g.sort_values('variance_share_SRC2', ascending=False).head(6)
        L += [f'**{LABEL[tw]} – {o}** (n = {g.n_samples.iloc[0]}, R2 = {g.SRC_R2.iloc[0]:.2f})', '',
              md(g[['input', 'variance_share_SRC2', 'SRC', 'spearman', 'delta', 'delta_noise_floor']].round(3)), '']
L += ['## 4. Numerical check: 6 vs 20 time steps per hour (10 paired samples)', '', md(TS.round(3)) if len(TS) else '-', '',
      '## 5. PCM with higher melting points (SkynovaX tower, new; 10 mm; CondFD 20/h)', '', md(PCM.round(3)) if len(PCM) else '-', '',
      '## 6. Retrofit (old air flows + chiller kept) vs re-sized (new design)', '', md(RET.round(3)) if len(RET) else '-', '',
      '## 7. Unmet-hours check', '']
if len(PAIRS):
    bad = PAIRS[(PAIRS.unmet_h_base > 300) | (PAIRS.unmet_h_stack > 300)]
    L += [f'{len(bad)} of {len(PAIRS)} samples have more than 300 unmet cooling hours (ASHRAE 90.1 App. G limit) in either run '
          f'({", ".join(f"{k}: {v}" for k, v in bad.tower.value_counts().items())}). Saving with and without them:', '', md(VALID.round(2)), '']
L += ['## Limits', '',
      '- Modelled, not measured; one typical weather year (Bahrain TMYx 2011-2025). Other cities and future climate: Day 4.',
      '- Input ranges are partly assumptions (see inputs/day3_parameters.csv). Uniform distributions inside each range.',
      '- Study A uses 6 time steps per hour (check in section 4) and re-sizes the HVAC for every building (new-building view);',
      '  section 6 shows how much a retrofit (old HVAC kept) changes the saving.',
      '- PCM study: the RT25HC curve is shifted, not a real product data sheet; same 180 kJ/kg latent heat assumed.']
open(os.path.join(RES, 'day3_summary.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
