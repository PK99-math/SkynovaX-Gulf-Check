"""
Fog-mesh exposure check (Gap 4, row W13 / W15) - FIRST-PRINCIPLES + STANDARDS + PUBLISHED EVIDENCE. NOT a lab test.
Plan: Gap4_Check/mesh_exposure/MESH_EXPOSURE_PLAN.md (v2 + sections 8-9). Inputs: inputs/mesh_inputs_and_sources.csv.
This script is committed BEFORE it is run. Every method constant is listed in METHOD below (with its reason).

Steps
  V1  validation: pvlib sun on the 4 walls vs Part 0 (Day3_Part0/results/part0_vertical_sun.csv)
  A1  UV at 340 nm on the mesh (pvlib SPECTRL2 spectral shape x measured-sky plane-of-array sun) vs ASTM G154 cycle 1
  A2  hourly heat balance of a thin wire -> wire temperature -> humidity AT the wire, dew, liquid salt films
  V2  validation: same physics for a flat dew condenser -> share of nights with dew vs the field range 41 +/- 14 %
  V3  validation: the wire heat balance closes every hour
  A4  salt dose between washing rains (Monte Carlo over rain days from the airport normals) and dust vs washing water
  B   pit depth vs time for 316 (power law anchored to published 5-yr depths, capped at the 80 um bound; and the
      severe-site plateau case) -> time for a pit to pass the failure depth, grid + Monte Carlo; W13a-c / W15 ratings
Outputs: Gap4_Check/mesh_exposure/results/*.csv and MESH_EXPOSURE_RESULTS.md
Usage:  ~/skynovax-venv/bin/python Gap4_Check/mesh_exposure/scripts/mesh_exposure.py      (about 1-3 minutes)
"""
import os, csv, math, json
import numpy as np
import pandas as pd
import pvlib

HERE = os.path.dirname(os.path.abspath(__file__)); ME = os.path.dirname(HERE)
SKY = os.path.dirname(os.path.dirname(ME))
RES = os.path.join(ME, 'results'); os.makedirs(RES, exist_ok=True)
EPW = os.path.join(SKY, 'EnergyPlus_Day1', 'weather', 'BHR_MU_Bahrain.Intl.AP.411500_TMYx.2011-2025.epw')
PART0_SUN = os.path.join(SKY, 'Day3_Part0', 'results', 'part0_vertical_sun.csv')
trapz = getattr(np, 'trapezoid', None) or np.trapz          # numpy 1.26 (laptop) and 2.x
SIGMA = 5.670374419e-8
SEED = 20261215

# ---------------- inputs (inputs/mesh_inputs_and_sources.csv; bad / likely / good FOR THE CLAIM) ----------------
TILT = {'bad': 45.0, 'likely': 40.0, 'good': 35.0}
WIRE_D_MM = {'bad': 0.10, 'likely': 0.15, 'good': 0.25}
WIND_F = {'bad': 0.3, 'likely': 0.75, 'good': 1.2}
ALPHA = {'bad': 0.6, 'likely': 0.5, 'good': 0.4}
EPS = {'bad': 0.9, 'likely': 0.6, 'good': 0.3}
CL_DEP = {'bad': 60.0, 'likely': 18.0, 'good': 5.0}          # mg/m2/day
DUST = {'bad': 49.0, 'likely': 16.0, 'good': 6.0}            # g/m2/month
RAIN_DAYS = [2.5, 1.9, 2.5, 1.3, 0.3, 0.0, 0.0, 0.0, 0.0, 0.2, 1.6, 2.3]   # days >= 1 mm per month, airport 1991-2020
RAIN_MM_YR = 85.1
DRH_T = [20, 25, 30, 35, 40, 45, 50, 55, 60]                  # Greenspan 1977 Table 2
DRH_NACL = [75.47, 75.29, 75.09, 74.87, 74.68, 74.52, 74.43, 74.41, 74.50]
DRH_MGCL2 = [33.07, 32.78, 32.44, 32.05, 31.60, 31.10, 30.54, 29.93, 29.26]
UV_TEST_W_M2_NM = 0.89; UV_TEST_HOURS_ON = 1000.0 * 8 / 12   # ASTM G154 cycle 1: 8 h UV + 4 h condensation
UV_CONT_HOURS = 1000.0; UV_XENON_G155_W_M2_NM = 0.35         # REVIEW F04 (15 Dec): doc 02 says 1,000 h 'continuous simulated solar irradiance' (lamp not named) -> also show continuous light at 0.89 (UVA-340) and at 0.35 (ASTM G155 cycle 1 xenon, light always on)
PIT_D5 = (13.6, 20.0); PIT_N = (0.2, 0.6); PIT_CAP = 80.0     # um, -, um
PLATEAU_YEARS = (4.0, 6.0)                                    # Nakata: plateau after ~4-6 yr
BOUND_DD = 600.0                                              # ug/cm2: salt load of the 316 80-um bound case (Chen & Kelly 2010)
FAIL_FRAC = {'bad': 0.25, 'likely': 0.5, 'good': 0.75}        # failure when pit depth > frac x wire diameter

