"""
Gap 4 - claims table: every checkable claim of the original SkynovaX documents, rated by the rule in
Gap4_Check/CLAIMS_RULE.md (committed 04e4ef0, 14 Dec 2026 16:56, BEFORE this script was written).
Numbers are read from the evidence files where they are stored as data; where a number exists only as text in a
results summary, it is typed here and the file is named. Only the Python standard library.
Writes Gap4_Check/results/claims_table.csv and Gap4_Check/results/CLAIMS_TABLE.md.
Usage:  python3 Gap4_Check/scripts/build_claims_table.py
"""
import csv, math, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); G4 = os.path.dirname(HERE); SKY = os.path.dirname(G4)
OUT = os.path.join(G4, 'results'); os.makedirs(OUT, exist_ok=True)
P = lambda *a: os.path.join(SKY, *a)
rows = lambda f: list(csv.DictReader(open(P(f))))

# ---------- evidence read from data files ----------
D3 = {r['claim'][:20]: r for r in rows('Day3_Uncertainty/results/day3_claims.csv')}
d3 = lambda key: (float(D3[key]['P50']), float(D3[key]['best_sample']))
COOL_PCT = d3('Coating cuts cooling')            # % of cooling electricity, coating walls+roof+window film
SAVE_GWH = d3('Saves >= 20.1 GWh/yr')            # GWh/yr, same SkynovaX stack
TOT_GWH = d3('Total >= 21.1 GWh/yr')
INP = {r['id']: r for r in rows('Day3_Part0/inputs/part0_inputs_and_sources.csv')}
iv = lambda n, col: float(INP[n][col])
cols = list(rows('Day3_Part0/inputs/part0_inputs_and_sources.csv')[0].keys())   # name, bad, likely, good, ...
BAD, LIK, GOOD = cols[1], cols[2], cols[3]
fog_rate = lambda eff, lwc: eff * lwc * 2.0 * 2.0 * 3600 / 1000      # L/h per 2 m2 panel at the doc's 2 m/s
FOG_L_H = (fog_rate(iv('fog_eff', LIK), iv('fog_lwc', LIK)), fog_rate(iv('fog_eff', GOOD), iv('fog_lwc', GOOD)))
VS = {r['facade']: r for r in rows('Day3_Part0/results/part0_vertical_sun.csv')}
WALL_SUN = float(VS['all four (area-weighted)']['annual_mean_kWh_m2_day']) * 365
GP = [r for r in rows('Day3_Part0/results/part0_graphene_power.csv')]
PV_LIK = st.median(float(r['PV_needed_per_node_cm2']) for r in GP if r['case'] == 'likely')
PV_BEST = min(float(r['PV_needed_per_node_cm2']) for r in GP if r['case'] == 'good')
CC = {r['case']: r for r in rows('Day3_Part0/results/part0_carbon_capture.csv')}
FOAM = {r['case']: r for r in rows('Day3_Part0/results/part0_storage_foam_panels.csv')}
A4 = [r for r in rows('Day4_Windows/results/day4a_runs.csv') if r['name'].startswith('d4a_skynovax_') and r['name'].endswith('_today_dual_tint__none')]
HVAC = [sum(float(r[f'elec_kWh_{u}']) for u in ('Cooling', 'Fans', 'Pumps', 'Heating')) / float(r['elec_kWh_total']) * 100 for r in A4]
BM = [float(r['EUI_kWh_m2_yr']) for r in rows('Gap3_Measured/inputs/gap3_benchmarks.csv') if r['measured'].startswith('yes')]
GRID = next(r for r in csv.reader(open(P('Day4_Windows/inputs/economics_and_grid.csv'))) if r and r[0] == 'grid_factor_bahrain')
GRID_LIK, GRID_LOW = float(GRID[2]), float(GRID[1])
# prototype data (the only MEASURED data in the project)
PROTO = rows('SkynovaX-Adaptive-Facade/SkynovaX-Adaptive-Facade/software/SkynovaX_Baseline.csv')
def tdew(T, RH, a=17.62, b=243.12):
    g = math.log(RH / 100) + a * T / (b + T); return b * g / (a - g)
GAP = min((float(r['Internal Temperature']) - tdew(float(r['External Temperature']), float(r['External Humidity'])), r['Timestamp']) for r in PROTO)
DIFF = [abs(float(r['External Temperature']) - float(r['Internal Temperature'])) for r in PROTO]
N_ALERT = sum(d > 2.0 for d in DIFF); RH_MAX = max(float(r['External Humidity']) for r in PROTO)
# arithmetic re-checks of the documents' own physics (doc 00 constants 17.625 / 243.04)
td00 = lambda T, RH: tdew(T, RH, 17.625, 243.04)
DP_DAY = (td00(38.5, 41), td00(41.6, 64))
def rho_v(T, RH):
    es = 6.1094 * math.exp(17.625 * T / (T + 243.04)); return RH / 100 * es * 100 * 0.018015 / (8.314 * (T + 273.15)) * 1000
AH = (rho_v(38.5, 41), rho_v(41.6, 64))
RHO_CO2 = 415e-6 * 101325 * 0.04401 / (8.314 * 313.15) * 1000
Q_RAD_DOC02 = 0.95 * 5.67e-8 * (293 ** 4 - 273 ** 4)
TD_DOC02 = tdew(20, 90)
CAOH2 = 44.01 / 74.092; MGO = 44.01 / 40.304

# ---------- rule (CLAIMS_RULE.md) ----------
def ratio(lo, hi, v):
    if v <= 0: return math.inf
    return 1.0 if lo <= v <= hi else (lo / v if v < lo else v / hi)
def rate(lo, hi, likely, single=False, opposite=False):
    if single: lo, hi = lo * 0.9, hi * 1.1                       # detail 2
    if opposite or likely <= 0: return 'WRONG', math.inf          # detail 5
    r = ratio(lo, hi, likely)
    return ('RIGHT' if r == 1.0 else 'PARTLY' if r <= 5 else 'WRONG'), r   # rule A + detail 3; detail 4 = likely only

T = []
def num(id_, layer, claim, where, claimed, lo, hi, likely, best, unit, etype, efile, work, single=False, opposite=False):
    rt, r = rate(lo, hi, likely, single, opposite)
    lo2, hi2 = (lo * 0.9, hi * 1.1) if single else (lo, hi)
    rb = math.inf if (opposite and best <= 0) else ratio(lo2, hi2, best) if best is not None else None
    T.append(dict(id=id_, layer=layer, claim=claim, where_made=where, claimed=claimed, our_likely=sig(likely),
                  our_best='' if best is None else sig(best), unit=unit, x_off_likely=fx(r), x_off_best='' if rb is None else fx(rb),
                  rating=rt, how_rated='rule (number)', evidence_type=etype, evidence_file=efile, working_and_reason=work))
def judge(id_, layer, claim, where, claimed, our, rt, etype, efile, reason, how='judgement (detail 6)'):
    T.append(dict(id=id_, layer=layer, claim=claim, where_made=where, claimed=claimed, our_likely=our, our_best='', unit='',
                  x_off_likely='', x_off_best='', rating=rt, how_rated=how, evidence_type=etype, evidence_file=efile, working_and_reason=reason))
