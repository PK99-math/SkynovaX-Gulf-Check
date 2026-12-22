"""
Day 2 – Part C analysis.  Writes:
  results/partC_peak_hottest_day.csv  peak electricity on the hottest workday, every Part B layer vs its baseline
                                      (from the full-year Part A / Part B runs: no new simulations)
  results/partC_powercut.csv          8-hour power cut: room temperature and heat index after 2 / 4 / 8 h
  results/partC_powercut_effect.csv   how much each SkynovaX layer changes the power-cut temperatures
  results/figures/partC_fig1_powercut.png
  results/partC_summary.md
Usage:  python3 scripts/analyse_partC.py
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE); RES = os.path.join(ROOT, 'results'); FIG = os.path.join(RES, 'figures')
os.makedirs(FIG, exist_ok=True)
import numpy as np, pandas as pd
from analyse_partB import hourly_meters, md_table

# NOAA heat-index categories (same as EnergyPlus's thermal resilience report), degrees C
HI_CAT = [(26.7, 'Caution'), (32.2, 'Extreme caution'), (39.4, 'Danger'), (51.7, 'Extreme danger')]
PERIM = [f'{g}_PERIM_{s}' for g in ('M',) for s in ('S', 'E', 'N', 'W')]
TOP = [f'T_PERIM_{s}' for s in ('S', 'E', 'N', 'W')]


def hi_category(x):
    cat = 'Safe'
    for lim, name in HI_CAT:
        if x >= lim: cat = name
    return cat


def peak_on_day(run_dir, mmdd):
    """Afternoon peak (hours ending 13:00-18:00, when Gulf grids peak) and whole-day peak (can be the early-morning AC start)."""
    d = hourly_meters(run_dir)
    if d is None: return None
    day = d[d['Date/Time'].str.strip().str.startswith(mmdd)]
    aft = day[day.hour.between(13, 18)]
    return aft.elec_W.max() / 1e6, day.elec_W.max() / 1e6


def powercut_metrics(run_dir, mmdd, h0, nh):
    d = pd.read_csv(os.path.join(run_dir, 'out', 'eplusout.csv')); d.columns = [c.strip() for c in d.columns]
    d = d[d['Date/Time'].str.strip().str.startswith(mmdd)].copy()
    d['hour'] = d['Date/Time'].str.strip().str.slice(7, 9).astype(int)       # hour ENDING
    grid = d['GRID_AVAIL:Schedule Value [](Hourly)'].values
    assert grid[d.hour.values == h0 + 1][0] == 0 and grid[d.hour.values == h0][0] == 1, 'power cut not where expected'
    out = {}
    for label, zones in (('typical floor', PERIM), ('top floor', TOP), ('typical floor core', ['M_CORE'])):
        op = d[[f'{z}:Zone Operative Temperature [C](Hourly)' for z in zones]].max(axis=1).values   # worst room each hour
        hi = d[[f'{z}:Zone Heat Index [C](Hourly)' for z in zones]].max(axis=1).values
        rh = d[[f'{z}:Zone Air Relative Humidity [%](Hourly)' for z in zones]].max(axis=1).values
        H = d.hour.values
        cut = (H > h0) & (H <= h0 + nh)
        at = lambda arr, k: float(arr[H == h0 + k][0])
        out[label] = dict(T_before=at(op, 0), T_after_2h=at(op, 2), T_after_4h=at(op, 4), T_after_8h=at(op, 8),
                          T_max=float(op[cut].max()), rise_8h=at(op, 8) - at(op, 0),
                          HI_max=float(hi[cut].max()), HI_category=hi_category(float(hi[cut].max())),
                          h_extreme_caution_or_worse=int((hi[cut] >= 32.2).sum()), h_danger_or_worse=int((hi[cut] >= 39.4).sum()),
                          RH_max=float(rh[cut].max()),
                          hourly_T=[round(x, 2) for x in op], hours=[int(x) for x in H])
    return out


def main():
    A = pd.read_csv(os.path.join(RES, 'partA_baselines.csv'))
    B = pd.read_csv(os.path.join(RES, 'partB_cases.csv'))
    C = pd.read_csv(os.path.join(RES, 'partC_cases.csv'))
    if 'error' in C.columns and C['error'].notna().any():
        print('Some Part C runs failed:\n', C[C['error'].notna()][['case', 'error']].to_string()); sys.exit(1)
    import run_tower  # noqa: F401  (puts the Day 1 scripts folder on the path)
    from config import RUNS
    mmdd = C.cut_date.iloc[0]; h0 = int(C.cut_start_h.iloc[0]); nh = int(C.cut_hours.iloc[0])

    # ---------------- 1. peak demand on the hottest workday (full-year runs)
    rows = []
    for r in B.sort_values('case').itertuples():
        if r.layer.startswith('check'): continue
        pb = peak_on_day(os.path.join(RUNS, f'partA_{r.tower}_{r.era}'), mmdd)
        pc = peak_on_day(r.run_dir, mmdd)
        if pb is None or pc is None: continue
        rows.append(dict(tower=r.tower, era=r.era, layer=r.layer, base_afternoon_peak_MW=round(pb[0], 3), case_afternoon_peak_MW=round(pc[0], 3),
                         peak_cut_MW=round(pb[0] - pc[0], 3), peak_cut_pct=round(100 * (pb[0] - pc[0]) / pb[0], 2),
                         peak_cut_W_per_m2_facade=round((pb[0] - pc[0]) * 1e6 / r.facade_m2, 2),
                         base_whole_day_peak_MW=round(pb[1], 3), whole_day_peak_cut_MW=round(pb[1] - pc[1], 3)))
    P = pd.DataFrame(rows); P.to_csv(os.path.join(RES, 'partC_peak_hottest_day.csv'), index=False)

    # ---------------- 2. power cut
    rows, curves = [], {}
    for r in C.sort_values('case').itertuples():
        m = powercut_metrics(r.run_dir, mmdd, h0, nh)
        for place, v in m.items():
            curves[(r.tower, r.era, r.layer, place)] = (v.pop('hours'), v.pop('hourly_T'))
            rows.append(dict(tower=r.tower, era=r.era, layer=r.layer, place=place, **{k: (round(x, 1) if isinstance(x, float) else x) for k, x in v.items()}))
    PC = pd.DataFrame(rows); PC.to_csv(os.path.join(RES, 'partC_powercut.csv'), index=False)

    base = PC[PC.layer == 'baseline'].set_index(['tower', 'era', 'place'])
    eff = []
    for x in PC[PC.layer != 'baseline'].itertuples():
        b = base.loc[(x.tower, x.era, x.place)]
        eff.append(dict(tower=x.tower, era=x.era, layer=x.layer, place=x.place,
                        change_T_after_4h=round(x.T_after_4h - b.T_after_4h, 2), change_T_after_8h=round(x.T_after_8h - b.T_after_8h, 2),
                        change_T_max=round(x.T_max - b.T_max, 2), change_HI_max=round(x.HI_max - b.HI_max, 2),
                        change_h_danger=x.h_danger_or_worse - b.h_danger_or_worse))
    E = pd.DataFrame(eff); E.to_csv(os.path.join(RES, 'partC_powercut_effect.csv'), index=False)

    # ---------------- figure: worst typical-floor room during the cut, baseline vs full stack
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        towers = [('skynovax', 'SkynovaX tower'), ('slender_glass', 'Slender glass tower'), ('residential', 'Residential tower')]
        fig, axs = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
        for ax, (t, name) in zip(axs, towers):
            for era, ls in (('new', '-'), ('existing', '--')):
                for lay, col, lab in (('baseline', '#d0453a', 'no SkynovaX'), ('full_stack_new', '#2a6fdb', 'full SkynovaX stack')):
                    k = (t, era, lay, 'typical floor')
                    if k in curves:
                        H, T = curves[k]
                        ax.plot(H, T, ls, color=col, lw=2, label=f'{lab}, {era} tower')
            ax.axvspan(h0, h0 + nh, color='0.92', zorder=0)
            ax.set_title(name, fontsize=10); ax.set_xlabel(f'hour on {mmdd} (grey = power cut)')
            ax.spines[['top', 'right']].set_visible(False); ax.set_xlim(6, 24)
        axs[0].set_ylabel('Hottest room on a typical floor\noperative temperature (C)')
        axs[0].legend(fontsize=7, frameon=False, loc='upper left')
        fig.suptitle('Part C – 8-hour power cut on the hottest workday (EnergyPlus, modelled)', fontsize=11)
        fig.tight_layout(); fig.savefig(os.path.join(FIG, 'partC_fig1_powercut.png'), dpi=160); plt.close(fig)
    except Exception as e:
        print('figure skipped:', e)

    # ---------------- summary
    L = ['# Day 2 – Part C: hottest-day peak and power cut', '', '**MODELLED with EnergyPlus 26.2.0, not measured.**', '',
         f'Hottest workday in the Bahrain weather file: {mmdd}. Power cut {h0}:00-{h0+nh}:00: AC, fans, lights, plugs and lifts off; people stay inside.', '',
         '## 1. Afternoon peak electricity (12:00-18:00) on the hottest workday (positive = lower peak)', '',
         md_table(P[['tower', 'era', 'layer', 'base_afternoon_peak_MW', 'peak_cut_MW', 'peak_cut_pct', 'peak_cut_W_per_m2_facade']]), '',
         'Doc 00 D3 claims the PCM alone takes 3.33-5.56 MW off the afternoon peak of the SkynovaX tower.', '',
         '## 2. Power cut, no SkynovaX: hottest room (operative temperature, C; heat index max, C)', '']
    bt = PC[PC.layer == 'baseline'][['tower', 'era', 'place', 'T_before', 'T_after_2h', 'T_after_4h', 'T_after_8h', 'T_max',
                                     'HI_max', 'HI_category', 'h_danger_or_worse', 'RH_max']]
    L += [md_table(bt), '', '## 3. What each SkynovaX layer changes during the cut (typical floor, hottest room; negative = cooler)', '']
    L += [md_table(E[E.place == 'typical floor'][['tower', 'era', 'layer', 'change_T_after_4h', 'change_T_after_8h', 'change_HI_max', 'change_h_danger']]), '',
          '## Limits', '',
          '- Modelled, not measured. One hot day from a typical weather year; a real heatwave can be hotter (see future weather later).',
          '- People are assumed to stay inside with windows closed (sealed tower). No backup generator.',
          '- Heat index depends on room humidity; EnergyPlus ignores moisture taken up by furniture and walls by default.',
          '  The "check_humidity_cap10" rows show the effect of 10x moisture buffering: use the temperature results as the main result.',
          '- Hourly averages: "after 2 h" = average of the 2nd hour of the cut.']
    open(os.path.join(RES, 'partC_summary.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
