"""
SkynovaX Day 4 - shared settings and helpers (cities, climates, weather files, daylight metrics, run wrapper).

Everything here only CHOOSES inputs for the Day 2 tower model (EnergyPlus_Day2/scripts/build_tower_model.py).
With the default inputs that model gives exactly the Day 1-3 Bahrain results.
"""
import os, sys, glob, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
DAY4 = os.path.dirname(HERE)
SKY = os.path.dirname(DAY4)
sys.path.insert(0, os.path.join(SKY, 'EnergyPlus_Day2', 'scripts'))
sys.path.insert(0, os.path.join(SKY, 'EnergyPlus_Day1', 'scripts'))
RESULTS = os.path.join(DAY4, 'results'); os.makedirs(RESULTS, exist_ok=True)
INPUTS = os.path.join(DAY4, 'inputs')
W_GULF = os.path.join(SKY, 'EnergyPlus_Day1', 'weather_gulf')
W_FUT = os.path.join(SKY, 'EnergyPlus_Day1', 'weather_future')

# Source of all weather data: climate.onebuilding.org TMYx 2011-2025 (today) and Future Weather Generator
# (CMIP6 ensemble, morphed from the same TMYx files) - see ENVIRONMENT_2026-12-11.txt / Day 1 README.
CITIES = {
    'Bahrain': 'BHR_MU_Bahrain.Intl.AP.411500_TMYx.2011-2025',
    'Doha':    'QAT_DA_Doha.Intl.AP.411700_TMYx.2011-2025',
    'Dubai':   'ARE_DU_Dubai.Intl.AP.411940_TMYx.2011-2025',
    'Kuwait':  'KWT_FA_Kuwait.Intl.AP.405820_TMYx.2011-2025',
    'Muscat':  'OMN_MA_Muscat.Intl.AP.412560_TMYx.2011-2025',
    'Riyadh':  'SAU_RI_Riyadh-Khalid.Intl.AP.404370_TMYx.2011-2025',
}
# 'today' = TMYx 2011-2025 (the file used on Days 1-3); 'fwg_present' = the Future Weather Generator's own
# present-day file (needed to measure its offset from TMYx, criticism R4); then 4 emission scenarios x 2 periods.
FUTURES = [f'ssp{s}_{y}' for y in (2050, 2080) for s in ('126', '245', '370', '585')]
CLIMATES = ['today', 'fwg_present'] + FUTURES

# design days used for sizing (same list as Days 1-3); a city missing any of them cannot be sized the same way
DESIGN_DAYS = ['Ann Htg 99.6% Condns DB', 'Ann Clg .4% Condns DB=>MWB', 'Ann Clg .4% Condns WB=>MDB'] + \
    [f'{m} .4% Condns DB=>MCWB' for m in ['January', 'February', 'March', 'April', 'May', 'June',
                                          'August', 'September', 'October', 'November', 'December']]
CHILLER_CURVE_MAX_OAT = 46.11   # upper limit of the Carrier 30XA catalogue curves (EnergyPlus DataSets/AirCooledChiller.idf)


def ddy_path(city):
    return os.path.join(W_GULF, CITIES[city], CITIES[city] + '.ddy')


def epw_path(city, climate='today'):
    if climate == 'today':
        return os.path.join(W_GULF, 'epw_all', CITIES[city] + '.epw')
    pre = CITIES[city][:CITIES[city].index('.AP.') + 3]      # e.g. 'BHR_MU_Bahrain.Intl.AP'
    folder = os.path.join(W_FUT, CITIES[city] + '_FutureWeatherGenerator', 'weather')
    f = os.path.join(folder, f'{pre}_Present-day.epw' if climate == 'fwg_present' else f'{pre}_Ensemble_{climate}.epw')
    assert os.path.exists(f), f
    return f


def epw_header(epw):
    """Site location and 2 m ground temperatures from the weather file header (same depth as Days 1-3)."""
    with open(epw) as fh:
        head = [fh.readline() for _ in range(8)]
    loc = head[0].strip().split(',')
    site = (loc[1], float(loc[6]), float(loc[7]), float(loc[8]), float(loc[9]))
    g = head[3].strip().split(',')
    i = [k for k, x in enumerate(g) if x.strip() in ('2', '2.0')][0]
    gt = tuple(float(x) for x in g[i + 4:i + 16])
    assert len(gt) == 12
    return site, gt


def city_params(p, city, climate='today'):
    """Point a tower parameter set at a city and climate. Sizing (design days) ALWAYS uses today's .ddy:
    the AC is sized for today's climate and then has to cope with the future weather (criticism R5).
    Site location and ground temperatures are today's file header (ground changes slowly - ASSUMPTION)."""
    p = dict(p)
    site, gt = epw_header(epw_path(city, 'today'))
    p.update(epw=epw_path(city, climate), ddy=ddy_path(city), site=site, ground_temps=gt)
    return p