def follows(id_, layer, claim, where, claimed, parent, note=''):
    p = next(t for t in T if t['id'] == parent)
    T.append(dict(id=id_, layer=layer, claim=claim, where_made=where, claimed=claimed, our_likely=f'scales with {parent}', our_best='',
                  unit='', x_off_likely=p['x_off_likely'], x_off_best=p['x_off_best'], rating=p['rating'], how_rated=f'follows {parent} (detail 9)',
                  evidence_type=p['evidence_type'], evidence_file=p['evidence_file'], working_and_reason=('conversion of ' + parent + ' with the document\'s own factors. ' + note).strip()))
def untested(id_, layer, claim, where, claimed, reason):
    judge(id_, layer, claim, where, claimed, '-', 'NOT TESTED', '-', '-', reason, how='not tested')
def sig(v):
    if not isinstance(v, float): return str(v)
    return f'{v:,.0f}' if abs(v) >= 1000 else f'{v:.3g}'
def fx(r):
    return '' if r is None else ('inf' if r == math.inf else f'{r:.2f}')

M = 'MODELLED (EnergyPlus)'; CALC = 'CALCULATION (published inputs)'; PUB = 'PUBLISHED'; MEAS = 'MEASURED (own sensor data)'
LAB = 'lab/material property - no sample was made or tested in this study'

# ===== 1. Nano-ceramic coating (doc 01, doc 00 B) =====
num('C01', 'Coating', 'Coating cuts cooling electricity by 20-30 %', 'doc 01 8.4; doc 00 B4; README', '20-30 % of cooling', 20, 30,
    COOL_PCT[0], COOL_PCT[1], '% of cooling electricity', M, 'Day3_Uncertainty/results/day3_claims.csv (P50, best_sample)',
    '120 sampled reference towers, SkynovaX stack = coating walls + roof + window film (more than the coating alone, so generous to the claim). Doc 01 8.4 says "20-30 % of annual building energy loads"; doc 00 B4 uses it as % of cooling - rated as doc 00 uses it (as % of total electricity it would be even further off).')
num('C02', 'Coating', 'Coating saves 20.1-30.1 GWh/yr on the reference tower', 'doc 00 B4', '20.1-30.1 GWh/yr', 20.1, 30.1,
    SAVE_GWH[0], SAVE_GWH[1], 'GWh/yr', M, 'Day3_Uncertainty/results/day3_claims.csv', 'same samples as C01.')
follows('C03', 'Coating', 'Coating avoids 18,118-27,178 t CO2/yr (181-272 kg per m2 facade)', 'doc 00 B4', '18,118-27,178 t/yr', 'C02')
follows('C04', 'Coating', 'Coating saves US$1.71-2.56 million/yr; US$342-641 per m2 over its life', 'doc 00 B4, B5', 'US$1.71-2.56 M/yr', 'C02')
follows('C05', 'Coating', 'Coating saves 201-301 kWh electricity per m2 of facade', 'doc 00 B4', '200.8-301.2 kWh/m2', 'C02', 'C02 divided by 100,000 m2 of facade. (Day 2 modelled black -> coated walls alone: 11.2 kWh/m2, partD_verdict.csv row 3.) [changed 14 Dec after the independent review: was rated on its own at 17.9x]')
lik_b3 = (0.95 - (0.2797 + 0.3543) / 2) * WALL_SUN; best_b3 = lik_b3
num('C06', 'Coating', 'Coating keeps 553-622 kWh/m2/yr of sun heat off the wall (vs a black wall, absorptance 0.95)', 'doc 00 B3', '553-622 kWh/m2/yr',
    552.6, 621.8, lik_b3, best_b3, 'kWh/m2/yr', CALC, 'Day3_Part0/results/part0_vertical_sun.csv; partD_verdict.csv row 3 (real Gulf walls absorptance 0.70)',
    f'as stated (black wall 0.95 minus the coating\'s 0.2797-0.3543 from doc 00 B1) x our wall sun {WALL_SUN:.0f} kWh/m2/yr. Right as arithmetic, BUT black walls are not the real baseline: against a real Gulf wall (0.70) it is about {(0.70 - 0.317) * WALL_SUN:.0f} kWh/m2/yr. [changed 14 Dec after the independent review: was rated against the 0.70 wall, i.e. a different claim]')
num('C07', 'Coating', 'Coating pays back in 4.7-8.4 months', 'doc 00 B5; README', '4.7-8.4 months', 4.7, 8.4,
    11 / (SAVE_GWH[0] * 1e6 / 1e5 * 0.0851) * 12, 10 / (SAVE_GWH[1] * 1e6 / 1e5 * 0.0851) * 12, 'months', CALC + ' from ' + M,
    'Day3_Uncertainty/results/day3_claims.csv + doc 00 cost and price',
    'payback = cost / (GWh x 1e6 / 100,000 m2 x US$0.0851/kWh); likely cost US$11/m2 (doc range 10-12), best US$10/m2 with the best sample. Credits the whole stack saving to the coating (generous).')
untested('C08', 'Coating', 'Coating reflects 64.6-72.0 % of sunlight (SRI 80-90); emissivity 0.95', 'doc 00 B1; doc 01 8.3; README', '64.6-72.0 %', LAB + ' (SRI never measured).')
untested('C09', 'Coating', 'Window/water zones keep SRI 80+ while staying perfectly clear', 'doc 01 8.3', 'SRI 80+, clear',
         'not tested; likely impossible (a clear film transmits visible light, about half of the sun\'s energy) but no calculation was done in this study.')
untested('C10', 'Coating', 'Peak wall surface 29.5-33.3 C cooler than a dark wall (doc 01: 15-30 C)', 'doc 00 B2; doc 01 8.4; README', '15-33 C', 'surface temperatures were not reported by the EnergyPlus runs.')
untested('C11', 'Coating', 'Coated wall peak <= 58 C, below the coating\'s 80 C limit', 'doc 00 B2', '<= 58 C', 'surface temperatures not reported.')
for i, (c, v) in enumerate([('Pencil hardness 5H-7H', 'doc 01 3'), ('Water contact angle > 100 deg (> 120 deg with topcoat)', 'doc 01 3'),
                            ('> 90 % property retention after 1,000 h UV (> 95 % gloss after 4,000 h ASTM G154)', 'doc 01 3, 8.4'),
                            ('Works from -20 to 80 C without degradation', 'doc 01 3'), ('Salt spray > 3,000 h (ISO 9227)', 'doc 01 8.4'),
                            ('Abrasion > 10,000 Taber cycles', 'doc 01 8.4'), ('Lifespan 5-10 yr (base) / 20-25 yr (enhanced)', 'doc 01 5, 8.2'),
                            ('Self-healing of micro-cracks (dynamic disulfide bonds)', 'doc 01 2.3'), ('Cleaning every 6-12 months instead of monthly', 'doc 01 5, 8.6')]):
    untested(f'C{12 + i}', 'Coating', c, v, c.split(' ', 1)[-1] if False else '-', LAB + '.')
