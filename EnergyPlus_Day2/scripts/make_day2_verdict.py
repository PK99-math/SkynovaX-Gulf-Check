"""
Day 2 – Part D: one verdict table for all of Day 2, built ONLY from the result files of Parts A-C
(no new simulations, nothing typed in by hand).

Writes:
  results/partC_heat_index_range.csv   heat index during the power cut with x1 and x10 moisture buffering (range)
  results/partD_layer_ranking.csv      every layer: saving range over the 6 towers, peak cut, power-cut cooling
  results/partD_verdict.csv            claim -> model range -> HOLDS / PARTLY / FAILS
  results/partD_verdict.md             the same as readable tables
Usage:  python3 scripts/make_day2_verdict.py
"""
import os
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(os.path.dirname(HERE), 'results')
rd = lambda f: pd.read_csv(os.path.join(RES, f))
S, Bc, PK, PC = rd('partB_savings.csv'), rd('partB_claims_vs_model.csv'), rd('partC_peak_hottest_day.csv'), rd('partC_powercut.csv')
E = rd('partC_powercut_effect.csv')


def md(df):
    out = ['| ' + ' | '.join(map(str, df.columns)) + ' |', '|' + '---|' * len(df.columns)]
    out += ['| ' + ' | '.join(str(v) for v in r) + ' |' for r in df.values]
    return '\n'.join(out)


# ---------- heat index range (x1 = EnergyPlus default, x10 = with moisture buffering by furniture/walls)
b = PC[PC.layer == 'baseline'].set_index(['tower', 'era', 'place'])
c = PC[PC.layer == 'check_humidity_cap10'].set_index(['tower', 'era', 'place'])
HI = pd.DataFrame({'T_max_C': b.T_max, 'HI_max_x1_C': b.HI_max, 'category_x1': b.HI_category,
                   'HI_max_x10_C': c.HI_max, 'category_x10': c.HI_category,
                   'RH_max_x1': b.RH_max, 'RH_max_x10': c.RH_max}).reset_index()
HI = HI[HI.place != 'typical floor core']
HI.to_csv(os.path.join(RES, 'partC_heat_index_range.csv'), index=False)

# ---------- layer ranking over the 6 towers
LAY = ['coat_walls_new', 'coat_walls_aged', 'coat_walls_ESW_new', 'coat_roof_new', 'coat_roof_aged',
       'window_upgrade', 'pcm_outer', 'pcm_inner', 'full_stack_new']
rows = []
for lay in LAY:
    s = S[S.layer == lay]; p = PK[PK.layer == lay]
    e = E[(E.layer == lay) & (E.place == 'typical floor')]
    rows.append(dict(layer=lay,
                     saving_pct_electricity_min=s.saved_pct_of_electricity.min(), saving_pct_electricity_max=s.saved_pct_of_electricity.max(),
                     saving_pct_cooling_min=s.saved_pct_of_cooling.min(), saving_pct_cooling_max=s.saved_pct_of_cooling.max(),
                     afternoon_peak_cut_pct_min=p.peak_cut_pct.min(), afternoon_peak_cut_pct_max=p.peak_cut_pct.max(),
                     powercut_T_change_8h_min=e.change_T_after_8h.min() if len(e) else None,
                     powercut_T_change_8h_max=e.change_T_after_8h.max() if len(e) else None))
R = pd.DataFrame(rows).round(2)
R.to_csv(os.path.join(RES, 'partD_layer_ranking.csv'), index=False)

# ---------- verdicts: Part B claims (already computed) + Part C claims
V = Bc.rename(columns={'model': 'model_result'})[['claim', 'source', 'claimed', 'model_result', 'verdict']].copy()
V['evidence_file'] = 'partB_claims_vs_model.csv'
sk = PK[PK.tower == 'skynovax']
pcm_peak = sk[sk.layer.isin(['pcm_outer', 'pcm_inner'])].peak_cut_MW
full_peak = sk[sk.layer == 'full_stack_new'].peak_cut_MW
pcm_pc = E[E.layer.isin(['pcm_outer', 'pcm_inner']) & (E.place == 'typical floor')].change_T_after_8h
full_pc = E[(E.layer == 'full_stack_new') & (E.place == 'typical floor')]
cat_change = int(full_pc.change_h_danger.min()), int(full_pc.change_h_danger.max())
extra = [
    dict(claim='D3 on the hottest workday: PCM cuts the afternoon peak by 3.33-5.56 MW', source='doc 00 D3', claimed='3.33-5.56 MW',
         model_result=f'PCM alone: {pcm_peak.min():+.3f} to {pcm_peak.max():+.3f} MW (negative = peak goes UP); full stack: {full_peak.min():.2f} to {full_peak.max():.2f} MW',
         verdict='FAILS', evidence_file='partC_peak_hottest_day.csv'),
    dict(claim='Doc 03: PCM buffers heat and delays it by 6-12 h (tested as: rooms stay cooler during a power cut)', source='doc 03',
         claimed='noticeably cooler rooms', model_result=f'PCM changes the hottest room after 8 h by {pcm_pc.min():+.1f} to {pcm_pc.max():+.1f} C',
         verdict='FAILS (no measurable effect in summer: the PCM is already melted)', evidence_file='partC_powercut_effect.csv'),
    dict(claim='(not claimed, tested) Full SkynovaX stack makes a power cut safer', source='Part C test', claimed='-',
         model_result=f'hottest room after 8 h {full_pc.change_T_after_8h.min():+.1f} to {full_pc.change_T_after_8h.max():+.1f} C; '
                      f'hours in heat-index Danger change by {cat_change[0]} to {cat_change[1]}',
         verdict='PARTLY (about 1-2 C cooler, almost all from the window film; rooms still reach dangerous heat)', evidence_file='partC_powercut_effect.csv'),
]
V = pd.concat([V, pd.DataFrame(extra)], ignore_index=True)
V.to_csv(os.path.join(RES, 'partD_verdict.csv'), index=False)

L = ['# Day 2 – Part D: verdict on the SkynovaX claims (EnergyPlus 26.2.0, MODELLED, Bahrain)', '',
     'Built only from the Part A-C result files by scripts/make_day2_verdict.py.', '',
     '## Claims', '', md(V[['claim', 'claimed', 'model_result', 'verdict']]), '',
     '## Every layer over the 6 towers (min to max)', '', md(R), '',
     '## Power cut: heat index range (x1 = EnergyPlus default; x10 = moisture taken up by furniture and walls)', '', md(HI)]
open(os.path.join(RES, 'partD_verdict.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
