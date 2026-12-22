"""Make the Day 1 figures from results/*.csv and the baseline run. Needs: pip install matplotlib pandas"""
import os, sys, json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import OUT, RUNS

BLUE, ORANGE, AQUA, GREY, TEXT, TEXT2 = '#257de0', '#f47230', '#00b894', '#b0b0b0', '#191919', '#666666'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#cccccc', 'axes.labelcolor': TEXT, 'xtick.color': TEXT2,
                     'ytick.color': TEXT2, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': '#eeeeee', 'axes.axisbelow': True})
FIG = os.path.join(OUT, 'figures'); os.makedirs(FIG, exist_ok=True)

df = pd.read_csv(os.path.join(OUT, 'day1_cases_all.csv')).set_index('case')
base = df.loc['base']
A = base['area_m2']

# 1. end uses
eu = {'Cooling (chiller)': 'elec_kWh_Cooling', 'Plug loads': 'elec_kWh_Interior Equipment',
      'Lighting': 'elec_kWh_Interior Lighting', 'Fans': 'elec_kWh_Fans', 'Pumps': 'elec_kWh_Pumps',
      'Reheat': 'elec_kWh_Heating'}
vals = {k: base[v] / A for k, v in eu.items()}
fig, ax = plt.subplots(figsize=(7, 3.2))
names = list(vals)[::-1]
ax.barh(names, [vals[n] for n in names], color=BLUE, height=0.6)
for i, n in enumerate(names):
    ax.text(vals[n] + 1, i, f'{vals[n]:.1f}', va='center', color=TEXT, fontsize=9)
ax.set_xlabel('kWh per m² of floor per year')
ax.set_title(f'Typical SkynovaX floor, plain wall: {base["EUI_kWh_m2"]:.0f} kWh/m²·yr (modelled, EnergyPlus 26.2)', loc='left', fontsize=10)
ax.grid(axis='y', visible=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig1_end_uses.png'), dpi=160); plt.close(fig)

# 2. benchmarks
fig, ax = plt.subplots(figsize=(7.5, 3.4))
rows = [
    ('Kuwait City offices, 9 buildings (measured)', 234, 404, 632, ORANGE),
    ('Almoayyed Tower, Bahrain (approx., see note)', 362, 362, 362, ORANGE),
    ('"164" in SkynovaX doc 00 = 3 Bahrain HOUSES', 164, 164, 164, GREY),
    ('This model: typical floor, good / likely / bad', df.loc['bundle_good', 'EUI_kWh_m2'], base['EUI_kWh_m2'],
     df.loc['bundle_bad', 'EUI_kWh_m2'], BLUE),
]
for i, (lab, lo, mid, hi, col) in enumerate(rows[::-1]):
    ax.plot([lo, hi], [i, i], color=col, lw=2, solid_capstyle='round')
    ax.plot([mid], [i], 'o', color=col, ms=8, mec='white', mew=2)
    txt = f'{mid:.0f}' if lo == hi else f'{lo:.0f} / {mid:.0f} / {hi:.0f}'
    ax.text(hi + 12, i, txt, va='center', fontsize=9, color=TEXT)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=9)
