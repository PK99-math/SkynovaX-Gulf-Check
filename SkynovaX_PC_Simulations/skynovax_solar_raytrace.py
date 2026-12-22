"""
SkynovaX - Solar Ray-Tracer for the façade (real Bahrain year)
==============================================================
Ray-traces the sun for every daylight hour of a real Bahrain weather year onto ~4,400
panels of the SkynovaX tower (4 façades + roof), including shading by nearby buildings.

Outputs
  solar_twin_3d.html      interactive 3D model (opens in your browser: spin, zoom, switch views)
  solar_summary.png       validation against measured Bahrain wall-sun data + results by face/height
  solar_panels.csv        every panel's yearly sun (kWh/m2)

Method
  Sun position: NOAA solar position equations, every hour, Bahrain (26.27 N, 50.63 E, UTC+3).
  Weather: Bahrain Intl Airport typical year (TMYx 2011-2025): direct (DNI), diffuse (DHI), global (GHI).
  Panel sun = direct x cos(angle) x (not shaded) + diffuse x sky view + ground-reflected (albedo 0.25).
  Shading: a ray from each panel toward the sun is tested against every neighbouring building.
  Honest limits: isotropic diffuse sky; the neighbouring buildings are ILLUSTRATIVE (not a real site);
  no reflections between buildings.

Run:   python skynovax_solar_raytrace.py           (~2-10 min)
Needs: pip install numpy pandas matplotlib plotly
"""
import io
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

EPW_URL = ("https://climate.onebuilding.org/WMO_Region_2_Asia/BHR_Bahrain/"
           "BHR_MU_Bahrain.Intl.AP.411500_TMYx.2011-2025.zip")
LAT, LON, TZ = 26.27, 50.63, 3.0
ALBEDO = 0.25

# Tower (from the SkynovaX calculations): 142.9 m square, 50 floors x 3.5 m
SIDE, FLOORS, FLOOR_H = 142.86, 50, 3.5
H = FLOORS * FLOOR_H
COLS = 22                                   # panel columns per façade

# Illustrative neighbouring buildings: (centre x, centre y, width x, width y, height) in metres.
# x = east, y = north, tower centred at (0, 0). NOT a real site, just a realistic city setting.
NEIGHBOURS = [
    (-250,   30,  60,  60, 120),
    ( 235,  -40,  70,  70, 200),
    (  30,  255, 110,  50,  90),
    ( -70, -265,  60,  60, 150),
    ( 290,  230,  80,  80,  60),
    (-300, -230,  50,  90, 110),
    ( 160, -250,  60,  40,  80),
]
# Measured average daily sun on vertical walls in Bahrain (Muneer, Alnaser & Fairooz 2007), MJ/m2/day
MEASURED = {"North": 4.0, "East": 9.4, "South": 11.9, "West": 11.3}

t0 = time.time()


# ------------------------------------------------------------------ weather
def load_weather():
    local = sorted(Path(".").glob("*.epw")) + sorted(Path(".").glob("BHR_MU_Bahrain*.zip"))
    if local:
        raw = local[0].read_bytes(); print("Using local weather file:", local[0].name)
    else:
        print("Downloading Bahrain weather year...")
        req = urllib.request.Request(EPW_URL, headers={"User-Agent": "SkynovaX-research/1.0"})
        raw = urllib.request.urlopen(req, timeout=120).read()
        Path(EPW_URL.rsplit("/", 1)[-1]).write_bytes(raw)
    if raw[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            raw = z.read(next(n for n in z.namelist() if n.lower().endswith(".epw")))
    df = pd.read_csv(io.StringIO(raw.decode("latin-1")), skiprows=8, header=None).iloc[:8760]
    return pd.DataFrame({"month": df[1], "day": df[2], "hour": df[3],
                         "GHI": df[13].astype(float), "DNI": df[14].astype(float), "DHI": df[15].astype(float)})


wx = load_weather()
doy = pd.to_datetime(dict(year=2025, month=wx.month, day=wx.day)).dt.dayofyear.values


def sun_position(doy, hour_local):
    """NOAA solar position. Returns elevation and azimuth (degrees, azimuth from north, clockwise)."""
    g = 2 * np.pi / 365 * (doy - 1 + (hour_local - 12) / 24)
    eqt = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g)
                    - 0.014615 * np.cos(2 * g) - 0.040849 * np.sin(2 * g))
    decl = (0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g) - 0.006758 * np.cos(2 * g)
            + 0.000907 * np.sin(2 * g) - 0.002697 * np.cos(3 * g) + 0.00148 * np.sin(3 * g))
    tst = hour_local * 60 + eqt + 4 * LON - 60 * TZ
    ha = np.radians(tst / 4 - 180)
    lat = np.radians(LAT)
    cosz = np.sin(lat) * np.sin(decl) + np.cos(lat) * np.cos(decl) * np.cos(ha)
    el = 90 - np.degrees(np.arccos(np.clip(cosz, -1, 1)))
    az = (np.degrees(np.arctan2(np.sin(ha), np.cos(ha) * np.sin(lat) - np.tan(decl) * np.cos(lat))) + 180) % 360
    return el, az


