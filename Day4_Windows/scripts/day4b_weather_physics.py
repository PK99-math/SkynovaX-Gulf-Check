"""
Day 4B upgrade U1 - the simple PHYSICS estimate that the hybrid model starts from (computed from the weather file
only, no EnergyPlus). For each city and climate it writes results/day4b_weather_physics.csv:

  H_vert_kWh_m2   sun on a vertical window, mean of the 4 sides (N, E, S, W), kWh per m2 per year
  DH24_kKh        cooling degree-hours above 24 C (outdoor dry-bulb), thousand K.h per year

Method (textbook, e.g. Duffie & Beckman, Solar Engineering of Thermal Processes, ch. 1-2):
  sun position from day of year and solar time (Cooper declination, Spencer equation of time), hour ending -> middle
  of the hour; sun on a vertical surface = beam (DNI x cos of incidence angle) + half the diffuse sky (isotropic sky)
  + half of the light reflected by the ground (ground reflectance 0.2 = ASSUMPTION, typical value).
This is deliberately simple: it is only the starting point; the learning model learns the correction from EnergyPlus.

Usage:  python3 Day4_Windows/scripts/day4b_weather_physics.py
"""
import os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c

GROUND_REFLECTANCE = 0.2
OUT = os.path.join(c.RESULTS, 'day4b_weather_physics.csv')


def read_epw(path):
    with open(path) as fh:
        head = fh.readline().split(',')
    lat, lon, tz = float(head[6]), float(head[7]), float(head[8])
    d = pd.read_csv(path, skiprows=8, header=None)
    return lat, lon, tz, d[1].values, d[2].values, d[3].values, d[6].values.astype(float), \
        d[13].values.astype(float), d[14].values.astype(float), d[15].values.astype(float)


def vertical_sun(path):
    lat, lon, tz, mon, day, hr, T, GHI, DNI, DHI = read_epw(path)
    doy = pd.to_datetime(dict(year=2017, month=mon, day=day)).dt.dayofyear.values
    B = 2 * np.pi * (doy - 1) / 365
    eot = 229.18 * (0.000075 + 0.001868 * np.cos(B) - 0.032077 * np.sin(B) - 0.014615 * np.cos(2 * B) - 0.04089 * np.sin(2 * B))
    decl = np.radians(23.45 * np.sin(2 * np.pi * (284 + doy) / 365))
    clock = hr - 0.5                                             # EPW values are for the hour ENDING at 'hr'
    solar_time = clock + (4 * (lon - 15 * tz) + eot) / 60
    w = np.radians(15 * (solar_time - 12))
    phi = np.radians(lat)
    cos_z = np.sin(phi) * np.sin(decl) + np.cos(phi) * np.cos(decl) * np.cos(w)
    sun_up = cos_z > 0
    # sun direction (x = east, y = north, z = up)
    sx = -np.cos(decl) * np.sin(w)
    sy = np.cos(phi) * np.sin(decl) - np.sin(phi) * np.cos(decl) * np.cos(w)
    H = {}
    for side, (nx, ny) in dict(N=(0, 1), E=(1, 0), S=(0, -1), W=(-1, 0)).items():
        cos_i = np.where(sun_up, np.clip(sx * nx + sy * ny, 0, None), 0)
        Iv = DNI * cos_i + 0.5 * DHI + 0.5 * GROUND_REFLECTANCE * GHI
        H[side] = Iv.sum() / 1000
    DH24 = np.clip(T - 24, 0, None).sum() / 1000
    return dict(H_vert_kWh_m2=np.mean(list(H.values())), **{f'H_{k}_kWh_m2': v for k, v in H.items()}, DH24_kKh=DH24)


def table():
    rows = []
    for city in c.CITIES:
        for cl in c.CLIMATES:              # today, the FWG present-day file (used by Day 4A part a) and 8 futures
            try:
                f = c.epw_path(city, cl)
            except AssertionError:
                continue
            if not os.path.exists(f):
                continue
            rows.append(dict(city=city, climate=cl, **vertical_sun(f)))
    return pd.DataFrame(rows)


if __name__ == '__main__':
    T = table()
    T.round(3).to_csv(OUT, index=False)
    print(T.round(1).to_string(index=False))
    print('written:', OUT)
