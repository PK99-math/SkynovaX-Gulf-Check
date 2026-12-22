"""
Day 3 – Part 0: the SkynovaX layers EnergyPlus cannot model
(carbon capture, CO2 storage, graphene sensing/power, fog harvesting).

Method: mass and energy balances + published measured data + life-cycle carbon.
Every input comes from inputs/part0_inputs_and_sources.csv (columns bad / likely / good, with sources);
"bad" and "good" mean bad / good FOR THE CLAIM. Weather from the Day 1 Bahrain TMYx file,
tower energy from the Day 2 Part A/B results, fog from real airport reports (METAR) when the file is present.

Writes results/part0_*.csv and results/part0_summary.md.   Usage:  python3 scripts/part0_layers.py
"""
import os, sys, glob, math
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SKY = os.path.dirname(ROOT)
RES = os.path.join(ROOT, 'results'); os.makedirs(RES, exist_ok=True)
INP = pd.read_csv(os.path.join(ROOT, 'inputs', 'part0_inputs_and_sources.csv')).set_index('id')
CASES = ('bad', 'likely', 'good')
v = lambda k, c='likely': float(INP.loc[k, c])
EPW = glob.glob(os.path.join(SKY, 'EnergyPlus_Day1', 'weather', 'BHR_*.epw'))[0]
A = pd.read_csv(os.path.join(SKY, 'EnergyPlus_Day2', 'results', 'partA_baselines.csv')).set_index('case')
B = pd.read_csv(os.path.join(SKY, 'EnergyPlus_Day2', 'results', 'partB_savings.csv'))
M_CO2, M_CAOH2, M_CAO, M_CACO3 = 44.01, 74.092, 56.077, 100.086
OUT = {}


def md(df, floatfmt=3):
    def f(x):
        if isinstance(x, float):
            return '' if x != x else (f'{x:,.0f}' if abs(x) >= 1000 else f'{x:.{floatfmt}g}')
        return str(x)
    return '\n'.join(['| ' + ' | '.join(map(str, df.columns)) + ' |', '|' + '---|' * len(df.columns)] +
                     ['| ' + ' | '.join(f(x) for x in r) + ' |' for r in df.itertuples(index=False)])


# =============================================================== weather: sun on vertical walls (isotropic sky)
def read_epw():
    w = pd.read_csv(EPW, skiprows=8, header=None)
    hdr = open(EPW).readline().split(',')
    lat, lon, tz = float(hdr[6]), float(hdr[7]), float(hdr[8])
    d = pd.DataFrame({'month': w[1], 'day': w[2], 'hour': w[3], 'T': w[6], 'GHI': w[13], 'DNI': w[14], 'DHI': w[15],
                      'wind': w[21]})
    return d, lat, lon, tz


def sun_position(d, lat, lon, tz):
    """NOAA / Spencer equations, evaluated at the middle of each hour (EPW hours END at 'hour')."""
    doy = pd.to_datetime(dict(year=2017, month=d.month, day=d.day)).dt.dayofyear.values
    t_loc = d.hour.values - 0.5
    g = 2 * np.pi / 365 * (doy - 1 + (t_loc - 12) / 24)
    eot = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g) - 0.014615 * np.cos(2 * g) - 0.040849 * np.sin(2 * g))
    decl = (0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g) - 0.006758 * np.cos(2 * g) + 0.000907 * np.sin(2 * g)
            - 0.002697 * np.cos(3 * g) + 0.00148 * np.sin(3 * g))
    tst = t_loc * 60 + eot + 4 * lon - 60 * tz
    ha = np.radians(tst / 4 - 180)
    phi = np.radians(lat)
    cz = np.sin(phi) * np.sin(decl) + np.cos(phi) * np.cos(decl) * np.cos(ha)
    zen = np.arccos(np.clip(cz, -1, 1))
    az = np.degrees(np.arctan2(np.sin(ha), np.cos(ha) * np.sin(phi) - np.tan(decl) * np.cos(phi))) + 180  # 0=N, 90=E
    return zen, np.radians(az)


def vertical_irradiance():
    d, lat, lon, tz = read_epw()
    zen, az = sun_position(d, lat, lon, tz)
    rho = v('gr_ground_albedo')
    out = {}
    for side, gam in (('S', 180), ('E', 90), ('W', 270), ('N', 0)):
        cos_t = np.sin(zen) * np.cos(az - np.radians(gam))
        beam = d.DNI.values * np.clip(cos_t, 0, None) * (np.cos(zen) > 0)
        out[side] = beam + 0.5 * d.DHI.values + 0.5 * rho * d.GHI.values          # W/m2, hourly mean
    W = pd.DataFrame(out); W['month'] = d.month.values
    return W, d