untested('C22', 'Coating', 'Materials are non-toxic and fully recyclable where feasible; low-VOC', 'doc 01 6', '-', 'not tested.')
untested('C21', 'Coating', 'Cost US$9.50-21/m2 prototype; US$10-12/m2 industrial; ~US$0.45/m2/yr amortised', 'doc 01 7, 8.5', 'US$10-12/m2', 'no supplier quote for this coating was obtained.')

# ===== 2. Water: dew and fog (doc 02, doc 00 A, C) =====
num('W01', 'Water', 'Night-sky (radiative) cooling gives 150 W/m2', 'doc 02 2.3', '150 W/m2', 150, 150, 81, 100, 'W/m2', CALC,
    'New_results/01_Dew_Mode_Real_Results.md (flat surface: sky formula ~62, weather file ~100; likely = middle 81)',
    f'doc 02\'s own formula with its own inputs gives {Q_RAD_DOC02:.1f} W/m2, not 150 (doc 00 already corrected it to 98).', single=True)
num('W02', 'Water', 'Night-sky cooling gives 98 W/m2 (corrected value)', 'doc 00 C1; README', '98 W/m2', 98, 98, 81, 100, 'W/m2', CALC,
    'New_results/01_Dew_Mode_Real_Results.md', 'likely = middle of 62-100 (flat surface); doc 00 applies it to the vertical facade, which sees about half the sky (Finding 01). [changed 14 Dec after the independent review: likely was the top of the range, 100 -> RIGHT]', single=True)
num('W03', 'Water', 'Dew mode collects 412 L per m2 of facade per year (41,201 m3 for the tower)', 'doc 00 C1-C3; README', '412 L/m2/yr', 412, 412, 0.1, 20.9,
    'L/m2/yr', 'MODELLED (hourly physics, 1,000 simulated years)', 'New_results/01_Dew_Mode_Real_Results.md (facade 0.1 likely; roof 30 deg up to 20.9)',
    'best = roof panel, optimistic end (not the facade). Tower total ~7 m3/yr (1-43), not 41,201.', single=True)
num('W03b', 'Water', 'Dew gives 1.87 L/m2 per 12-hour night (0.156 L/m2/h)', 'doc 00 C1', '1.87 L/m2/night', 1.87, 1.87, 0.14, 0.59, 'L/m2 per dew night', 'MODELLED (hourly physics)',
    'New_results/01_Dew_Mode_Real_Results.md (validation table: 0.14 L/m2 on dew nights; best night 0.59; ceiling ~0.8)', 'added 14 Dec (missing claim found by the independent review).', single=True)
judge('W04', 'Water', 'Bahrain nights make dew mode realistic (surface only 1.3-3.1 C below the air)', 'doc 00 A2', 'dew mode realistic',
      'dew forms, but 0.1 L/m2/yr on a facade; 5.7 on a tilted roof', 'PARTLY', 'MODELLED', 'New_results/01_Dew_Mode_Real_Results.md',
      'true only on low-tilt roofs and in small amounts; not on the facade where the design puts it.')
follows('W05', 'Water', 'Dew water saves 144-185 MWh, 130-167 t CO2 and US$82,402 of desalination per year (0.0166 % of Bahrain\'s municipal water)', 'doc 00 C6', '144-185 MWh/yr', 'W03', 'scales with the water volume.')
follows('W06', 'Water', 'Using the dew water in evaporative HVAC saves up to 8.62 GWh/yr more', 'doc 00 C7', '8.62 GWh/yr', 'W03', 'scales with the water volume.')
num('W07', 'Water', 'Fog mesh yields 2.4-2.8 L per hour per 2 m2 panel', 'doc 02 3.2 (2.4); doc 00 C4 (2.8)', '2.4-2.8 L/h', 2.4, 2.8, FOG_L_H[0], FOG_L_H[1],
    'L/h per panel', CALC, 'Day3_Part0/inputs/part0_inputs_and_sources.csv (fog_eff, fog_lwc likely/good)',
    'yield = mesh efficiency x fog water content x 2 m/s (doc) x 2 m2; doc uses efficiency 0.80 and the advection-fog water content 0.2 g/m3; measured meshes 0.05-0.25, Gulf radiation fog ~0.1 g/m3.')
num('W08', 'Water', 'Peak day of 35 L/m2 on a full fog day (doc 00 gets 37.3)', 'doc 00 C4; doc 02 6.1', '35 L/m2/day', 35, 35,
    FOG_L_H[0] / 2 * 16, FOG_L_H[1] / 2 * 16, 'L/m2/day', CALC + ' + airport records', 'Day3_Part0/results/part0_claims_vs_evidence.csv row 21; part0_inputs_and_sources.csv',
    'no full fog day in Bahrain 2011-2025; longest spell 16 h; likely = likely rate x 16 h, best = best rate x 16 h.', single=True)
num('W09', 'Water', 'Facade gives 500-2,000 L/m2/yr (dew + ~63 fog hours); 2.5-10 million L for 5,000 m2', 'doc 00 C5; doc 02 6.2', '500-2,000 L/m2/yr', 500, 2000,
    0.64 + 0.1, 2.68 + 0.4, 'L/m2/yr', 'MODELLED + airport records', 'Day3_Part0/results/part0_claims_vs_evidence.csv row 20; New_results/01_Dew_Mode_Real_Results.md',
    'fog likely 0.64 (best 2.68) L/m2/yr from 8 fog hours a year + facade dew 0.1 (best 0.4).')
num('W10', 'Water', 'Harvested water in evaporative HVAC loops cuts cooling energy by 15-20 %', 'doc 02 5.1', '15-20 %', 15, 20,
    15 * 7 / 44928, 15 * 43 / 44928, '% of cooling', CALC, 'Day3_Part0/results/part0_claims_vs_evidence.csv row 18',
    '15 % needs 44,928 m3/yr; dew gives ~7 m3 (best 43): achievable cut = 15 % x 7/44,928.')
follows('W11', 'Water', 'Fog system offsets 100-150 kg CO2 per m2 facade per year', 'doc 02 6.2', '100-150 kg/m2/yr', 'W10',
        'Even if the WHOLE modelled SkynovaX stack is credited: 21 kg/m2 likely (2.324 GWh x 0.902 / 100,000), still 4.8x short.')