# ---------------- METHOD constants (fixed before the run; reasons given) ----------------
METHOD = dict(
    sky_model='Perez (pvlib get_total_irradiance)',
    ground_albedo=0.2,                       # weather file albedo field is a constant 0.06 placeholder; 0.2 = common default
    times='weather hour N covers N-1..N; pvlib labels it N-1 (start) -> sun position at label + 30 min (mid-hour)',
    uv_method='SPECTRL2 clear-sky spectrum gives the 340-nm share of plane-of-array sun each hour; x measured-sky POA (Perez)',
    pw_source='Gueymard 1994 (pvlib gueymard94_pw) from air temperature and humidity (file precipitable-water field unreliable)',
    ozone_atm_cm=0.30,                       # ASSUMPTION (inputs file)
    aod_cases={'weather file': None, 'dusty (sensitivity)': 0.5},   # Gulf dust; weather-file AOD averages 0.15
    wire_axis='horizontal wires in the tilted mesh: half of the wire surface faces the sky, half the ground (both cases)',
    shortwave_on_wire='absorbed = alpha x POA / pi per unit wire surface (projected / surface area of a cylinder)',
    longwave='sky from the file horizontal infrared (IR_h); ground at air temperature; wire sees 0.5 sky + 0.5 ground',
    convection='Churchill-Bernstein (1977) cylinder; air k 0.0263 W/m.K, nu 1.6e-5 m2/s, Pr 0.71; speed floor 0.2 m/s',
    latent_heat='condensation heat on the wire ignored for its temperature (thin films; first order)',
    plate_validation='flat condenser 30 deg, emissivity 0.95, back insulated, h = 5.7 + 3.8 V (McAdams), sky view (1+cos)/2',
    dew_night='a night (sun below horizon) counts if the surface is at or below the dew point for >= 1 hour',
    wash='Monte Carlo 10,000 years: rain days per month ~ Poisson(normal), on random days; a rain day washes the salt',
    salt_capture='mesh catches the wet-candle chloride deposition rate x 1 (ASSUMPTION); 1 mg/m2 = 0.1 ug/cm2',
    w15_rule=('Rule B (Pratham 15 Dec 20:11): for the likely wire, each case "survives" if median time to failure > 25 yr and '
              'P(fail within 25 yr) < 0.10, "fails" if median < 15 yr. RIGHT if BOTH cases survive, WRONG if BOTH fail, '
              'otherwise PARTLY. Both cases always reported. (Replaces a draft threshold rule on salt dose, which was not from a source.)'),
    mc_draws=10000, seed=SEED,
)


def drh(table, T):
    return np.interp(T, DRH_T, table)


def esat(Tc):                                                  # Pa, Magnus (Alduchov-Eskridge)
    return 610.94 * np.exp(17.625 * Tc / (Tc + 243.04))


def load_weather():
    d, meta = pvlib.iotools.read_epw(EPW, coerce_year=2021)
    loc = pvlib.location.Location(meta['latitude'], meta['longitude'], tz='Etc/GMT-3', altitude=meta['altitude'])      # weather file is UTC+3 (meta TZ = 3)
    sp = loc.get_solarposition(d.index + pd.Timedelta(minutes=30))   # FIX 15 Dec 20:24: pvlib read_epw labels each row with the START of its hour (file hour 1 -> 00:00), so mid-hour = label + 30 min (run 1 used -30 min = sun 1 h early; caught by V1)
    sp.index = d.index
    return d, meta, loc, sp


