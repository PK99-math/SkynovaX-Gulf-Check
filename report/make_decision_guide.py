"""Decision guide (drafted 16 Dec 2026): one table, tower type + city -> what to do, saving range, degrees cooler in a power cut.
Built ONLY from EnergyPlus results already in the project (no learning model: Day 4B's models failed their rules).
Rules fixed before the table was built:
  - Existing office tower with double TINTED glass (the typical Gulf case), today's weather, air-conditioning kept at its size.
  - A product is eligible only if it keeps enough daylight in ALL 12 tower-city cases (Day 4A rule: daylight of 300 lux at
    3 m from the window in at least half of working hours). This excludes the dark films.
  - "Best film" = the eligible film with the largest saving in that tower and city (electric reheat, the US baseline).
  - Saving with cooling-only air boxes is shown beside it (upper bound: rooms too cold for many hours).
  - Power cut: hottest office cooler with 3M Prestige 70 Exterior (the film used in the stress tests), SkynovaX tower,
    today's weather, default and 10x room moisture; the slender tower's power cut was not run.
Usage (from the SkynovaX folder): ~/skynovax-venv/bin/python report/make_decision_guide.py  -> report/DECISION_GUIDE.md"""
from pathlib import Path
import pandas as pd

SKY = Path(__file__).resolve().parents[1]
R4 = SKY / 'Day4_Windows' / 'results'
P = pd.read_csv(R4 / 'day4a_products.csv')
N = pd.read_csv(R4 / 'day4a_noreheat.csv')
C = pd.read_csv(R4 / 'day4a_powercut.csv')
S4B = pd.read_csv(R4 / 'day4b_saving_summary.csv')
G = pd.read_csv(SKY / 'Gap3_Measured' / 'results' / 'gap3_noreheat_summary.csv')
NAMES = {'PR40X': '3M Prestige 40 Exterior', 'PR70X': '3M Prestige 70 Exterior', 'PR70': '3M Prestige 70 (interior)',
         'CER40': '3M Ceramic 40', 'CC75': '3M Thinsulate CC75', 'SN4023': 'Guardian SN 40/23', 'SNX6227': 'Guardian SNX 62/27'}
TOWER = {'skynovax': 'Large floor plate (SkynovaX reference, 40 % glass)', 'slender_glass': 'Slender glass tower (60 % glass)'}

t = P[P.base_glass == 'dual_tint'].copy()
films = t[~t.code.str.startswith('SN')]
dark = films.groupby('code').too_dark.sum()
eligible = sorted(dark[dark == 0].index)
excluded = sorted(dark[dark > 0].index)

rows = []
for (tw, city), g in t.groupby(['tower', 'city'], sort=False):
    f = g[g.code.isin(eligible)].sort_values('saving_pct', ascending=False).iloc[0]
    co = N[(N.tower == tw) & (N.city == city) & (N.code == f.code)]
    ng = g[g.code.str.startswith('SN')].sort_values('saving_pct', ascending=False).iloc[0]
    if tw == 'skynovax':
        c = C[(C.city == city) & (C.climate == 'today')].film_lowers_max_operative_C
        lo, hi = f'{c.min():.1f}', f'{c.max():.1f}'
        cut = lo if lo == hi else f'{lo}-{hi}'
    else:
        cut = 'not run'
    rows.append({'Tower': TOWER[tw], 'City': city, 'Best film that keeps daylight': NAMES.get(f.code, f.code),
                 'Saving % (reheat / cooling-only)': f'{f.saving_pct:.1f} / ' + (f'{co.saving_pct_cooling_only.iloc[0]:.1f}' if len(co) else '-'),
                 'Likely payback, yr (US prices)': f'{f.payback_yr_likely:.0f}',
                 'Best new glass (at replacement)': f'{NAMES.get(ng.code, ng.code)}: {ng.saving_pct:.1f} %, payback {ng.payback_yr_likely:.0f} yr',
                 'Power cut: C cooler with 3M Prestige 70 Exterior': cut})
D = pd.DataFrame(rows)

def pr40x(tw, case, boxes):
    r = G[(G.tower == tw) & (G.case == case) & (G.air_boxes == boxes)].iloc[0]
    return f'{r.PR40X_pct_median:.1f} ({r.PR40X_pct_min:.1f} to {r.PR40X_pct_max:.1f})'
b = S4B[(S4B.source == 'lhs') & (S4B.climate == 'all') & (S4B.output == 'saving_pct')].iloc[0]

L = ['# Decision guide: window layer for existing Gulf office towers (draft)', '',
     'Built only from EnergyPlus results (no learning model is used: none passed its pre-registered rules in Day 4B).',
     'Script: report/make_decision_guide.py. Sources: Day4_Windows/results/day4a_products.csv, day4a_noreheat.csv,',
     'day4a_powercut.csv, day4b_saving_summary.csv; Gap3_Measured/results/gap3_noreheat_summary.csv. All modelled, not measured.', '',
     '**What to do, in one line: an exterior solar-control film that keeps daylight (or better glass when windows are replaced),',
     'chosen for heat safety; expect a modest bill saving that depends on how the air-conditioning is run.**', '',
     'Existing tower, double tinted glass, today\'s weather, air-conditioning kept at its existing size:', '',
     '| ' + ' | '.join(D.columns) + ' |', '|' + '---|' * len(D.columns)]
L += ['| ' + ' | '.join(str(v) for v in r) + ' |' for r in D.itertuples(index=False)]
L += ['', '## Read this with the table',
      f'- Eligible films (daylight kept in all 12 cases): {", ".join(NAMES.get(c, c) for c in eligible)}. Left out because offices '
      f'became too dark in some cases: {", ".join(excluded)} (3M Night Vision 25, Silver 15 External, Silver P18).',
      '- **Towers matched to measured Gulf energy use** save less (3M Prestige 40 Exterior, % of electricity, median and range of 6 cities):',
      f'  SkynovaX-type tower: {pr40x("skynovax", "AC 24/7, ~250", "electric reheat")} with 24 h air-conditioning and electric reheat, '
      f'{pr40x("skynovax", "AC 24/7, ~250", "cooling-only")} with cooling-only boxes;',
      f'  slender glass tower: {pr40x("slender_glass", "AC 24/7, ~250", "electric reheat")} and {pr40x("slender_glass", "AC 24/7, ~250", "cooling-only")}.',
      '  With more equipment instead of 24 h air-conditioning: about 1.2-3.4 % (Gap3_Measured/GAP3_REVIEW.md).',
      f'- **Other towers:** across {int(b.n)} sampled tower cases (150 towers, today and one future climate), a physically possible window change saved '
      f'{b["min"]:.2f}-{b["max"]:.1f} % (median {b["median"]:.2f} %) (Day 4B). A tower not like these two may fall anywhere in that range.',
      '- **Heat safety** (the main reason): with the film, 0 of 96 future-climate cases run short of cooling for more than 300 h a year',
      '  (40 without); in a power cut the hottest office is 3.0-5.1 C cooler across cities and climates (Day4_Windows/results/day4a_headlines.csv).',
      '- **Prices** are US prices until Bahrain quotes arrive; paybacks may change. Payback is on electricity alone.',
      '- **Weather-file timing** may make these savings about 2-5 % of their size smaller (WeatherTiming_Check/WEATHER_TIMING.md).',
      '- Interior films save about half as much as exterior films (Day 4A).']
out = SKY / 'report' / 'DECISION_GUIDE.md'
out.write_text('\n'.join(L) + '\n', encoding='utf-8')
print('\n'.join(L[:14 + len(D)]))
print('written', out.relative_to(SKY))