untested('W12', 'Water', 'Water costs < US$0.05/L; payback 3-5 yr commercial, 5-7 yr residential', 'doc 02 6.2', '< US$0.05/L', 'no cost model was built (it would follow W09, which is ~700x lower).')
MESH_FILE = 'Gap4_Check/mesh_exposure/results/mesh_ratings.csv'
MESH_ETYPE = 'MODELLED (first principles + standards + published field evidence; not a lab test)'
MESH = list(csv.DictReader(open(os.path.join(os.path.dirname(OUT), 'mesh_exposure', 'results', 'mesh_ratings.csv'))))
for i, (c, v) in enumerate([('316L + TiO2 mesh "PASSED" > 1,000 h UV and >= 1,000 h salt spray; > 80 % self-cleaning after 1 year of field operation (note: the text says these tests were done, but the README says no layer was built or tested)', 'doc 02 4.2'),
                            ('350 um pores and 35-45 deg tilt solve clogging, re-evaporation and stagnation', 'doc 02 3.3, 7'),
                            ('316L mesh lasts 15-25 years outdoors (doc 02 6.2 uses a 10-15 yr life - the document disagrees with itself)', 'doc 02 4.1, 6.2'), ('Dropwise condensation 50-100 W/m2 vs filmwise 5-10 W/m2', 'doc 02 3.1'),
                            ('Static vapour condensation gives 0.036 kg/h per panel (mass-transfer coefficient 0.0005 kg/m2.s)', 'doc 02 3.2')]):
    if i in (0, 2):                                   # W13 (split into W13a-c) and W15: from the mesh exposure check, 15 Dec (NOTES_LOG)
        for m in MESH if i == 0 else []:
            if m['row'].startswith('W13'):
                judge(m['row'], 'Water', m['claim'] + ' (part of: ' + c + ')', v, '-', '-', m['rating'], 'none (no test); context: first principles + standards', MESH_FILE,
                      m['reason'] + '. The word "passed" is unsupported: no test was done (README); to be corrected in the public repo. NOT TESTED + note decided by Pratham 14 Dec; split into W13a-c with exposure context 15 Dec (mesh check, rule fixed before the run).', how='not tested')
        if i == 2:
            m = next(m for m in MESH if m['row'] == 'W15')
            judge('W15', 'Water', c, v, '15-25 yr', 'both cases: see working', m['rating'], MESH_ETYPE, MESH_FILE,
                  m['reason'] + '. Rated by rule B (Pratham 15 Dec, committed e64b236 before the run): MODEL + published field evidence, NOT a lab test; the thick wire (0.25 mm) survives both cases, the thin one (0.10 mm) fails the plateau case. Measured Gulf field data (Mameng et al. 2016, 2017; added 17 Dec after the run as a check only, rating unchanged - option A, Pratham 17 Dec, NOTES_LOG): 316L sheets on the Dubai shore (ISO 9223 CX) had deepest pits of 80-120 um after 2 yr and 98-185 um after 4 yr, deeper than both cases and the 80 um bound, so the likely wire would be pierced in about 2 yr there; 14 km inland only etching under 25 um after 4 yr; no data between 0 and 14 km or past 4 yr. This supports PARTLY: fails at the shore, unproven inland (Gap4_Check/mesh_exposure/GULF_FIELD_EVIDENCE.md).', how='rule B (mesh plan section 10)')
        continue
    untested(f'W{13 + i}', 'Water', c, v, '-', LAB + '.' if i < 4 else 'a calculation: the arithmetic reproduces (1e-5 kg/s) but the formula\'s units do not work; not modelled. [reason corrected 14 Dec after the independent review]')
untested('W18', 'Water', 'Benchmark yields: CloudFisher 3-30, Chile 1-10, IIT Ropar 10-25, Namibia 12-28 L/m2/day', 'doc 02 6.1', '-', 'published benchmarks; not checked against their sources (no web search in this check).')

# ===== 3. PCM (doc 03, doc 00 D) =====
judge('P01', 'PCM', '10-20 mm facade PCM stores 0.6-1.0 kWh/m2', 'doc 03 9; doc 00 D2', '0.6-1.0 kWh/m2', '10 mm: 0.42; 20 mm: 0.85 kWh/m2', 'PARTLY', CALC,
      'EnergyPlus_Day2/results/partD_verdict.csv row 5', 'only true for the thicker end (15-25 mm needed for 0.6-1.0).')
judge('P02', 'PCM', 'PCM gives 60-100 MWh of DAILY heat storage for the tower', 'doc 00 D2; README', '60-100 MWh/day', 'full melt-refreeze cycle on 1 % of wall-days', 'WRONG', M,
      'EnergyPlus_Day2/results/partD_verdict.csv row 6', 'the PCM stays liquid on 96 % of summer wall-days, so the daily storage is not used.')
num('P03', 'PCM', 'PCM takes 3.33-5.56 MW off the afternoon peak', 'doc 00 D3; README', '3.33-5.56 MW', 3.33, 5.56, 0.0, 0.04, 'MW', M,
    'EnergyPlus_Day2/results/partD_verdict.csv rows 4 and 9', 'summer 12-18 h: 0.01-0.04 MW; hottest day PCM alone -0.057 to +0.015 MW = zero within uncertainty (detail 5).', opposite=True)
judge('P04', 'PCM', 'PCM melts by day and refreezes at night (12-24 h recharge)', 'doc 03 6, 10', 'daily cycle', 'full cycle on 1 % of wall-days', 'WRONG', M,
      'EnergyPlus_Day2/results/partD_verdict.csv row 6', 'contradicted by the model.')
judge('P05', 'PCM', 'Night purge (vents open when outdoor air <= setpoint - 2 C) is the PRIMARY way to refreeze the PCM', 'doc 03 6', 'primary refreeze method', '0 of 184 May-Oct nights reach 22 C', 'PARTLY', 'WEATHER DATA (TMYx typical year)',
      'EnergyPlus_Day2/results/partD_verdict.csv row 7', 'Bahrain summer nights never get cool enough. Works on cool-season nights only. PARTLY decided by Pratham 14 Dec (was WRONG; judgement row).', how='judgement (detail 6) - decided by Pratham')
judge('P06', 'PCM', 'PCM delays heat by 6-12 h / keeps rooms cooler', 'doc 03 2', 'noticeable delay', 'hottest room after 8 h: -0.1 to +0.1 C', 'WRONG', M,
      'EnergyPlus_Day2/results/partD_verdict.csv row 10', 'no measurable effect in summer (detail 5).')
judge('P11', 'PCM', 'Rooftop sky panels ensure complete re-solidification on warm summer nights', 'doc 03 6', 'complete refreeze', 'doc 00 D5 (the project\'s own calculation): 11-37 % of the nightly refreeze', 'WRONG', CALC,
      'SkynovaX-Adaptive-Facade/.../docs/engineering/source/00_Calculations_Step_by_Step.docx section D5', 'contradicted by the project\'s own numbers. Added 14 Dec (missing claim found by the independent review).')
untested('P07', 'PCM', 'Rooftop sky panels give 11-37 % of the nightly refreeze (0.86-1.72 GWh/yr)', 'doc 00 D5', '0.86-1.72 GWh/yr', 'sky panels were not modelled.')
untested('P08', 'PCM', 'With the coating, the PCM holds 67-141 % of the absorbed sun heat', 'doc 00 D4', '67-141 %', 'not modelled as such (it depends on P02, which fails).')
untested('P09', 'PCM', '>= 90 % latent heat kept after 3,000 cycles; 80-90 % after 5-10 yr', 'doc 03 2, 12', '>= 90 %', LAB + '.')
untested('P10', 'PCM', 'Design specs: conductivity >= 0.8 W/m.K, cassette gradient < 2-3 C, roof cassettes 0.8-1.5 kWh/m2, plaster 0.2-0.4 kWh/m2, modules <= 30 kg', 'doc 03 3-5, 9; doc 00 D2', '-', LAB + '; grouped because all are untested design specifications.')