W, WX = vertical_irradiance()
daily = W.groupby('month')[['S', 'E', 'W', 'N']].sum().div(pd.Series(
    [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31], index=range(1, 13)), axis=0) / 1000   # kWh/m2/day
VERT = pd.DataFrame({'annual_mean_kWh_m2_day': W[['S', 'E', 'W', 'N']].sum() / 365 / 1000,
                     'worst_month_kWh_m2_day': daily.min(), 'worst_month': daily.idxmin()}).round(3)
VERT.loc['all four (area-weighted)'] = [VERT.annual_mean_kWh_m2_day.mean(), daily.mean(axis=1).min(), int(daily.mean(axis=1).idxmin())]
VERT.index.name = 'facade'
VERT.to_csv(os.path.join(RES, 'part0_vertical_sun.csv'))

# numerical check against pvlib (if installed): same isotropic model, independent sun-position code
try:
    import pvlib
    d, lat, lon, tz = read_epw()
    times = pd.DatetimeIndex(pd.to_datetime(dict(year=2017, month=d.month, day=d.day, hour=d.hour - 1)) + pd.Timedelta(minutes=30)).tz_localize(f'Etc/GMT-{int(tz)}')
    sp = pvlib.solarposition.get_solarposition(times, lat, lon)
    chk = {}
    for side, gam in (('S', 180), ('E', 90), ('W', 270), ('N', 0)):
        poa = pvlib.irradiance.get_total_irradiance(90, gam, sp.apparent_zenith, sp.azimuth, d.DNI.values, d.GHI.values, d.DHI.values,
                                                    albedo=v('gr_ground_albedo'), model='isotropic')
        chk[side] = float(round(100 * (W[side].sum() / poa['poa_global'].fillna(0).sum() - 1), 2))
    pd.Series(chk, name='difference_vs_pvlib_pct').to_csv(os.path.join(RES, 'part0_check_vertical_sun_vs_pvlib.csv'))
    OUT['pvlib_check'] = chk
except ImportError:
    OUT['pvlib_check'] = 'pvlib not installed (check skipped)'

# =============================================================== A. carbon capture (doc 00 E, doc 04)
tower_kwh = float(A.loc['skynovax_new', 'elec_kWh_total'])
tower_t = tower_kwh * v('grid_factor') / 1000
fs = B[(B.tower == 'skynovax') & (B.layer == 'full_stack_new')].saved_GWh
rows = []
for c in CASES:
    N, m = v('cc_tiles', c), v('cc_sorbent_per_tile', c)
    q, n = v('cc_capacity', c), v('cc_cycles_per_day', c)
    co2_cycle_kg = q * 1e-3 * m * 1000 * M_CO2 / 1000                   # per tile per cycle
    capture_t = co2_cycle_kg * n * 365 * N / 1000
    heat_MJ_per_kg = v('cc_regen_heat', c) / 1000 / (q * 1e-3 * 1000 * M_CO2 / 1000)   # per kg CO2
    heat_GJ_per_t = heat_MJ_per_kg
    heat_MWh_yr = heat_MJ_per_kg * capture_t * 1000 / 3600
    emis_if_electric_t = heat_MWh_yr * 1000 * v('grid_factor') / 1000
    sorbent_t = N * m / 1000
    f = v('cc_mof_fraction', c)
    embodied_t = sorbent_t * (f * v('cc_mof_gwp', c) + (1 - f) * v('cc_rest_gwp', c))
    embodied_per_yr = embodied_t / v('cc_cassette_life', c)
    # solar-thermal collector needed (vertical facade, area-weighted annual mean sun)
    sun = VERT.loc['all four (area-weighted)', 'annual_mean_kWh_m2_day'] * 3.6        # MJ/m2/day
    heat_per_tile_day = v('cc_regen_heat', c) / 1000 * m * n                           # MJ
    collector_m2 = heat_per_tile_day / (v('cc_collector_eff', c) * sun)
    rows.append(dict(case=c, capacity_mmol_g=q, cycles_per_day=n, capture_t_per_yr=capture_t,
                     capture_kg_per_m2_facade=capture_t * 1000 / (N * v('cc_tile_area', c)),
                     share_of_tower_emissions_pct=100 * capture_t / tower_t,
                     regen_heat_GJ_per_t=heat_GJ_per_t, x_times_commercial_DAC=heat_GJ_per_t / v('cc_dac_benchmark', 'good'),
                     regen_heat_MWh_per_yr=heat_MWh_yr, emissions_if_heat_from_grid_t=emis_if_electric_t,
                     net_removal_if_heat_from_grid_t=capture_t - emis_if_electric_t - embodied_per_yr,
                     sorbent_t=sorbent_t, embodied_sorbent_t=embodied_t, embodied_per_yr_t=embodied_per_yr,
                     net_removal_if_free_solar_heat_t=capture_t - embodied_per_yr,
                     years_to_repay_sorbent=embodied_t / capture_t, cassette_life_yr=v('cc_cassette_life', c),
                     solar_collector_m2_per_tile=collector_m2, collector_share_of_tile_pct=100 * collector_m2 / v('cc_tile_area', c)))