el, az = sun_position(doy, wx.hour.values - 0.5)              # EPW hours end on the hour: use mid-hour
sun = np.stack([np.sin(np.radians(az)) * np.cos(np.radians(el)),
                np.cos(np.radians(az)) * np.cos(np.radians(el)),
                np.sin(np.radians(el))], axis=1)
up = (el > 0) & ((wx.DNI.values > 0) | (wx.DHI.values > 0))
print(f"Daylight hours with sun: {up.sum():,}")

# ------------------------------------------------------------------ panels
h = SIDE / 2
FACES = {   # name: (outward normal, azimuth the face points to)
    "South": (np.array([0, -1, 0]), 180), "East": (np.array([1, 0, 0]), 90),
    "North": (np.array([0, 1, 0]), 0),     "West": (np.array([-1, 0, 0]), 270),
}
rows = []
for face, (n, _) in FACES.items():
    along = np.array([-n[1], n[0], 0])                        # horizontal direction along the face
    for i in range(COLS):
        for k in range(FLOORS):
            s0, s1 = -h + SIDE * i / COLS, -h + SIDE * (i + 1) / COLS
            z0, z1 = k * FLOOR_H, (k + 1) * FLOOR_H
            base = n * h
            quad = [base + along * s0 + [0, 0, z0], base + along * s1 + [0, 0, z0],
                    base + along * s1 + [0, 0, z1], base + along * s0 + [0, 0, z1]]
            centre = base + along * (s0 + s1) / 2 + [0, 0, (z0 + z1) / 2]
            rows.append(dict(face=face, col=i, floor=k + 1, height=(z0 + z1) / 2, n=n, quad=quad, centre=centre))
for i in range(COLS):
    for j in range(COLS):
        x0, x1 = -h + SIDE * i / COLS, -h + SIDE * (i + 1) / COLS
        y0, y1 = -h + SIDE * j / COLS, -h + SIDE * (j + 1) / COLS
        rows.append(dict(face="Roof", col=i, floor=FLOORS + 1, height=H, n=np.array([0, 0, 1]),
                         quad=[[x0, y0, H], [x1, y0, H], [x1, y1, H], [x0, y1, H]],
                         centre=np.array([(x0 + x1) / 2, (y0 + y1) / 2, H])))
panels = pd.DataFrame(rows)
N = np.stack(panels.n.values).astype(float)
C = np.stack(panels.centre.values).astype(float) + N * 0.05     # start rays just off the surface
print(f"Panels: {len(panels):,}")

# ------------------------------------------------------------------ ray tracing
boxes = np.array([[x - wx_ / 2, y - wy / 2, 0, x + wx_ / 2, y + wy / 2, hh] for x, y, wx_, wy, hh in NEIGHBOURS])
S, dni, dhi, ghi = sun[up], wx.DNI.values[up], wx.DHI.values[up], wx.GHI.values[up]
n_h = len(S)
beam_free = np.zeros(len(panels)); beam = np.zeros(len(panels))
tilt_cos = N[:, 2]
sky_view = (1 + tilt_cos) / 2
diffuse = sky_view * dhi.sum() + (1 - sky_view) * ALBEDO * ghi.sum()      # Wh/m2 per year
peak_hour = np.argmax(dni * np.clip(S @ np.array([0, -1, 0]), 0, None) + dhi)   # a bright south-sun hour

BATCH = 150
peak_beam = np.zeros(len(panels))
for b0 in range(0, n_h, BATCH):
    Sb = S[b0:b0 + BATCH]                                    # (B, 3)
    cos = np.clip(N @ Sb.T, 0, None)                         # (P, B)
    lit = cos > 0
    shaded = np.zeros_like(lit)
    inv = 1.0 / np.where(np.abs(Sb) < 1e-9, 1e-9, Sb)         # (B, 3)
    for bx in boxes:
        tmin = np.full(lit.shape, -np.inf); tmax = np.full(lit.shape, np.inf)
        for ax in range(3):
            t1 = (bx[ax] - C[:, ax:ax + 1]) * inv[None, :, ax]
            t2 = (bx[ax + 3] - C[:, ax:ax + 1]) * inv[None, :, ax]
            tmin = np.maximum(tmin, np.minimum(t1, t2)); tmax = np.minimum(tmax, np.maximum(t1, t2))
        shaded |= lit & (tmax >= np.maximum(tmin, 0))
    contrib = cos * dni[b0:b0 + BATCH][None, :]
    beam_free += contrib.sum(axis=1)
    beam += (contrib * ~shaded).sum(axis=1)
    if b0 <= peak_hour < b0 + BATCH:
        j = peak_hour - b0
        peak_beam = contrib[:, j] * ~shaded[:, j]
    print(f"  ray tracing {min(b0 + BATCH, n_h) / n_h:5.0%}  ({time.time() - t0:4.0f} s)")