# ===== 4. Carbon capture (doc 04, doc 00 E) =====
judge('K01', 'Carbon capture', 'Tiles capture 79.5 t CO2/yr (0.09 mmol/g x 550 g x 2 cycles/day)', 'doc 00 E1; doc 04 6; README', '79.5 t/yr',
      f'{float(CC["likely"]["capture_t_per_yr"]):.1f} t/yr with the doc\'s own inputs (range {float(CC["bad"]["capture_t_per_yr"]):.0f}-{float(CC["good"]["capture_t_per_yr"]):.0f})', 'NOT TESTED',
      CALC, 'Day3_Part0/results/part0_carbon_capture.csv', 'arithmetic holds; the sorbent capacity was never measured, so the claim itself is not tested. For scale: 0.063 % of the tower\'s own electricity CO2 (row K02 "capture is a meaningful benefit" was removed 14 Dec: no document says this - independent review).', how='not tested (arithmetic checked)')
judge('K03', 'Carbon capture', 'Regeneration energy 50-101 MJ/kg CO2 is reasonable ("not unexpected") for direct air capture', 'doc 04 6', 'reasonable',
      f'{float(CC["likely"]["regen_heat_GJ_per_t"]):.0f} GJ/t = {float(CC["likely"]["x_times_commercial_DAC"]):.1f}x commercial DAC', 'PARTLY', CALC + ' + ' + PUB,
      'Day3_Part0/results/part0_carbon_capture.csv', 'about 11x the energy of commercial direct air capture (~7 GJ/t). The doc itself calls it "large" and 75.7 GJ/t is inside its own 50-101 MJ/kg. PARTLY decided by Pratham 14 Dec (was WRONG; judgement row).', how='judgement (detail 6) - decided by Pratham')
judge('K04', 'Carbon capture', 'A fan under 0.20 W per tile keeps the tile carbon-negative', 'doc 00 E3-E4', '< 0.20 W', 'holds only with wind-driven flow or a tiny sorbent face', 'PARTLY',
      CALC, 'Day3_Part0/results/part0_claims_vs_evidence.csv row 4', 'docs 00 and 04 disagree on the air flow; with doc 04\'s flow a fan needs 11-75 W per m2 of sorbent face.')
judge('K05', 'Carbon capture', 'Tiles stay carbon-negative (net CO2 removal)', 'doc 00 E4-E5', 'net removal',
      f'grid heat: {float(CC["likely"]["net_removal_if_heat_from_grid_t"]):.0f} t/yr (adds CO2); free solar heat: about zero (-7 t/yr)', 'WRONG', CALC,
      'Day3_Part0/results/part0_carbon_capture.csv; part0_claims_vs_evidence.csv row 5', 'adds CO2 with grid heat; about zero even with free solar heat (detail 5).')
num('K06', 'Carbon capture', 'Regeneration can be fully solar-powered with a 0.05-0.10 m2 collector per tile', 'doc 00 E5', '0.05-0.10 m2', 0.05, 0.10, float(CC['likely']['solar_collector_m2_per_tile']),
    min(float(CC[k]['solar_collector_m2_per_tile']) for k in CC), 'm2 per tile', CALC, 'Day3_Part0/results/part0_carbon_capture.csv (solar_collector_m2_per_tile)',
    'area is right; BUT one of the two daily cycles is at night, so heat storage is also needed (not in the claim). [changed 14 Dec after the independent review: likely was 0.115, the middle of a range mixing other cases]')
untested('K07', 'Carbon capture', 'Regeneration temperature (40-80 C, 85-95 C in doc 04; 50-80 C in doc 00 E5); cycle 120 min vs 2 cycles/day', 'doc 04 4, 5, 11; doc 00 E5', '-', 'the document contradicts itself; which value is right was not tested.')
untested('K08', 'Carbon capture', 'Material claims: ZIF-8 front layer keeps water out; UiO-66-NH2 + amines water-stable and selective at 400 ppm; pressure drop 45-90 Pa', 'doc 04 5, 7', '-', LAB + '.')
untested('K10', 'Carbon capture', 'Cassette lifetimes and "no toxic amine vapours"', 'doc 04', '-', 'not tested.')
untested('K09', 'Carbon capture', 'Each tile needs only 0.26-0.51 m3/h of air; wind alone is enough on upper floors', 'doc 00 E3', '0.26-0.51 m3/h', 'arithmetic only; see K04 for the conflict with doc 04.')

# ===== 5. CO2 storage (doc 05, 05b, doc 00 F) =====
num('S01', 'CO2 storage', '1 t Ca(OH)2 binds about 0.59 t CO2', 'doc 05 2', '0.59 t', 0.59, 0.59, CAOH2, CAOH2, 't CO2 per t', CALC, 'Day3_Part0/results/part0_claims_vs_evidence.csv row 8', '44.01 / 74.092.', single=True)
num('S02', 'CO2 storage', '1 t Ca(OH)2 binds about 0.44 t CO2', 'doc 05b 2', '0.44 t', 0.44, 0.44, CAOH2, CAOH2, 't CO2 per t', CALC, 'Day3_Part0/results/part0_claims_vs_evidence.csv row 8',
    '0.44 is the CO2 share of CaCO3, not of Ca(OH)2 - a chemistry slip; the rule rates it by size (1.2x off).', single=True)
num('S03', 'CO2 storage', 'MgO binds 1.09 t CO2 per t (about 1.8x more than Ca(OH)2); 133.9 t Ca(OH)2 or 72.8 t MgO a year', 'doc 00 F1; README', '1.092 t per t', 1.092, 1.092, MGO, MGO,
    't CO2 per t', CALC, 'this table (stoichiometry 44.01 / 40.304)', 'chemistry is right (amounts follow K01, which is not tested).', single=True)
judge('S04', 'CO2 storage', 'Mineral storage locks the CO2 away (net storage)', 'doc 05/05b; doc 00 F1', 'net storage', 'making the lime emits 189 t to lock up 80 t: net +110 t/yr', 'WRONG', CALC,
      'Day3_Part0/results/part0_claims_vs_evidence.csv row 9', 'opposite effect with freshly made lime or MgO; works only with alkaline wastes.')
judge('S05', 'CO2 storage', 'Microcapsules are made by bubbling CO2 into a Ca(OH)2 slurry', 'doc 05 / 05b manufacturing', 'design step', 'converts the capsules to CaCO3 in the factory', 'WRONG', CALC,
      'Day3_Part0/results/part0_claims_vs_evidence.csv row 10', 'the capsules arrive already full, so they cannot store the building\'s CO2.')
judge('S06', 'CO2 storage', '"On-demand extraction" by heating to 900-1,000 C closes the loop', 'doc 05', 'closed loop', 'releases the stored CO2 again', 'WRONG', CALC,
      'Day3_Part0/results/part0_claims_vs_evidence.csv row 11', 'this is use, not storage, and needs kiln heat.')