CC = pd.DataFrame(rows)
CC.round(3).to_csv(os.path.join(RES, 'part0_carbon_capture.csv'), index=False)
OUT['tower_t'] = tower_t
OUT['fullstack_t'] = (fs.min() * 1e6 * v('grid_factor') / 1000, fs.max() * 1e6 * v('grid_factor') / 1000)

# =============================================================== B. CO2 storage (doc 05, 05b, doc 00 F)
cap_likely = float(CC.loc[CC.case == 'likely', 'capture_t_per_yr'].iloc[0])
rows = []
for c in CASES:
    conv = v('st_conversion', c)
    caoh2_t = cap_likely * M_CAOH2 / M_CO2 / conv
    process_t = caoh2_t * (M_CAO / M_CAOH2) * v('st_lime_process', c)       # CO2 released making that lime
    fuel_t = process_t * (1 / v('st_process_share', c) - 1)
    net_t = process_t + fuel_t - cap_likely                                  # + = storage EMITS more than it locks up
    mgo_t = cap_likely * 40.304 / M_CO2 / conv
    mgo_process = mgo_t * v('st_mgo_process', c)
    caco3_t = cap_likely * M_CACO3 / M_CO2
    rows.append(dict(case=c, CO2_to_store_t=cap_likely, conversion=conv, CaOH2_needed_t=caoh2_t,
                     CO2_released_making_lime_process_t=process_t, CO2_released_kiln_fuel_t=fuel_t,
                     net_CO2_lime_route_t=net_t, MgO_needed_t=mgo_t, CO2_released_making_MgO_process_only_t=mgo_process,
                     net_CO2_MgO_route_process_only_t=mgo_process - cap_likely,
                     CaCO3_formed_t_per_yr=caco3_t, solid_added_over_life_t=(caoh2_t * (1 - conv) + caco3_t) * v('st_building_life', c)))
ST = pd.DataFrame(rows)
ST.round(2).to_csv(os.path.join(RES, 'part0_storage_lime.csv'), index=False)
rows = []
for c in CASES:
    need_kg = v('st_panel_claim', c) / v('st_amine_capacity', c)
    rows.append(dict(case=c, amine_capacity_kg_per_kg=v('st_amine_capacity', c), sorbent_needed_per_panel_kg=need_kg,
                     panel_density_needed_kg_m3=need_kg / v('st_panel_volume', c), foam_density_kg_m3=v('st_foam_density', c),
                     CO2_a_foam_panel_can_hold_kg=v('st_foam_density', c) * v('st_panel_volume', c) * v('st_amine_capacity', c),
                     share_of_claim_pct=100 * v('st_foam_density', c) * v('st_panel_volume', c) * v('st_amine_capacity', c) / v('st_panel_claim', c)))
FOAM = pd.DataFrame(rows)
FOAM.round(2).to_csv(os.path.join(RES, 'part0_storage_foam_panels.csv'), index=False)
OUT['stoich'] = dict(CO2_per_t_CaOH2=M_CO2 / M_CAOH2, CO2_mass_share_in_CaCO3=M_CO2 / M_CACO3,
                     CaCO3_per_t_CaOH2=M_CACO3 / M_CAOH2, CO2_per_t_MgO=M_CO2 / 40.304)

# =============================================================== C. graphene sensing / control power (doc 00 G, doc 06)
rows = []
for c in CASES:
    nodes = 100000 * v('gr_nodes_per_m2', c)
    e_node = v('gr_node_power', c) * 24                                   # Wh/day
    for side in ('S', 'E', 'W', 'N'):
        worst = float(VERT.loc[side, 'worst_month_kWh_m2_day']) * 1000      # Wh/m2/day
        pv_cm2 = e_node / (worst * v('gr_pv_eff', c) * v('gr_system_eff', c)) * 1e4
        rows.append(dict(case=c, facade=side, worst_month_sun_Wh_m2_day=round(worst), PV_needed_per_node_cm2=pv_cm2,
                         share_of_node_patch_pct=100 * pv_cm2 / 1e4 * v('gr_nodes_per_m2', c), night_storage_Wh=e_node * 14 / 24))
    edge_kWh_yr = v('gr_edge_power', c) * v('gr_edge_units', c) * 8760 / 1000
    OUT.setdefault('edge', {})[c] = dict(nodes=nodes, sensor_network_MWh_yr=nodes * e_node * 365 / 1e6,
                                          edge_computers_MWh_yr=edge_kWh_yr / 1000,
                                          edge_PV_m2_each_N_wall=v('gr_edge_power', c) * 24 / (float(VERT.loc['N', 'worst_month_kWh_m2_day']) * 1000 * v('gr_pv_eff', c) * v('gr_system_eff', c)))