def daylight_metrics(run_dir):
    """Daylight at the middle-floor sensors (desk height 0.8 m, sensor 1 = 1/3 of the room depth from the window).
    Occupied daylight hours: Sun-Thu 08:00-18:00 (Bahrain work week as in the model). Metrics:
      DA300  % of those hours with >= 300 lux from daylight (EN 17037 / LEED-style target illuminance)
      UDI    % of hours 100-2000 lux ('useful daylight'), % > 2000 lux (too bright, risk of glare/overheating)
      DGI22  % of hours the EnergyPlus discomfort glare index is above 22 (the limit set in the model)."""
    import pandas as pd
    f = os.path.join(run_dir, 'out', 'eplusout.csv')
    d = pd.read_csv(f); d.columns = [c.strip() for c in d.columns]
    dt = d['Date/Time'].str.strip()
    mon = dt.str.slice(0, 2).astype(int); day = dt.str.slice(3, 5).astype(int); hr = dt.str.slice(7, 9).astype(int)
    wd = [datetime.date(2017, m, dd).weekday() for m, dd in zip(mon, day)]   # Mon=0 ... Sun=6
    occ = pd.Series([(w in (6, 0, 1, 2, 3)) for w in wd]) & hr.between(9, 18)  # hour ending 09..18 = 08:00-18:00
    out = {'occupied_daylight_hours': int(occ.sum())}
    for pt, sfx in ((1, ''), (2, '_3m')):           # sensor 1 = 1.5 m from the window, sensor 2 = 3 m (2/3 of the depth)
        E_all, G_all = [], []
        for side in ('S', 'E', 'N', 'W'):
            ce = [c for c in d.columns if c.startswith(f'M_PERIM_{side}_DAYLCTRL:Daylighting Reference Point {pt} Illuminance')]
            cg = [c for c in d.columns if c.startswith(f'M_PERIM_{side}_DAYLCTRL:Daylighting Reference Point {pt} Glare Index')]
            if not ce or not cg: return {} if pt == 1 else out
            E = d.loc[occ, ce[0]]; G = d.loc[occ, cg[0]]
            out[f'DA300{sfx}_{side}'] = 100 * (E >= 300).mean()
            out[f'DGI_over22{sfx}_{side}'] = 100 * (G > 22).mean()
            E_all.append(E); G_all.append(G)
        E = pd.concat(E_all); G = pd.concat(G_all)
        # (DGI note: with no blinds in the model, hours with the sun in view give DGI ~35-41 whatever the glass, so
        #  '% of hours > 22' hardly changes with darker glass; the median DGI shows the change in ordinary hours)
        out.update({f'DA300{sfx}': 100 * (E >= 300).mean(), f'UDI_100_2000{sfx}': 100 * E.between(100, 2000).mean(),
                    f'UDI_over2000{sfx}': 100 * (E > 2000).mean(), f'DGI_over22{sfx}': 100 * (G > 22).mean(),
                    f'DGI_median{sfx}': float(G[E > 0].median())})
    return out


def wet_bulb_stull(T, RH):
    """Wet-bulb temperature (C) from air temperature (C) and relative humidity (%): Stull (2011), J. Appl. Meteor.
    Climatol. 50, 2267-2269; valid for RH 5-99 % and T -20 to 50 C, error within about 1 C (sea-level pressure)."""
    import numpy as np
    T = np.asarray(T, float); RH = np.clip(np.asarray(RH, float), 5, 99)
    return (T * np.arctan(0.151977 * (RH + 8.313659) ** 0.5) + np.arctan(T + RH) - np.arctan(RH - 1.676331)
            + 0.00391838 * RH ** 1.5 * np.arctan(0.023101 * RH) - 4.686035)


def hottest_workday(epw):
    """Hottest Sun-Thu day of a weather file (highest daily max, then highest daily mean), 2017 calendar as the model
    (1 Jan = Sunday). Same rule as the Day 2 power-cut test (EnergyPlus_Day2/scripts/run_partC.py)."""
    rows = {}
    with open(epw) as fh:
        for line in fh.readlines()[8:]:
            f = line.split(',')
            rows.setdefault((int(f[1]), int(f[2])), []).append(float(f[6]))
    best = max((max(v), sum(v) / len(v), k) for k, v in rows.items()
               if datetime.date(2017, *k).weekday() in (6, 0, 1, 2, 3)
               and datetime.date(2017, 1, 9) <= datetime.date(2017, *k) <= datetime.date(2017, 12, 30))   # room for the 7-day warm-up
    return best[2], best[0]


def load_products():
    import pandas as pd
    return pd.read_csv(os.path.join(INPUTS, 'window_products.csv')).set_index('product_id')


def glass(pid):
    """Window inputs for a product: whole-window U, SHGC and VT straight from the data sheet (EnergyPlus simple glazing)."""
    r = load_products().loc[pid]
    return dict(win_U=float(r.U_W_m2K), win_SHGC=float(r.SHGC), win_VT=float(r.VT), win_SHGC_mult=1.0, win_VT_mult=1.0)


def outdoor_hours_above(epw, limit=CHILLER_CURVE_MAX_OAT):
    with open(epw) as fh:
        rows = fh.readlines()[8:]
    return sum(1 for r in rows if float(r.split(',')[6]) > limit)


def md_table(df, index=False, digits=2):
    """Markdown table without extra packages (pandas' to_markdown needs 'tabulate')."""
    d = df.reset_index() if index else df
    def fmt(v):
        if isinstance(v, float):
            return '' if v != v else f'{v:,.{digits}f}'
        return str(v)
    L = ['| ' + ' | '.join(str(x) for x in d.columns) + ' |', '|' + '---|' * len(d.columns)]
    L += ['| ' + ' | '.join(fmt(v) for v in r) + ' |' for r in d.itertuples(index=False)]
    return '\n'.join(L)