num('S07', 'CO2 storage', 'A 0.2 m3 foam panel holds 40 kg CO2 (200 kg/m3)', 'doc 05, 05b', '40 kg', 40, 40, float(FOAM['likely']['CO2_a_foam_panel_can_hold_kg']),
    float(FOAM['good']['CO2_a_foam_panel_can_hold_kg']), 'kg per panel', CALC + ' + ' + PUB, 'Day3_Part0/results/part0_storage_foam_panels.csv', 'best amine sorbents; a real foam panel.', single=True)
num('S08', 'CO2 storage', 'Microcapsules store about 250 kg CO2 per m3', 'doc 05', '250 kg/m3', 250, 250, (417 + 655) / 2, 417, 'kg/m3', CALC,
    'Day3_Part0/results/part0_claims_vs_evidence.csv row 13', 'our value is HIGHER (417-655 when fully carbonated), so 250 is achievable as a design figure; the rule rates the size of the gap. [changed 14 Dec after the independent review: was RIGHT by judgement; it is a number claim]', single=True)
untested('S10', 'CO2 storage', 'Energy needs of the storage methods; basis "100,000 m2 floor area" (doc 05b) vs "100,000 m2 facade" (doc 00)', 'doc 05 (Low vs High energy), 05b', '-', 'the documents disagree with themselves / each other; not tested.')
untested('S09', 'CO2 storage', 'Storage needs only 318 m3/yr; 12.6x margin; zero overpressure or leak risk; foam releases CO2 at 50-80 C', 'doc 00 F2; doc 05, 05b', '-', 'arithmetic only / not tested.')

# ===== 6. Graphene sensing and control layer (doc 06, doc 00 G) =====
num('G01', 'Sensing layer', 'Each 0.1 W sensor node needs only ~94 cm2 of thin-film PV', 'doc 00 G1', '94 cm2', 94, 94, PV_LIK, PV_BEST, 'cm2 per node', CALC,
    'Day3_Part0/results/part0_graphene_power.csv', 'likely = median of the 4 facades (worst month); north needs 406 cm2. Part 0 said "HOLDS" because it is still a small share of the wall; the rule rates the number.', single=True)
num('G02', 'Sensing layer', 'Sensor network uses 29.2-87.6 MWh/yr', 'doc 00 G1', '29.2-87.6 MWh/yr', 29.2, 87.6, 44, 44, 'MWh/yr', CALC, 'Day3_Part0/results/part0_claims_vs_evidence.csv row 15', 'Part 0: 44 MWh/yr.')
num('G06', 'Sensing layer', 'Each node\'s PV is under 1 % of its patch of wall', 'doc 00 G1', '< 1 %', 0.0, 1.0, st.median(float(r['share_of_node_patch_pct']) for r in GP if r['case'] == 'likely'),
    min(float(r['share_of_node_patch_pct']) for r in GP), '% of wall patch', CALC, 'Day3_Part0/results/part0_graphene_power.csv (share_of_node_patch_pct, likely, median of 4 facades)',
    'north facade 2.0 %. Added 14 Dec (missing claim found by the independent review).')
judge('G03', 'Sensing layer', 'The whole layer is self-powered', 'doc 06 4; doc 00 G1', 'self-sustained', 'sensors yes; edge computers and actuators not in the budget', 'PARTLY', CALC,
      'Day3_Part0/results/part0_claims_vs_evidence.csv row 15', 'true for the sensors only; doc 06 itself says "at a small prototype scale".')
judge('G04', 'Sensing layer', 'GO/MXene sensors work on an outdoor facade (doc 06 gives no lifetime)', 'doc 06 1', 'works on a facade', 'MXene oxidises in humid air within weeks-months', 'PARTLY', PUB,
      'Day3_Part0/results/part0_claims_vs_evidence.csv row 16', 'only with encapsulation, which is unproven outdoors. PARTLY confirmed by Pratham 14 Dec (judgement row).', how='judgement (detail 6) - decided by Pratham')
untested('G05', 'Sensing layer', 'Electrochromic film, thermoelectric generators, edge AI / digital twin, micro-pumps', 'doc 06 2-4', '-', 'design descriptions without numbers; not tested.')

# ===== 7. Whole building (doc 00 H, README) =====
num('H01', 'Whole building', 'Total saving 21.1-32.0 GWh/yr', 'doc 00 H1; README', '21.1-32.0 GWh/yr', 21.1, 32.0, TOT_GWH[0], TOT_GWH[1], 'GWh/yr', M,
    'Day3_Uncertainty/results/day3_claims.csv', 'capture and water add < 0.2 GWh (Part 0). The doc 00 total also counts the D5 sky panels (0.86-1.72 GWh), never modelled: even adding them in full, 21.1 / (2.32 + 0.86) = 6.6x off. (Older files call this total "doc 00 E2"; it is section H1.)')
follows('H02', 'Whole building', '19,106-28,980 t CO2/yr (191-290 kg/m2); 4,153-6,300 cars; 0.049-0.074 % of Bahrain\'s CO2', 'doc 00 H1; README', '19,106-28,980 t/yr', 'H01')
follows('H03', 'Whole building', 'US$1.88-2.81 million/yr (BHD 0.71-1.06 million)', 'doc 00 H1; README', 'US$1.88-2.81 M/yr', 'H01')
follows('H04', 'Whole building', '0.056-0.086 % of Bahrain\'s electricity; 12-18 towers would cut 1 %', 'doc 00 H2', '12-18 towers', 'H01')

# ===== 8. Inputs the documents rely on (rated where this study has direct evidence) =====
num('I01', 'Inputs', 'Office tower uses 164 kWh per m2 of floor per year', 'doc 00 B4 [S5]; README', '164 kWh/m2/yr', 164, 164, st.median(BM), min(BM), 'kWh/m2/yr', PUB + ' (measured offices)',
    'Gap3_Measured/inputs/gap3_benchmarks.csv (measured = yes)', '164 comes from Bahrain HOUSES; measured Gulf offices are higher. NOTE: this error makes the claimed % savings SMALLER, not bigger.', single=True)
num('I02', 'Inputs', 'Air-conditioning = 60 % of building electricity', 'doc 00 B4 [S3]; README', '60 %', 60, 60, st.median(HVAC), None, '%', M,
    'Day4_Windows/results/day4a_runs.csv (6 SkynovaX-tower base runs, the doc 00 building: cooling+fans+pumps+heating / total)', f'range {min(HVAC):.1f}-{max(HVAC):.1f} %; the slender glass tower is 63-66 %. [changed 14 Dec after the independent review: was the median of both towers]', single=True)
num('I03', 'Inputs', 'Bahrain grid: 0.902 kg CO2 per kWh', 'doc 00 [S2]; README', '0.902 kg/kWh', 0.902, 0.902, GRID_LIK, 0.902, 'kg CO2/kWh', PUB,
    'Day4_Windows/inputs/economics_and_grid.csv (grid_factor_bahrain)', '0.902 is a lifecycle figure (Ember); Bahrain\'s own UN report gives 0.568 for 2022.', single=True)