GR = pd.DataFrame(rows)
GR.round(2).to_csv(os.path.join(RES, 'part0_graphene_power.csv'), index=False)

# =============================================================== D. fog (doc 02, doc 00 C4-C5)
doc_rate = v('fog_doc_eff') * v('fog_doc_lwc') * v('fog_doc_wind') * 3600 / 1000            # L per m2 per fog hour
cool_kwh = float(A.loc['skynovax_new', 'elec_kWh_Cooling'])
water_for_hvac_claim_m3 = [cool_kwh * v('fog_doc_hvac_cut', c) * v('chiller_cop', c) / v('water_latent', c) / 1000 for c in CASES]
FOG = None
metar = os.path.join(ROOT, 'inputs', 'obbi_metar_2011_2025.csv')
if os.path.exists(metar) and os.path.getsize(metar) > 1000:
    m = pd.read_csv(metar, comment='#', low_memory=False, na_values=['M'])
    m['valid'] = pd.to_datetime(m['valid'], errors='coerce')
    m = m.dropna(subset=['valid'])
    m['local'] = m['valid'] + pd.Timedelta(hours=3)
    wx = m['wxcodes'].fillna('').astype(str)
    tok = wx.str.split()
    # FOG = a fog weather code reported AT the airport (FG, BCFG patches, MIFG shallow, PRFG partial; not VCFG = in the vicinity).
    # Visibility alone is NOT used: at Bahrain most visibility < 1 km reports are dust (DU) or haze (HZ).
    m['fog'] = tok.apply(lambda t: any(('FG' in x) and not x.startswith('VC') for x in t))
    vis_km = pd.to_numeric(m['vsby'], errors='coerce') * 1.609
    dusty = tok.apply(lambda t: any(x.lstrip('+-').replace('BL', '') in ('DU', 'SA', 'HZ', 'SS', 'DS') for x in t))
    m['fog_broad'] = m['fog'] | ((vis_km < 1.0) & (pd.to_numeric(m['relh'], errors='coerce') >= 90) & ~dusty)
    m['low_vis_dust'] = (vis_km < 1.0) & dusty
    m['hour_key'] = m['local'].dt.floor('h')
    hrs = m.groupby('hour_key').agg(fog=('fog', 'max'), fog_broad=('fog_broad', 'max'), dust=('low_vis_dust', 'max'),
                                    sknt=('sknt', 'mean'))
    hrs['year'] = hrs.index.year
    years = sorted(y for y in hrs.year.unique() if 2011 <= y <= 2025)
    yr_rows = []
    for y in years:
        hy = hrs[hrs.year == y]
        cov = len(hy) / (8784 if y % 4 == 0 else 8760)
        f = hy[hy.fog]
        wind = (f.sknt * 0.5144).fillna(0)
        yr_rows.append(dict(year=y, hours_with_reports=len(hy), coverage_pct=100 * cov,
                            fog_hours=len(f), fog_hours_broad=int(hy.fog_broad.sum()), fog_days=len(set(f.index.date)),
                            low_vis_dust_hours=int(hy.dust.sum()),
                            median_wind_in_fog_m_s=float(wind.median()) if len(f) else 0.0,
                            **{f'yield_{c}_L_m2': float((v('fog_eff', c) * v('fog_lwc', c) * wind * 3600 / 1000).sum()) for c in CASES},
                            yield_doc_assumptions_L_m2=len(f) * doc_rate))
    FOG = pd.DataFrame(yr_rows)
    FOG.round(2).to_csv(os.path.join(RES, 'part0_fog_by_year.csv'), index=False)
    FOGF = FOG[FOG.coverage_pct >= 80]                       # yearly averages only from well-covered years
    allf = hrs[hrs.fog & hrs.index.year.isin(FOGF.year)]
    mon = allf.groupby(allf.index.month).size() / len(FOGF)
    mon.rename('mean_fog_hours').to_csv(os.path.join(RES, 'part0_fog_by_month.csv'))
    OUT['fog_all_wind'] = (hrs[hrs.fog].sknt * 0.5144).describe().round(2).to_dict()
    fh = hrs.index[hrs.fog]                                   # longest run of consecutive fog hours
    runs, cur = [], 1
    for a, b in zip(fh[:-1], fh[1:]):
        if b - a == pd.Timedelta(hours=1): cur += 1
        else: runs.append(cur); cur = 1
    runs.append(cur if len(fh) else 0)
    OUT['fog_longest_run_h'] = int(max(runs))