def poa(d, sp, tilt, azim):
    dni_extra = pvlib.irradiance.get_extra_radiation(d.index)
    am = pvlib.atmosphere.get_relative_airmass(sp['apparent_zenith'])
    p = pvlib.irradiance.get_total_irradiance(tilt, azim, sp['apparent_zenith'], sp['azimuth'], d['dni'], d['ghi'], d['dhi'],
                                              dni_extra=dni_extra, airmass=am, albedo=METHOD['ground_albedo'], model='perez')
    return p['poa_global'].fillna(0).clip(lower=0)


AZ = {'N': 0.0, 'E': 90.0, 'S': 180.0, 'W': 270.0}


def v1_part0(d, sp):
    p0 = {r['facade']: float(r['annual_mean_kWh_m2_day']) for r in csv.DictReader(open(PART0_SUN))}
    rows = []
    for f, az in AZ.items():
        v = poa(d, sp, 90.0, az).sum() / 1000 / 365
        rows.append(dict(facade=f, pvlib_perez_kWh_m2_day=round(v, 4), part0_kWh_m2_day=p0[f], diff_pct=round(100 * (v / p0[f] - 1), 2)))
    allp = np.mean([r['pvlib_perez_kWh_m2_day'] for r in rows]); all0 = p0['all four (area-weighted)']
    rows.append(dict(facade='all four', pvlib_perez_kWh_m2_day=round(allp, 4), part0_kWh_m2_day=all0, diff_pct=round(100 * (allp / all0 - 1), 2)))
    ok = bool(abs(rows[-1]['diff_pct']) <= 5 and all(abs(r['diff_pct']) <= 10 for r in rows[:-1]))
    return rows, ok


def a1_uv(d, sp):
    pw = pvlib.atmosphere.gueymard94_pw(d['temp_air'], d['relative_humidity']).clip(lower=0.1)
    am = pvlib.atmosphere.get_relative_airmass(sp['apparent_zenith']).fillna(40).clip(upper=40)
    day = (sp['apparent_zenith'] < 89).values
    rows = []
    for aod_name, aod_val in METHOD['aod_cases'].items():
        aod = d['aerosol_optical_depth'] if aod_val is None else pd.Series(aod_val, index=d.index)
        for f, az in AZ.items():
            for tk, tilt in TILT.items():
                aoi = pvlib.irradiance.aoi(tilt, az, sp['apparent_zenith'], sp['azimuth']).values
                sr = pvlib.spectrum.spectrl2(apparent_zenith=sp['apparent_zenith'].values[day], aoi=aoi[day], surface_tilt=tilt,
                                             ground_albedo=METHOD['ground_albedo'], surface_pressure=d['atmospheric_pressure'].values[day],
                                             relative_airmass=am.values[day], precipitable_water=pw.values[day],
                                             ozone=METHOD['ozone_atm_cm'], aerosol_turbidity_500nm=aod.values[day],
                                             dayofyear=d.index.dayofyear.values[day])
                wl = sr['wavelength']; g = np.nan_to_num(sr['poa_global'])
                e340 = np.array([np.interp(340.0, wl, g[:, k]) for k in range(g.shape[1])])
                tot = trapz(g, wl, axis=0)
                frac = np.where(tot > 1, e340 / np.where(tot > 1, tot, 1), 0.0)              # per nm
                P = poa(d, sp, tilt, az).values
                uv340 = np.zeros(len(d)); uv340[day] = frac * P[day]                          # W/m2/nm, measured sky
                dose_year = uv340.sum()                                                       # Wh/m2/nm per year
                test = UV_TEST_W_M2_NM * UV_TEST_HOURS_ON
                rows.append(dict(aerosol=aod_name, orientation=f, tilt_case=tk, tilt=tilt, uv340_dose_Wh_m2nm_year=round(dose_year, 1),
                                 peak_W_m2nm=round(uv340.max(), 3), test_dose_Wh_m2nm=round(test, 1),
                                 test_equals_days_of_bahrain_sun=round(test / dose_year * 365, 1),
                                 days_if_1000h_continuous_0p89=round(UV_TEST_W_M2_NM * UV_CONT_HOURS / dose_year * 365, 1),
                                 days_if_1000h_continuous_0p35_xenon=round(UV_XENON_G155_W_M2_NM * UV_CONT_HOURS / dose_year * 365, 1)))
    return rows