num('I04', 'Inputs', 'Average wall gets 928 kWh/m2/yr of sun', 'doc 00 A4 [S6]', '928 kWh/m2/yr', 927.7, 927.7, WALL_SUN, WALL_SUN, 'kWh/m2/yr', CALC + ' (weather file)',
    'Day3_Part0/results/part0_vertical_sun.csv (all four, area-weighted x 365)', 'Part 0 files disagreed on the pvlib cross-check (part0_check_vertical_sun_vs_pvlib.csv 0.01 %; part0_summary.md "skipped"). Settled 15 Dec by the mesh check: pvlib 0.16.1 with the Part 0 timing and sky model matches Part 0 within 0.02 % on every wall (Gap4_Check/mesh_exposure/diagnostics/v1_timing_diagnosis.csv), so the 0.01 % file is right and the summary line came from a run without pvlib. [wording corrected 14 Dec after the independent review; settled 15 Dec]', single=True)
untested('I05', 'Inputs', 'Air-conditioner COP = 3.0; tariff 32 fils/kWh', 'doc 00 0', '-', 'COP: EnergyPlus models the chiller directly, so no single COP was checked; tariff: not checked.')
def night_h(n, lat=26.2):
    d = math.radians(23.44 * math.sin(math.radians(360 / 365 * (284 + n))))
    return 24 - 2 / 15 * math.degrees(math.acos(-math.tan(math.radians(lat)) * math.tan(d)))
NH = sum(night_h(n) for n in range(104, 334))
judge('I06', 'Inputs', 'Humid season = 230 nights, 2,639 night hours a year', 'doc 00 C2', '230 nights, 2,639 h', f'{334 - 104} nights, {NH:,.1f} h',
      'RIGHT' if abs(NH - 2639.3) < 1 else 'PARTLY', CALC, 'this table (doc 00\'s own astronomy formula, days 104-333)',
      'arithmetic reproduces; the season dates come from WeatherSpark (not checked). [changed 14 Dec after the independent review: was NOT TESTED]', how='arithmetic check')
for k, f, mj in (('a', 'N', 4.0), ('b', 'E', 9.4), ('c', 'S', 11.9), ('d', 'W', 11.3)):
    v = float(VS[f]['annual_mean_kWh_m2_day']) * 3.6
    num(f'I07{k}', 'Inputs', f'{f} wall gets {mj} MJ/m2/day of sun (published Bahrain measurement)', 'doc 00 A4 [S6]', f'{mj} MJ/m2/day', mj, mj, v, v, 'MJ/m2/day',
        CALC + ' (weather file)', 'Day3_Part0/results/part0_vertical_sun.csv (annual mean x 3.6)', 'added 14 Dec (missing claim found by the independent review).', single=True)
untested('I08', 'Inputs', 'Roof gets 2,281 kWh/m2/yr of sun', 'doc 00 A4', '2,281 kWh/m2/yr', 'horizontal sun not taken from our weather file in this check.')

# ===== 9. Arithmetic of the documents' own physics (checked here) =====
judge('A01', 'Arithmetic', 'Daytime dew point 22.9-33.4 C (38.5-41.6 C, 41-64 % RH)', 'doc 00 A1', '22.9-33.4 C', f'{DP_DAY[0]:.2f}-{DP_DAY[1]:.2f} C',
      'RIGHT' if (round(DP_DAY[0], 1), round(DP_DAY[1], 1)) == (22.9, 33.4) else 'PARTLY', CALC, 'this table (Magnus, doc 00 constants)', 'both ends recomputed; equal after rounding to 0.1 as the document does.', how='arithmetic check')
judge('A02', 'Arithmetic', 'Bahrain summer air holds 19.4-35.4 g water per m3', 'doc 00 A3', '19.4-35.4 g/m3', f'{AH[0]:.2f}-{AH[1]:.2f} g/m3',
      'RIGHT' if (round(AH[0], 1), round(AH[1], 1)) == (19.4, 35.4) else 'PARTLY', CALC, 'this table', 'both ends recomputed; equal after rounding to 0.1 as the document does.', how='arithmetic check')
num('A03', 'Arithmetic', 'Air holds 0.711 g CO2 per m3 (415 ppm, 40 C)', 'doc 00 E2', '0.711 g/m3', 0.711, 0.711, RHO_CO2, RHO_CO2, 'g/m3', CALC, 'this table', '', single=True)
num('A04', 'Arithmetic', 'Dew point of 20 C, 90 % RH air is about 18 C', 'doc 02 2.1', '18 C', 18, 18, TD_DOC02, TD_DOC02, 'C', CALC, 'this table', '', single=True)

A05_ok = (round(80 * 3600 / 200) == 1440, abs(1440 * 1.6 - 2300) / 2300 < 0.01, round(4 * 3600 / 200) == 72)
judge('A05', 'Arithmetic', 'PCM sizing examples: 80 kWh -> 1,440 kg (x1.6 = ~2,300 kg); 2 kW x 2 h = 4 kWh -> 72 kg', 'doc 03 9; doc 00 D1', '1,440 / 2,300 / 72 kg',
      '1,440 / 2,304 / 72 kg', 'RIGHT' if all(A05_ok) else 'PARTLY', CALC, 'this table', 'Q = m x L with L = 200 kJ/kg.', how='arithmetic check')

fill = (55 + 20 + 15 + 2 + 0.3 + 0, 55 + 20 + 15 + 3 + 0.5 + 5)
judge('A06', 'Arithmetic', 'Filler mix shares add up to the whole filler (100 %)', 'doc 01 8.1', '100 %', f'{fill[0]:.1f}-{fill[1]:.1f} %', 'PARTLY', CALC, 'this table',
      'shares of a mix must add to exactly 100 % (so no +/-10 % band): SiO2 55 + TiO2 20 + ZrO2 15 + ZnO 2-3 + graphene 0.3-0.5 + aerogel 0-5. A small recipe error. Added 14 Dec (independent review).', how='arithmetic check')
own = 0.80 * 0.2 * 2 * 2 * 3600 / 1000 * 1.2
num('A07', 'Arithmetic', 'Fog formula gives 2.4 L/h per panel (doc 02 own inputs)', 'doc 02 3.2', '2.4 L/h', 2.4, 2.4, own, own, 'L/h', CALC, 'this table',
    f'0.80 x 0.2 g/m3 x 2 m/s x 2 m2 x 1.2 = {own:.2f} L/h (doc 00 later used 2.8). Added 14 Dec (independent review).', single=True)
dac = (79.52 / 28980 * 100, 79.52 / 19106 * 100)
num('A08', 'Arithmetic', 'Direct air capture is about 0.4 % of the CO2 total', 'README 2', '0.4 %', 0.4, 0.4, sum(dac) / 2, dac[1], '%', CALC, 'this table (doc 00 H1 numbers)',
    f'79.5 t / 19,106-28,980 t = {dac[0]:.2f}-{dac[1]:.2f} % with the doc\'s own totals (with our modelled savings capture would be a larger share, ~4 %). Added 14 Dec (independent review).', single=True)