gov = os.path.join(ROOT, 'inputs', 'bahrain_gov_fog_days.csv')
GOVY = None
if os.path.exists(gov) and os.path.getsize(gov) > 100:
    G = pd.read_csv(gov, encoding='utf-8-sig')
    G = G[G['indicator'].astype(str).str.contains('Fog', case=False)]
    GOVY = G.groupby('year')['value'].sum().rename('gov_fog_days').reset_index()
    if FOG is not None:
        GOVY = GOVY.merge(FOG[['year', 'fog_days', 'fog_hours', 'coverage_pct']].rename(columns={'fog_days': 'metar_fog_days'}), on='year', how='left')
    GOVY.to_csv(os.path.join(RES, 'part0_fog_gov_vs_metar.csv'), index=False)

# =============================================================== claims vs evidence
lk = CC.set_index('case')
cl = []
def add(layer, claim, src, claimed, result, verdict):
    cl.append(dict(layer=layer, claim=claim, source=src, claimed=claimed, evidence=result, verdict=verdict))

add('Carbon capture', 'Tiles capture 79.5 t CO2/yr (0.09 mmol/g, 2 cycles/day)', 'doc 00 E1, doc 04',
    '79.5 t/yr', f"{lk.loc['likely','capture_t_per_yr']:.1f} t/yr with the doc's own numbers (range {lk.loc['bad','capture_t_per_yr']:.0f}-{lk.loc['good','capture_t_per_yr']:.0f})",
    'ARITHMETIC HOLDS; capacity never measured')
add('Carbon capture', 'Capture is a meaningful climate benefit for the tower', 'doc 00 E, H1', '-',
    f"{lk.loc['likely','share_of_tower_emissions_pct']:.2f} % of the tower's own electricity CO2 ({tower_t:,.0f} t/yr); range "
    f"{lk.loc['bad','share_of_tower_emissions_pct']:.3f}-{lk.loc['good','share_of_tower_emissions_pct']:.2f} %", 'FAILS (tiny)')
doc_lo = v('cc_regen_heat', 'good') / (v('cc_capacity') * M_CO2)        # kJ/kg sorb / (mol/kg * g/mol) -> MJ/kg CO2
doc_hi = v('cc_regen_heat', 'bad') / (v('cc_capacity') * M_CO2)
bench = v('cc_dac_benchmark', 'good')
add('Carbon capture', 'Regeneration energy is reasonable for DAC', 'doc 04 section 6', '50-101 MJ/kg CO2',
    f"at the doc's 0.09 mmol/g: {doc_lo:.0f}-{doc_hi:.0f} GJ/t = {doc_lo/bench:.0f}-{doc_hi/bench:.0f}x commercial DAC (~{bench:.0f} GJ/t); "
    f"only a much better sorbent (0.5 mmol/g) would bring it near commercial ({lk.loc['good','regen_heat_GJ_per_t']:.0f} GJ/t)",
    f"FAILS ({doc_lo/bench:.0f}-{doc_hi/bench:.0f}x worse than commercial DAC)")
air_W_m2 = [v('cc_pressure_drop', c) * v('cc_face_velocity', c) / v('cc_fan_eff', c) for c in CASES]
max_face = [0.2 / a for a in air_W_m2]
add('Carbon capture', 'Fans use under 0.20 W per tile (stays carbon-negative)', 'doc 00 E3-E4 vs doc 04 7.1', '< 0.20 W/tile',
    f"if a fan drives the doc 04 design flow (0.15-0.25 m/s at 45-90 Pa) it needs {min(air_W_m2):.0f}-{max(air_W_m2):.0f} W per m2 of sorbent face, "
    f"so the face must be under {min(max_face)*1e4:.0f}-{max(max_face)*1e4:.0f} cm2 per tile; with wind-only (passive) flow it holds",
    'PARTLY (holds only with passive flow or a very small sorbent face; docs 00 and 04 disagree)')