def wire_balance(d, sp, tilt, az, D_mm, wind_f, alpha, eps):
    Ta = d['temp_air'].values + 273.15
    IR = d['ghi_infrared'].values
    V = np.maximum(d['wind_speed'].values * wind_f, 0.2)
    D = D_mm / 1000.0
    k, nu, Pr = 0.0263, 1.6e-5, 0.71
    Re = V * D / nu
    Nu = 0.3 + (0.62 * Re ** 0.5 * Pr ** (1 / 3)) / (1 + (0.4 / Pr) ** (2 / 3)) ** 0.25 * (1 + (Re / 282000) ** (5 / 8)) ** (4 / 5)
    h = Nu * k / D
    qsw = alpha * poa(d, sp, tilt, az).values / math.pi
    Ein = eps * (0.5 * IR + 0.5 * SIGMA * Ta ** 4)
    Tw = Ta.copy()
    for _ in range(30):                                                       # Newton
        f = qsw + Ein - eps * SIGMA * Tw ** 4 - h * (Tw - Ta)
        fp = -4 * eps * SIGMA * Tw ** 3 - h
        Tw = Tw - f / fp
    resid = np.abs(qsw + Ein - eps * SIGMA * Tw ** 4 - h * (Tw - Ta))
    return Tw - 273.15, resid, h


def wetness_stats(d, sp, Twc, label):
    Ta = d['temp_air'].values; RH = d['relative_humidity'].values
    e = RH / 100 * esat(Ta)
    RHs = np.round(np.clip(100 * e / esat(Twc), 0, 100), 6)               # REVIEW F16: round off float noise (air case gave 723 instead of 702 at RH exactly 80 %)
    Td = d['temp_dew'].values
    tow_air = (RH > 80) & (Ta > 0); tow_w = (RHs > 80) & (Twc > 0)
    dew = Twc <= Td
    nacl = RHs >= drh(DRH_NACL, Twc); mgcl = RHs >= drh(DRH_MGCL2, Twc)
    night = (sp['apparent_zenith'] > 90).values
    dates = (d.index - pd.Timedelta(hours=12)).date                          # a night belongs to the evening's date
    dn = pd.Series(dew & night).groupby(dates).any()
    dry_season = np.isin(d.index.month, [5, 6, 7, 8, 9, 10])
    return dict(case=label, tow_air_h=int(tow_air.sum()), tow_wire_h=int(tow_w.sum()), dew_on_wire_h=int(dew.sum()),
                dew_nights_pct=round(100 * dn.mean(), 1), nacl_liquid_h=int(nacl.sum()), mgcl2_liquid_h=int(mgcl.sum()),
                mgcl2_liquid_h_dry_season=int((mgcl & dry_season).sum()), mean_wire_T_when_nacl_liquid_C=round(float(Twc[nacl].mean()), 1) if nacl.any() else '',
                wire_minus_air_night_mean_C=round(float((Twc - Ta)[night].mean()), 2))


def v2_plate(d, sp):
    Ta = d['temp_air'].values + 273.15; IR = d['ghi_infrared'].values; V = d['wind_speed'].values
    tilt = 30.0; Fs = (1 + math.cos(math.radians(tilt))) / 2; eps = 0.95
    h = 5.7 + 3.8 * V
    Tp = Ta.copy()
    for _ in range(30):
        f = eps * (Fs * IR + (1 - Fs) * SIGMA * Ta ** 4) - eps * SIGMA * Tp ** 4 - h * (Tp - Ta)
        fp = -4 * eps * SIGMA * Tp ** 3 - h
        Tp = Tp - f / fp
    Tp = Tp - 273.15
    night = (sp['apparent_zenith'] > 90).values
    dew = (Tp <= d['temp_dew'].values) & night
    dates = (d.index - pd.Timedelta(hours=12)).date
    pct = 100 * pd.Series(dew).groupby(dates).any().mean()
    return round(float(pct), 1), bool(27.0 <= pct <= 55.0)