# ===== 10. The ESP32 prototype (README) - the only MEASURED claims =====
num('E01', 'Prototype', 'Recorded file has 2,592 readings', 'README 1', '2,592', 2592, 2592, float(len(PROTO)), float(len(PROTO)), 'rows', MEAS, 'software/SkynovaX_Baseline.csv', '', single=True)
num('E02', 'Prototype', 'Lowest surface-minus-dew-point gap +3.4 C at 19:21 on 12 Nov', 'README 1', '+3.4 C', 3.4, 3.4, GAP[0], GAP[0], 'C', MEAS, 'software/SkynovaX_Baseline.csv', f'recomputed {GAP[0]:.2f} C at {GAP[1]}.', single=True)
num('E03', 'Prototype', '> 2 C alert fired on 48 readings', 'README 1', '48', 48, 48, float(N_ALERT), float(N_ALERT), 'readings', MEAS, 'software/SkynovaX_Baseline.csv', f'largest difference {max(DIFF):.1f} C.', single=True)
num('E04', 'Prototype', 'Outside humidity spiked up to 78.4 % RH', 'README 1', '78.4 %', 78.4, 78.4, RH_MAX, RH_MAX, '% RH', MEAS, 'software/SkynovaX_Baseline.csv', '', single=True)

import datetime as dt
ts = [dt.datetime.strptime(r['Timestamp'], '%Y-%m-%d %H:%M:%S') for r in PROTO]
steps = [(b - a).total_seconds() for a, b in zip(ts, ts[1:]) if (b - a).total_seconds() <= 4]   # consecutive readings (timestamps are whole seconds)
sess = sorted(set(t.date() for t in ts))
col = lambda c: [float(r[c]) for r in PROTO]
g_all = [float(r['Internal Temperature']) - tdew(float(r['External Temperature']), float(r['External Humidity'])) for r in PROTO]
g_alt = [float(r['Internal Temperature']) - td00(float(r['External Temperature']), float(r['External Humidity'])) for r in PROTO]
imin = min(range(len(g_all)), key=lambda i: g_all[i]); t30 = ts[imin] - dt.timedelta(seconds=30)
before = max(g_all[i] for i in range(len(ts)) if t30 <= ts[i] <= ts[imin])
facts = (f'{len(sess)} sessions ({sess[0]} {ts[0]:%H:%M}-..., {sess[-1]}); mean step between consecutive readings {st.mean(steps):.2f} s (2-3 s, timestamps in whole seconds); outside {min(col("External Temperature"))}-{max(col("External Temperature"))} C, '
         f'{min(col("External Humidity"))}-{max(col("External Humidity"))} % RH; surface {min(col("Internal Temperature"))}-{max(col("Internal Temperature"))} C, {min(col("Internal Humidity"))}-{max(col("Internal Humidity"))} % RH; '
         f'gap {before:.1f} -> {g_all[imin]:.1f} C within 30 s; STANDBY (gap > 0) on {sum(g > 0 for g in g_all)} of {len(g_all)} rows; Magnus-constant difference max {max(abs(a - b) for a, b in zip(g_all, g_alt)):.3f} C')
ok = (len(sess) == 2 and abs(st.mean(steps) - 2.5) <= 0.25 and all(g > 0 for g in g_all) and max(abs(a - b) for a, b in zip(g_all, g_alt)) < 0.01)
judge('E05', 'Prototype', 'Two sessions, a reading every ~2.5 s, the README ranges, gap 7.8 -> 3.4 C in 30 s, STANDBY on every row, Magnus constants differ by < 0.01 C', 'README 1',
      'as listed in README', facts, 'RIGHT' if ok else 'PARTLY', MEAS, 'software/SkynovaX_Baseline.csv', 'each item recomputed. Added 14 Dec (missing claim found by the independent review).', how='data check')

# ---------- write ----------
with open(os.path.join(OUT, 'claims_table.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(T[0])); w.writeheader(); w.writerows(T)
from collections import Counter, OrderedDict
cnt = Counter(t['rating'] for t in T)
by = OrderedDict()
for t in T: by.setdefault(t['layer'], Counter())[t['rating']] += 1
L = ['# SkynovaX original claims - right / partly / wrong / not tested', '',
     'Rule: Gap4_Check/CLAIMS_RULE.md (committed 04e4ef0 before any rating). Data: results/claims_table.csv. Built by',
     'scripts/build_claims_table.py. "x off" = how many times our LIKELY value is away from the claim (1 = inside). MODELLED is',
     'never MEASURED; only the prototype rows (E) are measured data.', '',
     f'**Totals ({len(T)} rows):** ' + ', '.join(f'{k} {cnt[k]}' for k in ('RIGHT', 'PARTLY', 'WRONG', 'NOT TESTED')), '',
     '| Layer | RIGHT | PARTLY | WRONG | NOT TESTED |', '|---|---|---|---|---|']
L += [f"| {k} | {v['RIGHT']} | {v['PARTLY']} | {v['WRONG']} | {v['NOT TESTED']} |" for k, v in by.items()]
L += ['', '## Judgement rows decided by Pratham (the rule alone does not settle them)',
      '- **W13** mesh coating "passed" UV / salt-spray tests: **NOT TESTED + note** that "passed" is unsupported (decided by Pratham 14 Dec); split 15 Dec into W13a (UV), W13b (salt spray), W13c (self-cleaning), all NOT TESTED, with exposure context from the mesh check.',
      '- **W15** 316L mesh life 15-25 yr: was NOT TESTED; **PARTLY** by rule B from the mesh exposure check (15 Dec; two pit-growth cases disagree; model + published evidence, not a lab test). 17 Dec: measured Gulf field data added as a check (fails at the Dubai shore within ~2 yr, no pits 14 km inland after 4 yr); rating unchanged (option A).',
      '- **P05** night purge: **PARTLY** (decided by Pratham).',
      '- **K03** regeneration energy: **PARTLY** (decided by Pratham).',
      '- **G04** GO/MXene sensors outdoors: **PARTLY** (decided by Pratham).',
      '',
      'Close to a boundary but settled by the rule (for information): I02 1.01x, W02 1.09x, A07 1.05x, A08 1.04x (all PARTLY); S08 is PARTLY because our value is HIGHER than claimed (250 is achievable).',
      '',
      'NOT TESTED = this study has no evidence either way (mostly lab material properties of layers that were never made). It is not a',
      'verdict that the claim is false. Not listed as claims: definitions such as tower size and model scale.',
      'Independent review: Gap4_Check/review/ (separate agent, 14 Dec); what was changed in response: Gap4_Check/REVIEW_RESPONSE.md.']
L += ['', '| ID | Claim | Where | Claimed | Our likely (best) | x off | Rating | How |', '|---|---|---|---|---|---|---|---|']
for t in T:
    ob = t['our_likely'] + (f" ({t['our_best']})" if t['our_best'] and t['our_best'] != t['our_likely'] else '') + (f" {t['unit']}" if t['unit'] else '')
    L.append(f"| {t['id']} | {t['claim']} | {t['where_made']} | {t['claimed']} | {ob} | {t['x_off_likely']} | **{t['rating']}** | {t['how_rated']} |")
open(os.path.join(OUT, 'CLAIMS_TABLE.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L[:16 + len(by)]))
print('written: Gap4_Check/results/claims_table.csv, CLAIMS_TABLE.md')