panels["kWh_m2_yr"] = (beam + diffuse) / 1000
panels["kWh_m2_yr_no_neighbours"] = (beam_free + diffuse) / 1000
panels["shading_loss_pct"] = 100 * (1 - (beam + diffuse) / np.maximum(beam_free + diffuse, 1e-9))
panels["peak_W_m2"] = peak_beam + sky_view * dhi[peak_hour] + (1 - sky_view) * ALBEDO * ghi[peak_hour]
panels.drop(columns=["n", "quad", "centre"]).to_csv("solar_panels.csv", index=False)

# ------------------------------------------------------------------ validation + summary figure
walls = panels[panels.face != "Roof"]
model_day = walls.groupby("face").kWh_m2_yr_no_neighbours.mean() * 3.6 / 365      # MJ/m2/day
order = ["North", "East", "South", "West"]
fig, axes = plt.subplots(1, 3, figsize=(16, 4.6))
x = np.arange(4)
axes[0].bar(x - 0.2, [MEASURED[f] for f in order], 0.38, color="#f47230", label="Measured (Muneer et al. 2007)")
axes[0].bar(x + 0.2, [model_day[f] for f in order], 0.38, color="#257de0", label="This ray-tracer (open site)")
for i, f in enumerate(order):
    err = (model_day[f] - MEASURED[f]) / MEASURED[f] * 100
    axes[0].text(i + 0.2, model_day[f] + 0.2, f"{err:+.0f}%", ha="center", fontsize=9)
axes[0].set_xticks(x, order); axes[0].set_ylabel("MJ/m² per day (yearly average)")
axes[0].set_title("Validation: sun on Bahrain walls", loc="left"); axes[0].legend(frameon=False, fontsize=8)

colors = {"North": "#257de0", "East": "#00b894", "South": "#f47230", "West": "#f2a600"}
for f in order:
    g = walls[walls.face == f].groupby("height").kWh_m2_yr.mean()
    axes[1].plot(g.values, g.index, color=colors[f], lw=2, label=f)
axes[1].set_xlabel("kWh/m² per year"); axes[1].set_ylabel("Height (m)")
axes[1].set_title("Yearly sun by face and height\n(lower floors shaded by neighbours)", loc="left")
axes[1].legend(frameon=False)

face_total = walls.groupby("face").kWh_m2_yr.sum()
share = (face_total / face_total.sum() * 100).reindex(order)
axes[2].barh(order[::-1], share.values[::-1], color=[colors[f] for f in order[::-1]], height=.55)
for i, v in enumerate(share.values[::-1]):
    axes[2].text(v + 0.5, i, f"{v:.0f}%", va="center")
axes[2].set_xlabel("Share of all sun hitting the façade (%)")
axes[2].set_title("Where the coating matters most", loc="left")
for a in axes:
    a.spines[["top", "right"]].set_visible(False); a.grid(alpha=.25)
fig.suptitle("SkynovaX solar ray-trace · Bahrain typical year (TMYx 2011–2025) · neighbouring buildings are illustrative",
             x=0.01, ha="left")
fig.tight_layout(); fig.savefig("solar_summary.png", dpi=130)

# ------------------------------------------------------------------ interactive 3D model
import plotly.graph_objects as go

quads = np.stack(panels.quad.values).astype(float)          # (P, 4, 3)
verts = quads.reshape(-1, 3)
p_idx = np.arange(len(panels)) * 4
I = np.concatenate([p_idx, p_idx]); J = np.concatenate([p_idx + 1, p_idx + 2]); K = np.concatenate([p_idx + 2, p_idx + 3])


def face_colour(values):
    return np.concatenate([values, values])