def a4_salt_dust(d):
    rng = np.random.default_rng(SEED)
    mdays = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]; start = np.cumsum([0] + mdays[:-1])
    longest = np.zeros(METHOD['mc_draws']); mean_gap = np.zeros(METHOD['mc_draws'])
    for i in range(METHOD['mc_draws']):
        days = []
        for m in range(12):
            n = rng.poisson(RAIN_DAYS[m])
            days += list(start[m] + rng.integers(0, mdays[m], size=n))
        days = np.unique(days)
        if len(days) == 0:
            longest[i] = 365; mean_gap[i] = 365; continue
        gaps = np.diff(np.concatenate([days, [days[0] + 365]]))
        longest[i] = gaps.max(); mean_gap[i] = 365 / len(days)
    epw_rain = d['liquid_precipitation_depth'].groupby(d.index.dayofyear).sum()
    wdays = np.array(sorted(epw_rain[epw_rain >= 1.0].index))
    epw_longest = int(np.diff(np.concatenate([wdays, [wdays[0] + 365]])).max()) if len(wdays) else 365
    rows = []
    for k in ('bad', 'likely', 'good'):
        S = CL_DEP[k]
        for name, days_ in (('longest dry spell, median of MC', float(np.median(longest))),
                            ('longest dry spell, 90th percentile of MC', float(np.percentile(longest, 90))),
                            ('average gap between washing rains', float(np.mean(mean_gap))),
                            ('longest dry spell in the weather file (bad: file under-represents rain)', float(epw_longest))):
            dd = S * days_ * 0.1
            rows.append(dict(deposition_case=k, chloride_mg_m2_day=S, period=name, days=round(days_, 1),
                             salt_dose_ug_cm2=round(dd, 1), vs_600_bound_case=round(dd / BOUND_DD, 2),
                             dust_g_m2_case=k, dust_over_period_g_m2=round(DUST[k] * days_ / 30.4, 1)))
    return rows, longest


def b_pitting(likely_dd):
    grid = []
    years = np.array([1, 2, 5, 10, 15, 20, 25])
    for case in ('anchored power law', 'severe-site plateau'):
        for n in (0.2, 0.4, 0.6):
            for d5 in PIT_D5:
                if case == 'anchored power law':
                    depth = lambda t: np.minimum(d5 * (t / 5.0) ** n, PIT_CAP)
                else:                                                         # reaches the bound by the plateau time, then flat
                    tp = np.mean(PLATEAU_YEARS)
                    depth = lambda t: np.where(t >= tp, PIT_CAP, PIT_CAP * (t / tp) ** n)
                for wk, Dmm in WIRE_D_MM.items():
                    for fk, frac in FAIL_FRAC.items():
                        crit = frac * Dmm * 1000
                        tt = np.linspace(0.01, 100, 20000); dd_ = depth(tt)
                        t_fail = float(tt[np.argmax(dd_ >= crit)]) if (dd_ >= crit).any() else float('inf')
                        grid.append(dict(case=case, n=n, d5_um=d5, wire_case=wk, wire_d_mm=Dmm, fail_case=fk, fail_depth_um=round(crit, 1),
                                         years_to_failure=('never (>100)' if t_fail == float('inf') else round(t_fail, 1)),
                                         **{f'depth_{int(y)}yr_um': round(float(depth(np.array([float(y)]))[0]), 1) for y in years}))
    rng = np.random.default_rng(SEED)
    N = METHOD['mc_draws']
    n_ = rng.uniform(*PIT_N, N); d5_ = rng.uniform(*PIT_D5, N)
    mc = []
    for wk, Dmm in WIRE_D_MM.items():
        crit = FAIL_FRAC['likely'] * Dmm * 1000
        for case in ('anchored power law', 'severe-site plateau'):
            if case == 'anchored power law':
                tf = np.where(crit < PIT_CAP, 5.0 * (crit / d5_) ** (1 / n_), np.inf)
            else:
                tp_ = rng.uniform(*PLATEAU_YEARS, N)
                tf = np.where(crit < PIT_CAP, tp_ * (crit / PIT_CAP) ** (1 / n_), np.inf)
            fin = np.isfinite(tf)
            rho_n = pd.Series(n_[fin]).corr(pd.Series(tf[fin]), method='spearman') if fin.sum() > 10 else float('nan')
            rho_d5 = pd.Series(d5_[fin]).corr(pd.Series(tf[fin]), method='spearman') if (fin.sum() > 10 and case == 'anchored power law') else float('nan')
            mc.append(dict(case=case, wire_case=wk, wire_d_mm=Dmm, fail_depth_um=crit, spearman_n=round(float(rho_n), 3), spearman_d5=round(float(rho_d5), 3),
                           median_years_to_failure=('never' if np.isinf(np.median(tf)) else round(float(np.median(tf)), 1)),
                           P_fail_within_15yr=round(float((tf <= 15).mean()), 3), P_fail_within_25yr=round(float((tf <= 25).mean()), 3)))
    severe = likely_dd >= BOUND_DD
    return grid, mc, severe


