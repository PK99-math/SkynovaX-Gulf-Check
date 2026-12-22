"""Shared helpers for the independent review (own code; does NOT import mesh_exposure.py).
Own EPW reader + own NOAA (Meeus) solar position, so the sun timing is checked by a separate route."""
import numpy as np, pandas as pd, os
ROOT = os.environ.get('SKY', '/tmp/rv')
EPW = os.path.join(ROOT, 'EnergyPlus_Day1/weather/BHR_MU_Bahrain.Intl.AP.411500_TMYx.2011-2025.epw')
LAT, LON, TZ = 26.2618, 50.6433, 3.0
SIGMA = 5.670374419e-8

def read_epw_raw():
    cols = ['year','month','day','hour','minute','flags','temp_air','temp_dew','rh','p','etr','etrn','ir_h','ghi','dni','dhi',
            'gh_ill','dn_ill','dh_ill','zen_lum','wdir','wspd','tsky','osky','vis','ceil','pwo','pwc','pw','aod','snow','dsls','albedo','rain','rainq']
    d = pd.read_csv(EPW, skiprows=8, header=None, names=cols)
    return d

def noaa_sun(month, day, hour_decimal_local, year=2021):
    """NOAA / Meeus solar position. hour_decimal_local = local STANDARD time (UTC+3) in decimal hours of that day.
    Returns zenith (deg, geometric), azimuth (deg from N, clockwise), solar-noon local time (h)."""
    t = pd.to_datetime(dict(year=year, month=month, day=day)).values.astype('datetime64[D]')
    jd0 = (t - np.datetime64('2000-01-01')).astype(float) + 2451544.5      # JD at 00:00 UTC of the date
    jd = jd0 + (hour_decimal_local - TZ) / 24.0
    T = (jd - 2451545.0) / 36525.0
    L0 = np.mod(280.46646 + T * (36000.76983 + T * 0.0003032), 360)
    M = 357.52911 + T * (35999.05029 - 0.0001537 * T)
    e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T)
    Mr = np.radians(M)
    C = np.sin(Mr) * (1.914602 - T * (0.004817 + 0.000014 * T)) + np.sin(2 * Mr) * (0.019993 - 0.000101 * T) + np.sin(3 * Mr) * 0.000289
    true_long = L0 + C
    omega = 125.04 - 1934.136 * T
    app_long = true_long - 0.00569 - 0.00478 * np.sin(np.radians(omega))
    eps0 = 23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60
    eps = eps0 + 0.00256 * np.cos(np.radians(omega))
    decl = np.degrees(np.arcsin(np.sin(np.radians(eps)) * np.sin(np.radians(app_long))))
    y = np.tan(np.radians(eps / 2)) ** 2
    L0r = np.radians(L0)
    eot = 4 * np.degrees(y * np.sin(2 * L0r) - 2 * e * np.sin(Mr) + 4 * e * y * np.sin(Mr) * np.cos(2 * L0r)
                         - 0.5 * y * y * np.sin(4 * L0r) - 1.25 * e * e * np.sin(2 * Mr))           # minutes
    tst = hour_decimal_local * 60 + eot + 4 * LON - 60 * TZ                                           # true solar time, min
    ha = tst / 4 - 180
    latr, dr, har = np.radians(LAT), np.radians(decl), np.radians(ha)
    cz = np.sin(latr) * np.sin(dr) + np.cos(latr) * np.cos(dr) * np.cos(har)
    zen = np.degrees(np.arccos(np.clip(cz, -1, 1)))
    az = np.degrees(np.arctan2(np.sin(har), np.cos(har) * np.sin(latr) - np.tan(dr) * np.cos(latr))) + 180
    noon = (720 - 4 * LON - eot + 60 * TZ) / 60
    return zen, np.mod(az, 360), noon

def aoi_cos(tilt, surf_az, zen, az):
    t, sa, z, a = map(np.radians, (tilt, surf_az, zen, az))
    return np.cos(z) * np.cos(t) + np.sin(z) * np.sin(t) * np.cos(a - sa)