ax.set_xlim(0, 780); ax.set_xlabel('Electricity use, kWh per m² of floor per year')
ax.grid(axis='y', visible=False)
ax.set_title('Model vs. published numbers (not like-for-like: see report)', loc='left', fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig2_benchmarks.png'), dpi=160); plt.close(fig)

# 3. tornado (one-at-a-time)
lab = {'plugs_low': 'Plug loads 5.4 W/m² (vs 8.1)', 'plugs_high': 'Plug loads 10.8 W/m²',
       'lights_high': 'Lighting 10.8 W/m² (older lamps)', 'wwr_30': 'Window-to-wall 30%', 'wwr_60': 'Window-to-wall 60%',
       'shgc_040': 'Glass SHGC 0.40 (vs 0.22)', 'wall_abs_050': 'Wall absorptance 0.5 (lighter)',
       'wall_abs_090': 'Wall absorptance 0.9 (darker)', 'infil_x0.5': 'Air leakage x0.5', 'infil_x2': 'Air leakage x2',
       'dense_10m2pp': '10 m² per person (vs 18.6)', 'setpoint_22.5': 'Cooling setpoint 22.5 °C (vs 24)',
       'water_cooled': 'Water-cooled chillers (COP 6.28)', 'economizer': 'Air-side economizer',
       'no_daylighting': 'No daylight dimming'}
d = pd.Series({lab[k]: df.loc[k, 'EUI_kWh_m2'] - base['EUI_kWh_m2'] for k in lab}).sort_values(key=abs)
fig, ax = plt.subplots(figsize=(7.5, 4.6))
ax.barh(d.index, d.values, color=[ORANGE if v > 0 else BLUE for v in d.values], height=0.6)
for i, v in enumerate(d.values):
    ax.text(v + (0.5 if v >= 0 else -0.5), i, f'{v:+.1f}', va='center', ha='left' if v >= 0 else 'right', fontsize=8, color=TEXT)
ax.axvline(0, color='#888888', lw=1)
ax.set_xlabel(f'Change in EUI vs baseline ({base["EUI_kWh_m2"]:.1f} kWh/m²·yr)')
ax.set_title('Which inputs matter (one change at a time, preliminary)', loc='left', fontsize=10)
ax.grid(axis='y', visible=False); ax.set_xlim(-28, 20)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig3_sensitivity.png'), dpi=160); plt.close(fig)

# 4. timestep convergence
ts = pd.Series({4: df.loc['ts4', 'EUI_kWh_m2'], 6: base['EUI_kWh_m2'], 12: df.loc['ts12', 'EUI_kWh_m2'],
                20: df.loc['ts20', 'EUI_kWh_m2']})
fig, ax = plt.subplots(figsize=(5.5, 3))
ax.plot(ts.index, ts.values, '-o', color=BLUE, lw=2, ms=7, mec='white', mew=1.5)
ax.plot([20], [df.loc['condfd_ts20', 'EUI_kWh_m2']], 's', color=ORANGE, ms=9, mfc='none', mew=2, label='CondFD (PCM-ready solver), 20/h')
for x, y in ts.items():
    ax.text(x, y + 0.12, f'{y:.2f}', ha='center', fontsize=8, color=TEXT)
ax.set_xlabel('Timesteps per hour'); ax.set_ylabel('EUI, kWh/m²·yr')
ax.set_ylim(ts.min() - 1, ts.max() + 1); ax.legend(frameon=False, fontsize=8, loc='lower right')
ax.set_title('Timestep check: < 1% change from 6 to 20 per hour', loc='left', fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig4_timestep.png'), dpi=160); plt.close(fig)

# 5. where the zone heat comes from
g = {'Plug loads': base['gain_equip_GJ'], 'Lighting': base['gain_lights_GJ'], 'People': base['gain_people_GJ'],
     'Windows (net)': base['gain_window_GJ'] + base['loss_window_GJ'],
     'Air leakage (net)': base['gain_infil_GJ'] + base['loss_infil_GJ'],
     'Opaque walls (net)': base['gain_opaque_GJ'] + base['loss_opaque_GJ']}
tot = sum(g.values())
names = list(g)[::-1]
fig, ax = plt.subplots(figsize=(7, 3.2))
cols = [ORANGE if n.startswith('Opaque') else BLUE for n in names]
ax.barh(names, [g[n] / tot * 100 for n in names], color=cols, height=0.6)
for i, n in enumerate(names):
    ax.text(g[n] / tot * 100 + 0.8, i, f'{g[n]/tot*100:.1f}%', va='center', fontsize=9, color=TEXT)
ax.set_xlabel('Share of yearly sensible heat the air-conditioning removes from the rooms (%)')
ax.set_title('Typical floor: opaque walls bring in only ~1.6% of the room heat', loc='left', fontsize=10)
ax.grid(axis='y', visible=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig5_heat_sources.png'), dpi=160); plt.close(fig)

# 6. monthly electricity of the baseline
m = pd.read_csv(os.path.join(RUNS, 'day1_base', 'out', 'eplusmtr.csv'))
m['mon'] = m['Date/Time'].str.strip().str[:2].astype(int)
tc = [c for c in m.columns if c.startswith('Electricity:Facility')][0]
cc = [c for c in m.columns if c.startswith('Cooling:Electricity')][0]
mm = m.groupby('mon')[[tc, cc]].sum() / 3.6e6 / A
fig, ax = plt.subplots(figsize=(7, 3))
x = mm.index
ax.bar(x, mm[tc] - mm[cc], color=GREY, width=0.7, label='Everything else')
ax.bar(x, mm[cc], bottom=mm[tc] - mm[cc], color=BLUE, width=0.7, label='Chiller')
ax.set_xticks(x); ax.set_xticklabels(list('JFMAMJJASOND'))
ax.set_ylabel('kWh/m² per month'); ax.legend(frameon=False, fontsize=8)
ax.set_title('Monthly electricity, typical floor (Bahrain TMYx weather)', loc='left', fontsize=10)
ax.grid(axis='x', visible=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig6_monthly.png'), dpi=160); plt.close(fig)
mm.to_csv(os.path.join(OUT, 'baseline_monthly_kWh_per_m2.csv'))
print('figures in', FIG)