def rate_w15(mc):
    res = {}
    for case in ('anchored power law', 'severe-site plateau'):
        r = next(m for m in mc if m['case'] == case and m['wire_case'] == 'likely')
        med = float('inf') if r['median_years_to_failure'] == 'never' else r['median_years_to_failure']
        res[case] = ('survives' if (med > 25 and r['P_fail_within_25yr'] < 0.10) else 'fails' if med < 15 else 'in between', r)
    states = {v[0] for v in res.values()}
    rating = 'RIGHT' if states == {'survives'} else 'WRONG' if states == {'fails'} else 'PARTLY'
    return res, rating


def main():
    d, meta, loc, sp = load_weather()
    out = {}
    v1, v1ok = v1_part0(d, sp); pd.DataFrame(v1).to_csv(os.path.join(RES, 'mesh_v1_pvlib_vs_part0.csv'), index=False)
    uv = a1_uv(d, sp); pd.DataFrame(uv).to_csv(os.path.join(RES, 'mesh_uv340.csv'), index=False)
    wet, resid_max = [], 0.0
    for wk in ('bad', 'likely', 'good'):
        for f in ('N', 'S'):
            Tw, resid, h = wire_balance(d, sp, TILT[wk], AZ[f], WIRE_D_MM[wk], WIND_F[wk], ALPHA[wk], EPS[wk])
            resid_max = max(resid_max, float(resid.max()))
            s = wetness_stats(d, sp, Tw, f'{wk} inputs, {f}-facing'); s['h_median_W_m2K'] = round(float(np.median(h)), 1); wet.append(s)
    air = wetness_stats(d, sp, d['temp_air'].values, 'air (no wire physics)'); wet.append(air)
    # plan v2 point 6: one-at-a-time sensitivity (north-facing; each input moved to bad and good, others likely)
    base = dict(tilt=TILT['likely'], D=WIRE_D_MM['likely'], wf=WIND_F['likely'], a=ALPHA['likely'], e=EPS['likely'])
    sens = []
    for key, table in (('tilt', TILT), ('D', WIRE_D_MM), ('wf', WIND_F), ('a', ALPHA), ('e', EPS)):
        for side in ('bad', 'good'):
            q = dict(base); q[key] = table[side]
            Tw, _, _ = wire_balance(d, sp, q['tilt'], AZ['N'], q['D'], q['wf'], q['a'], q['e'])
            st = wetness_stats(d, sp, Tw, f'{key}={table[side]} ({side})')
            sens.append(dict(input=key, side=side, value=table[side], dew_on_wire_h=st['dew_on_wire_h'], mgcl2_liquid_h=st['mgcl2_liquid_h'], nacl_liquid_h=st['nacl_liquid_h']))
    Tw, _, _ = wire_balance(d, sp, base['tilt'], AZ['N'], base['D'], base['wf'], base['a'], base['e'])
    st = wetness_stats(d, sp, Tw, 'all likely')
    sens.insert(0, dict(input='(all likely)', side='likely', value='', dew_on_wire_h=st['dew_on_wire_h'], mgcl2_liquid_h=st['mgcl2_liquid_h'], nacl_liquid_h=st['nacl_liquid_h']))
    pd.DataFrame(sens).to_csv(os.path.join(RES, 'mesh_sensitivity_wetness.csv'), index=False)
    pd.DataFrame(wet).to_csv(os.path.join(RES, 'mesh_wetness.csv'), index=False)
    plate_pct, v2ok = v2_plate(d, sp)
    v3ok = bool(resid_max < 1e-6)
    salt, longest = a4_salt_dust(d); pd.DataFrame(salt).to_csv(os.path.join(RES, 'mesh_salt_dust.csv'), index=False)
    likely_dd = next(r['salt_dose_ug_cm2'] for r in salt if r['deposition_case'] == 'likely' and r['period'].startswith('longest dry spell, median'))
    grid, mc, severe = b_pitting(likely_dd)      # 'severe' (salt dose vs 600) is reported only, not used for the rating
    pd.DataFrame(grid).to_csv(os.path.join(RES, 'mesh_pitting_grid.csv'), index=False)
    pd.DataFrame(mc).to_csv(os.path.join(RES, 'mesh_pitting_mc.csv'), index=False)
    res15, w15 = rate_w15(mc)
    val = [dict(check='V1 pvlib vs Part 0 sun on walls (all four within 5 %, each within 10 %)', value=f"{v1[-1]['diff_pct']} % (all four)", passed=v1ok),
           dict(check='V2 flat dew condenser: share of nights with dew in the field range 27-55 %', value=f'{plate_pct} %', passed=v2ok),
           dict(check='V3 wire heat balance closes every hour (max residual < 1e-6 W/m2)', value=f'{resid_max:.2e}', passed=v3ok),
           dict(check='V4 chloride model vs measured Gulf values', value='not applicable: no chloride model was built (measured Gulf ranges used directly)', passed='n/a')]
    pd.DataFrame(val).to_csv(os.path.join(RES, 'mesh_validation.csv'), index=False)
    uvl = next(u for u in uv if u['aerosol'] == 'weather file' and u['orientation'] == 'S' and u['tilt_case'] == 'likely')
    uvd = next(u for u in uv if u['aerosol'] == 'dusty (sensitivity)' and u['orientation'] == 'S' and u['tilt_case'] == 'likely')
    ratings = [
        dict(row='W13a', claim='mesh coating "passed" > 1,000 h of continuous simulated solar irradiance (UV)', rating='NOT TESTED',
             reason=f"no test was done; for scale (doc 02 names no lamp or level), 1,000 h of light gives the 340-nm UV dose of about "
                    f"{uvl['days_if_1000h_continuous_0p35_xenon']}-{uvl['days_if_1000h_continuous_0p89']} days of Bahrain sun on a south-facing mesh "
                    f"(continuous xenon at 0.35 W/m2/nm to continuous UVA-340 at 0.89; ASTM G154 cycle 1 with 8 h light per 12 h: {uvl['test_equals_days_of_bahrain_sun']} days; "
                    f"dusty air: up to {uvd['days_if_1000h_continuous_0p89']} days), vs the 15-25 yr life claimed; dose only - heat, moisture and spectrum differences mean there is no accepted conversion"),
        dict(row='W13b', claim='mesh coating "passed" >= 1,000 h ASTM B117 salt spray without micro-pitting', rating='NOT TESTED',
             reason='no test was done; salt-spray hours have no accepted conversion to outdoor years'),
        dict(row='W13c', claim='> 80 % organic particle clearing efficiency after 1 year of field operation', rating='NOT TESTED',
             reason='no field operation happened; TiO2 light-driven oxidation can remove organic dirt (the claim is about organic particles only), but no field data exist for this coating; note: Gulf dust is mostly mineral, which the claim does not cover and which needs washing water - there is no washing rain June-September (see mesh_salt_dust.csv)'),
        dict(row='W15', claim='316L mesh lasts 15-25 years outdoors', rating=w15,
             reason='rule B (both cases must agree); likely wire %.2f mm, failure depth %.0f um: ' % (WIRE_D_MM['likely'], FAIL_FRAC['likely'] * WIRE_D_MM['likely'] * 1000)
                    + '; '.join(f"{c}: {v[0]} (median {v[1]['median_years_to_failure']} yr, P(fail <= 25 yr) {v[1]['P_fail_within_25yr']})" for c, v in res15.items())
                    + f"; likely salt dose before washing {likely_dd} ug/cm2 (bound case used {BOUND_DD})")]
    pd.DataFrame(ratings).to_csv(os.path.join(RES, 'mesh_ratings.csv'), index=False)
    json.dump(dict(METHOD=METHOD, pvlib=pvlib.__version__, numpy=np.__version__, pandas=pd.__version__), open(os.path.join(RES, 'mesh_run_info.json'), 'w'), indent=1, default=str)
    L = ['# Mesh exposure check - raw results (written by mesh_exposure.py; FIRST-PRINCIPLES + STANDARDS + PUBLISHED EVIDENCE, NOT a lab test)', '',
         '## Validation', *[f"- {v['check']}: {v['value']} -> {'PASS' if v['passed'] is True else ('FAIL' if v['passed'] is False else v['passed'])}" for v in val], '',
         '## Ratings (rules fixed in MESH_EXPOSURE_PLAN.md section 4 and in this script before the run)', *[f"- {r['row']} {r['rating']}: {r['reason']}" for r in ratings], '',
         'Details: mesh_uv340.csv, mesh_wetness.csv, mesh_sensitivity_wetness.csv, mesh_salt_dust.csv, mesh_pitting_grid.csv, mesh_pitting_mc.csv, mesh_v1_pvlib_vs_part0.csv, mesh_validation.csv, mesh_run_info.json.']
    open(os.path.join(RES, 'MESH_EXPOSURE_RESULTS.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