add('Carbon capture', 'Tiles stay carbon-negative', 'doc 00 E4-E5', 'net CO2 removal',
    f"net removal if regeneration heat comes from the grid: {lk.loc['likely','net_removal_if_heat_from_grid_t']:+,.0f} t/yr, i.e. it ADDS CO2 "
    f"(the heat emits ~{lk.loc['likely','emissions_if_heat_from_grid_t']/lk.loc['likely','capture_t_per_yr']:.0f}x what is captured); "
    f"with free solar heat: about zero ({lk.loc['likely','net_removal_if_free_solar_heat_t']:+,.0f} t/yr after sorbent manufacture; "
    f"range {lk.loc['bad','net_removal_if_free_solar_heat_t']:+,.0f} to {lk.loc['good','net_removal_if_free_solar_heat_t']:+,.0f})",
    'FAILS unless heat is truly free AND sorbent footprint is low; PARTLY in the good case')
add('Carbon capture', 'Regeneration can be fully solar-powered with ~0.05-0.10 m2 collector per tile', 'doc 00 E5', '0.05-0.10 m2',
    f"{CC.solar_collector_m2_per_tile.min():.2f}-{CC.solar_collector_m2_per_tile.max():.2f} m2 per tile on a vertical facade (doc assumes 50 % collector efficiency at 85-95 C); "
    'one of the two daily cycles is at night, so heat storage is also needed', 'PARTLY (area OK, needs 85-95 C heat + storage)')
add('Carbon capture', 'Regeneration temperature', 'doc 04', 'one value', '40-80 C (section 4) vs 85-95 C (sections 5, 11)', 'INCONSISTENT DOCUMENT')
st = ST.set_index('case')
add('CO2 storage', '1 t Ca(OH)2 locks up CO2', 'doc 05 vs doc 05b', '0.59 t (05) / 0.44 t (05b)',
    f"{OUT['stoich']['CO2_per_t_CaOH2']:.3f} t (0.44 is the CO2 share of CaCO3, not of Ca(OH)2)", 'doc 05 HOLDS, doc 05b WRONG')
add('CO2 storage', 'Mineral storage locks CO2 away (net storage)', 'doc 05/05b, doc 00 F1', 'permanent storage',
    f"making the lime releases {st.loc['likely','CO2_released_making_lime_process_t']+st.loc['likely','CO2_released_kiln_fuel_t']:.0f} t to lock up {st.loc['likely','CO2_to_store_t']:.0f} t -> "
    f"net {st.loc['likely','net_CO2_lime_route_t']:+.0f} t/yr (range {st.loc['good','net_CO2_lime_route_t']:+.0f} to {st.loc['bad','net_CO2_lime_route_t']:+.0f}); "
    'MgO from magnesite: process CO2 alone equals the CO2 stored', 'FAILS with freshly made lime/MgO (works only with alkaline WASTES, e.g. steel slag, concrete fines)')
add('CO2 storage', 'Microcapsules made by bubbling CO2 into Ca(OH)2 slurry', 'doc 05 / 05b manufacturing', '-',
    'this step converts the capsules to CaCO3 in the factory, so they arrive already full', 'DESIGN ERROR')
add('CO2 storage', '"On-demand extraction" by calcining at 900-1000 C', 'doc 05', 'closed loop',
    'releases the stored CO2 again and needs kiln heat: this is utilisation, not storage', 'NOT STORAGE')
fm = FOAM.set_index('case')
add('CO2 storage', 'Foam panel (0.2 m3) holds 40 kg CO2', 'doc 05 / 05b', '40 kg (200 kg/m3)',
    f"best amine sorbents (pure CO2) hold {fm.loc['bad','amine_capacity_kg_per_kg']:.2f}-{fm.loc['good','amine_capacity_kg_per_kg']:.3f} kg/kg -> panel must weigh "
    f"{fm.loc['good','sorbent_needed_per_panel_kg']:.0f}-{fm.loc['bad','sorbent_needed_per_panel_kg']:.0f} kg ({fm.loc['good','panel_density_needed_kg_m3']:.0f}-{fm.loc['bad','panel_density_needed_kg_m3']:.0f} kg/m3, not a foam); "
    f"a real foam panel holds {fm.loc['likely','CO2_a_foam_panel_can_hold_kg']:.1f} kg ({fm.loc['likely','share_of_claim_pct']:.0f} % of claim)", 'FAILS (about 10x)')
cap_dens = [v('st_caco3_density', c) * v('st_packing', c) * M_CO2 / M_CACO3 for c in CASES]
add('CO2 storage', 'Microcapsule density 250 kg CO2/m3', 'doc 05', '250 kg/m3',
    f"CaCO3 is {100*M_CO2/M_CACO3:.0f} % CO2 by mass; a packed capsule bed (solid fraction 0.35-0.55) holds {min(cap_dens):.0f}-{max(cap_dens):.0f} kg CO2/m3 when fully carbonated",
    'HOLDS (250 is achievable)')