views = {
    "Yearly sun (kWh/m²)": (panels.kWh_m2_yr.values, "Inferno"),
    "Shading by neighbours (% lost)": (panels.shading_loss_pct.values, "Blues"),
    "Bright summer hour (W/m²)": (panels.peak_W_m2.values, "Inferno"),
}
first = list(views)[0]
tower = go.Mesh3d(x=verts[:, 0], y=verts[:, 1], z=verts[:, 2], i=I, j=J, k=K,
                  intensity=face_colour(views[first][0]), intensitymode="cell",
                  colorscale=views[first][1], colorbar=dict(title=first, len=0.6),
                  flatshading=True, name="SkynovaX tower",
                  hovertemplate="%{intensity:.0f}<extra></extra>")
traces = [tower]
for x0, y0, z0, x1, y1, z1 in boxes:
    bxv = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                    [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
    traces.append(go.Mesh3d(x=bxv[:, 0], y=bxv[:, 1], z=bxv[:, 2],
                            i=[0, 0, 4, 4, 0, 0, 1, 1, 2, 2, 3, 3], j=[1, 2, 5, 6, 1, 5, 2, 6, 3, 7, 0, 4],
                            k=[2, 3, 6, 7, 5, 4, 6, 5, 7, 6, 4, 7], color="#5a6270", opacity=0.55,
                            hoverinfo="skip", showscale=False, name="neighbour (illustrative)"))
g = 420
traces.append(go.Mesh3d(x=[-g, g, g, -g], y=[-g, -g, g, g], z=[0, 0, 0, 0], i=[0, 0], j=[1, 2], k=[2, 3],
                        color="#1b1f27", hoverinfo="skip", showscale=False))
R_DOME = 380
for label, day, col in [("21 Jun", 172, "#ffcc72"), ("21 Mar", 80, "#f18a59"), ("21 Dec", 355, "#ec4647")]:
    hrs = np.linspace(4, 20, 200)
    e, a = sun_position(np.full_like(hrs, day), hrs)
    m = e > 0
    v = np.stack([np.sin(np.radians(a)) * np.cos(np.radians(e)), np.cos(np.radians(a)) * np.cos(np.radians(e)),
                  np.sin(np.radians(e))], axis=1)[m] * R_DOME
    traces.append(go.Scatter3d(x=v[:, 0], y=v[:, 1], z=v[:, 2], mode="lines", line=dict(color=col, width=5),
                               name=f"sun path {label}", hoverinfo="name"))
    noon = np.argmax(e)
    traces.append(go.Scatter3d(x=[v[np.argmax(e[m]), 0]], y=[v[np.argmax(e[m]), 1]], z=[v[np.argmax(e[m]), 2]],
                               mode="markers+text", marker=dict(size=6, color=col), text=[label],
                               textfont=dict(color=col), showlegend=False, hoverinfo="skip"))
fig3 = go.Figure(traces)
buttons = [dict(label=name, method="restyle",
                args=[{"intensity": [face_colour(vals)], "colorscale": [cs], "colorbar.title.text": name}, [0]])
           for name, (vals, cs) in views.items()]
fig3.update_layout(
    template="plotly_dark", paper_bgcolor="#080b14",
    title=dict(text="SkynovaX Digital Twin · solar ray-trace, Bahrain typical year · "
                    "<span style='font-size:12px;color:#9aa9bd'>grey buildings are illustrative</span>", x=0.01),
    scene=dict(aspectmode="data", xaxis=dict(visible=False), yaxis=dict(visible=False), zaxis=dict(visible=False),
               camera=dict(eye=dict(x=1.3, y=-1.5, z=0.8)), bgcolor="#080b14"),
    updatemenus=[dict(buttons=buttons, direction="down", x=0.01, y=0.93, xanchor="left",
                      bgcolor="#101a29", font=dict(color="#edf2fa"))],
    legend=dict(x=0.01, y=0.05), margin=dict(l=0, r=0, t=50, b=0))
fig3.write_html("solar_twin_3d.html", include_plotlyjs="cdn")

# ------------------------------------------------------------------ report
print(f"\nDone in {time.time() - t0:.0f} s.\n")
print("Validation, yearly average sun on walls (MJ/m2/day), open site:")
for f in order:
    print(f"  {f:6s} measured {MEASURED[f]:5.1f}   model {model_day[f]:5.1f}   "
          f"({(model_day[f] - MEASURED[f]) / MEASURED[f] * 100:+.0f}%)")
print("\nYearly sun per face with neighbours (kWh/m2):",
      {f: round(walls[walls.face == f].kWh_m2_yr.mean()) for f in order})
print(f"Roof: {panels[panels.face == 'Roof'].kWh_m2_yr.mean():.0f} kWh/m2")
print("Share of façade sun by face:", {f: f"{share[f]:.0f}%" for f in order})
print("\nSaved: solar_twin_3d.html (open in browser), solar_summary.png, solar_panels.csv")
