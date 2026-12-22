"""R2: UV-days for S-facing 40 deg mesh (claimed 194.3 days) - own pipeline.
Own EPW read, own sun (NOAA, centre = file hour - 0.5 as in run 2), own POA assembly (beam + Perez sky via pvlib.perez
+ ground), pvlib SPECTRL2 only for the spectrum. Route (a) = the stated method (340-nm share of SPECTRL2 POA x measured POA).
Route (b) = different scaling: SPECTRL2 clear-sky 340-nm POA x (measured GHI / SPECTRL2 clear GHI, capped at 1.2).
Also: ASTM G154 cycle 1 dose = 0.89 W/m2/nm x 1000 h x 8/12."""
import numpy as np, pandas as pd, pvlib, os
from common_review import *
d = read_epw_raw()
test = 0.89 * 1000 * 8 / 12
print('ASTM G154 cycle 1 dose for 1000 h: %.1f Wh/m2/nm (lamp-on hours %.1f)' % (test, 1000 * 8 / 12))
def run(offset, tilt=40, sa=180, aod_fixed=None):
    zen, az, _ = noaa_sun(d['month'], d['day'], d['hour'].values + offset)
    doy = pd.to_datetime(dict(year=2021, month=d['month'], day=d['day'])).dt.dayofyear.values
    E0 = 1367 * (1 + 0.033 * np.cos(2 * np.pi * doy / 365))
    # refraction-free zenith is fine for this check
    day = zen < 89
    ca = aoi_cos(tilt, sa, zen, az)
    aoi = np.degrees(np.arccos(np.clip(ca, -1, 1)))
    am = pvlib.atmosphere.get_relative_airmass(np.where(day, zen, 89))
    sky = np.nan_to_num(pvlib.irradiance.perez(tilt, sa, d['dhi'].values, d['dni'].values, E0, zen, az, am, return_components=False))
    poa = np.clip(d['dni'].values * np.clip(ca, 0, None) * (zen < 90) + sky + d['ghi'].values * 0.2 * (1 - np.cos(np.radians(tilt))) / 2, 0, None)
    T = d['temp_air'].values; RH = d['rh'].values
    pw = np.clip(pvlib.atmosphere.gueymard94_pw(T, RH), 0.1, None)
    aod = d['aod'].values if aod_fixed is None else np.full(len(d), aod_fixed)
    sr = pvlib.spectrum.spectrl2(apparent_zenith=zen[day], aoi=aoi[day], surface_tilt=tilt, ground_albedo=0.2,
                                 surface_pressure=d['p'].values[day].astype(float), relative_airmass=np.clip(am[day], None, 40),
                                 precipitable_water=pw[day], ozone=0.30, aerosol_turbidity_500nm=aod[day], dayofyear=doy[day])
    wl = sr['wavelength']; g = np.nan_to_num(sr['poa_global'])
    i340 = np.searchsorted(wl, 340.0)
    w = (340.0 - wl[i340 - 1]) / (wl[i340] - wl[i340 - 1])
    e340 = (1 - w) * g[i340 - 1] + w * g[i340]
    tot = np.trapezoid(g, wl, axis=0)
    frac = np.where(tot > 1, e340 / np.maximum(tot, 1), 0)
    uv_a = np.zeros(len(d)); uv_a[day] = frac * poa[day]
    # route b: clear-sky GHI from SPECTRL2 (horizontal) to scale
    srh = pvlib.spectrum.spectrl2(apparent_zenith=zen[day], aoi=zen[day], surface_tilt=0, ground_albedo=0.2,
                                  surface_pressure=d['p'].values[day].astype(float), relative_airmass=np.clip(am[day], None, 40),
                                  precipitable_water=pw[day], ozone=0.30, aerosol_turbidity_500nm=aod[day], dayofyear=doy[day])
    ghi_clear = np.trapezoid(np.nan_to_num(srh['poa_global']), wl, axis=0)
    k = np.clip(np.where(ghi_clear > 1, d['ghi'].values[day] / np.maximum(ghi_clear, 1), 0), 0, 1.2)
    uv_b = np.zeros(len(d)); uv_b[day] = e340 * k
    return uv_a.sum(), uv_b.sum(), uv_a.max()
rows = []
for lab, off in (('run 2 timing (file hour - 0.5)', -0.5), ('data-centred timing (file hour - 1.0)', -1.0)):
    for aodl, aodv in (('weather file AOD', None), ('dusty AOD 0.5', 0.5)):
        a, b, pk = run(off, aod_fixed=aodv)
        rows.append(dict(timing=lab, aerosol=aodl, dose_route_a=round(a, 1), uv_days_route_a=round(test / a * 365, 1),
                         dose_route_b=round(b, 1), uv_days_route_b=round(test / b * 365, 1), peak_route_a=round(pk, 3)))
df = pd.DataFrame(rows); print(df.to_string(index=False))
df.to_csv(os.path.join(os.path.dirname(__file__), '..', 'r2_uv340.csv'), index=False)