gw = GR[GR.case == 'likely'].set_index('facade')
ed = OUT['edge']
add('Graphene control', 'Each sensor node is powered by ~94 cm2 of thin-film PV', 'doc 00 G1', '94 cm2 per 0.1 W node',
    f"north wall, worst month: {gw.loc['N','PV_needed_per_node_cm2']:.0f} cm2; south: {gw.loc['S','PV_needed_per_node_cm2']:.0f} cm2 "
    f"(range over cases {GR.PV_needed_per_node_cm2.min():.0f}-{GR.PV_needed_per_node_cm2.max():.0f} cm2); plus ~1.4 Wh night storage per node",
    f"HOLDS (north walls need ~{gw.loc['N','PV_needed_per_node_cm2']/94:.0f}x the claimed PV, still <= {GR.share_of_node_patch_pct.max():.0f} % of the wall patch)")
add('Graphene control', 'Whole layer is self-powered', 'doc 06 section 4, doc 00 G1', 'self-sustained',
    f"sensor network {ed['likely']['sensor_network_MWh_yr']:.0f} MWh/yr; edge AI computers (Jetson Nano 5-10 W, not in doc 00 budget) "
    f"~{ed['good']['edge_computers_MWh_yr']:.0f}-{ed['bad']['edge_computers_MWh_yr']:.0f} MWh/yr for 200 units; actuators/electrochromic film not budgeted",
    'PARTLY (sensors yes; computers, actuators not counted; doc 06 itself says "at a small prototype scale")')
add('Graphene control', 'GO/MXene sensors last on a facade', 'doc 06 sensor table', '15-25 yr facade',
    'Ti3C2Tx MXene oxidises to TiO2 in humid air; conductivity drops over weeks-months, faster under UV (npj 2D Mater. 2019; Gogotsi group 2024)',
    'UNPROVEN (needs encapsulation + field test; commercial NDIR CO2 sensors are the proven option)')
add('Fog', 'Fog yield per 2 m2 panel', 'doc 02 3.2, doc 00 C4', '2.4-2.8 L/h',
    f"doc formula uses mesh efficiency 0.80; measured meshes are ~0.05-0.25 -> {v('fog_eff','bad')*v('fog_lwc','bad')*v('fog_doc_wind')*3600/1000*2:.2f}-"
    f"{v('fog_eff','good')*v('fog_lwc','good')*v('fog_doc_wind')*3600/1000*2:.2f} L/h at 2 m/s",
    f"FAILS ({2.4/(v('fog_eff','good')*v('fog_lwc','good')*v('fog_doc_wind')*3600/1000*2):.0f}-{2.8/(v('fog_eff','bad')*v('fog_lwc','bad')*v('fog_doc_wind')*3600/1000*2):.0f}x too high per fog hour)")
wh = water_for_hvac_claim_m3
add('Fog', 'Harvested water cuts HVAC cooling energy 15-20 % via evaporative loops', 'doc 02 5.1', '15-20 %',
    f"needs {wh[0]:,.0f}-{wh[2]:,.0f} m3 of water per year for the reference tower (Day 2 cooling electricity x COP / latent heat); dew gives ~7 m3/yr (Finding 01)",
    f"FAILS (~{wh[0]/7:,.0f}-{wh[2]/7:,.0f}x more water than dew gives)")
fsk = B[(B.tower == 'skynovax') & (B.layer == 'full_stack_new')]
add('Fog', '100-150 kg CO2 per m2 facade per year', 'doc 02 6.2', '100-150 kg/m2',
    f"even the FULL modelled SkynovaX stack saves {fsk.saved_GWh.min()*1e6*v('grid_factor')/1000/1e5*1000:.0f}-{fsk.saved_GWh.max()*1e6*v('grid_factor')/1000/1e5*1000:.0f} kg/m2 (Day 2 Part B)",
    f"FAILS ({100/(fsk.saved_GWh.max()*1e6*v('grid_factor')/1000/1e5*1000):.0f}-{150/(fsk.saved_GWh.min()*1e6*v('grid_factor')/1000/1e5*1000):.0f}x)")
if FOG is not None:
    fy = FOGF
    gtxt = (f"; Bahrain government records {GOVY.gov_fog_days.min():.0f}-{GOVY.gov_fog_days.max():.0f} fog days/yr ({GOVY.year.min()}-{GOVY.year.max()})"
            if GOVY is not None else '')
    add('Fog', 'Fog adds ~63 h/yr on top of dew to reach 500 L/m2/yr', 'doc 00 C5, doc 02 6.2', '500-2000 L/m2/yr',
        f"Bahrain airport, {len(fy)} well-covered years ({int(fy.year.min())}-{int(fy.year.max())}): {fy.fog_hours.mean():.0f} fog hours/yr "
        f"(range {fy.fog_hours.min()}-{fy.fog_hours.max()}), {fy.fog_days.mean():.1f} fog days/yr{gtxt}; median wind in fog "
        f"{OUT['fog_all_wind']['50%']:.1f} m/s -> {fy.yield_likely_L_m2.mean():.2f} L/m2/yr likely ({fy.yield_bad_L_m2.mean():.3f}-{fy.yield_good_L_m2.mean():.2f}); "
        f"even with the doc's own mesh numbers: {fy.yield_doc_assumptions_L_m2.mean():.0f} L/m2/yr. Real dew adds only 0.1-5.7 L/m2/yr (Finding 01)",
        'HOLDS' if fy.yield_good_L_m2.mean() >= 500 else ('PARTLY' if fy.yield_good_L_m2.mean() >= 250 else
        f"FAILS (best case {fy.yield_good_L_m2.mean():.1f} L/m2/yr vs 500)"))
    add('Fog', 'Peak-day target 35 L/m2/day on a full fog day', 'doc 00 C4, doc 02 table', '35 L/m2/day',
        f"longest fog spell 2011-2025: {OUT['fog_longest_run_h']} h in a row, never a full day (max {fy.fog_hours.max()} fog hours in a whole year); best realistic rate "
        f"{v('fog_eff','good')*v('fog_lwc','good')*v('fog_doc_wind')*3600/1000:.2f} L/m2 per fog hour", 'FAILS (no full fog days occur)')
CL = pd.DataFrame(cl)
CL.to_csv(os.path.join(RES, 'part0_claims_vs_evidence.csv'), index=False)

# =============================================================== summary
L = ['# Day 3 – Part 0: carbon capture, CO2 storage, graphene control, fog', '',
     'Method: mass and energy balances with published measured data and life-cycle carbon. Not measured on a SkynovaX tile.',
     'Inputs and sources: `inputs/part0_inputs_and_sources.csv` (bad / likely / good for the claim).', '',
     '## Claims vs evidence', '', md(CL[['layer', 'claim', 'claimed', 'evidence', 'verdict']]), '',
     f"Reference: the SkynovaX tower's own electricity emits {tower_t:,.0f} t CO2/yr (Day 2 Part A, new tower, doc 00 grid factor); "
     f"the full modelled SkynovaX stack avoids {OUT['fullstack_t'][0]:,.0f}-{OUT['fullstack_t'][1]:,.0f} t/yr (Day 2 Part B).", '',
     '## Carbon capture (whole tower, 50,000 tiles)', '', md(CC.round(3)), '',
     '## CO2 storage: lime route (per year, storing the likely capture)', '', md(ST.round(1)), '',
     '## CO2 storage: amine foam panels', '', md(FOAM.round(2)), '',
     '## Sun on the walls (Bahrain TMYx, isotropic sky)', '', md(VERT.reset_index()), '',
     f"Check vs pvlib (difference in yearly total, %): {OUT['pvlib_check']}", '',
     '## Graphene control: PV per sensor node (worst month)', '', md(GR.round(1)), '']
if FOG is not None:
    L += ['## Fog at Bahrain International Airport (METAR, Iowa Environmental Mesonet archive)', '', md(FOG.round(2)), '',
          'Fog hour = an hour with a fog code reported at the airport (FG, BCFG, MIFG, PRFG; not VCFG). "fog_hours_broad" also counts',
          'visibility < 1 km with humidity >= 90 % and no dust/haze code. Most low-visibility hours in Bahrain are DUST, not fog',
          '("low_vis_dust_hours"). Averages use only years with >= 80 % of hours reported.', '',
          f"Wind during fog hours (m/s): {OUT['fog_all_wind']}", '']
    if GOVY is not None:
        L += ['Cross-check with the Kingdom of Bahrain Open Data Portal (fog days by month, summed per year):', '', md(GOVY.round(1)), '']
else:
    L += ['## Fog', '', 'METAR file not found in inputs/ yet: fog statistics not computed.', '']
L += ['## Limits', '',
      '- No SkynovaX tile, panel or sensor has been measured; everything here is calculation from published data.',
      '- Sorbent working capacity, MOF share and MOF carbon footprint are uncertain (shown as bad/likely/good).',
      '- Embodied carbon counts only the sorbent (not housings, fans, valves, vacuum pumps, heaters, piping): a lower bound.',
      '- Lime route: IPCC process factors; kiln fuel from the IPCC statement that process CO2 is ~60 % of the total.',
      '- Fog: LWC and wind at height on a tower are not measured; airport wind used.']
open(os.path.join(RES, 'part0_summary.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
