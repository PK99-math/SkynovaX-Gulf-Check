"""
SkynovaX - Virtual Wind Tunnel (2D lattice-Boltzmann CFD)
==========================================================
Simulates wind flowing past the SkynovaX tower's floor plan (seen from above) and shows:
  1. an animation of the swirling wake (vortex shedding)  -> wind_tunnel_animation.gif
  2. a summary figure: wake snapshot, average wind-speed map, and how much wind
     each façade face gets compared with open wind     -> wind_tunnel_summary.png

Method: lattice-Boltzmann (D2Q9, BGK collision), a standard CFD method used in research
and industry. Honest limits: 2D (one horizontal slice), and the flow speed is scaled
down (Reynolds number ~ 150 here; real wind on a 143 m tower is ~10^8). Use it for
flow PATTERNS (wake, sheltered sides), not exact wind speeds.

Run:      python skynovax_wind_tunnel.py            (quick, ~3-8 min)
          python skynovax_wind_tunnel.py --big      (high resolution, ~20-60 min)
Needs:    pip install numpy matplotlib pillow
"""
import argparse
import time

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import PillowWriter
from matplotlib.patches import Polygon

p = argparse.ArgumentParser()
p.add_argument("--big", action="store_true", help="high resolution, long run")
p.add_argument("--angle", type=float, default=0.0, help="tower rotation relative to wind (degrees)")
args = p.parse_args()

# ------------------------------------------------------------------ setup
if args.big:
    NX, NY, D, STEPS, RE = 1200, 420, 70, 60000, 220
else:
    NX, NY, D, STEPS, RE = 520, 200, 34, 22000, 150
U0 = 0.06                       # inflow speed (lattice units, keeps the simulation accurate)
NU = U0 * D / RE                # viscosity from the Reynolds number
TAU = 3 * NU + 0.5              # relaxation time
FRAMES = 160                    # animation frames
AVG_FROM = int(STEPS * 0.45)    # start averaging after the wake has formed

# D2Q9 lattice: 9 directions
c = np.array([[0, 0], [1, 0], [0, 1], [-1, 0], [0, -1], [1, 1], [-1, 1], [-1, -1], [1, -1]])
w = np.array([4/9] + [1/9] * 4 + [1/36] * 4)
opp = np.array([0, 3, 4, 1, 2, 7, 8, 5, 6])

# Tower floor plan: a square (side D cells), optionally rotated
cx, cy = NX // 4, NY // 2
yy, xx = np.mgrid[0:NY, 0:NX]
a = np.radians(args.angle)
xr = (xx - cx) * np.cos(a) + (yy - cy) * np.sin(a)
yr = -(xx - cx) * np.sin(a) + (yy - cy) * np.cos(a)
solid = (np.abs(xr) <= D / 2) & (np.abs(yr) <= D / 2)
corners = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * D / 2
R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
corners_xy = corners @ R.T + [cx, cy]


def equilibrium(rho, ux, uy):
    cu = 3 * (c[:, 0, None, None] * ux + c[:, 1, None, None] * uy)
    usq = 1.5 * (ux**2 + uy**2)
    return rho * w[:, None, None] * (1 + cu + 0.5 * cu**2 - usq)


# start: uniform wind with a tiny nudge so the wake can start swinging
rho = np.ones((NY, NX))
ux = np.full((NY, NX), U0) * (1 + 1e-4 * np.sin(2 * np.pi * yy / NY))
uy = np.zeros((NY, NX))
f = equilibrium(rho, ux, uy)
inflow = equilibrium(np.ones((NY, 1)), np.full((NY, 1), U0), np.zeros((NY, 1)))[:, :, 0]

frames, sum_u, n_avg = [], np.zeros((NY, NX)), 0
frame_every = max(1, (STEPS - AVG_FROM) // FRAMES)
print(f"SkynovaX wind tunnel: grid {NX}x{NY}, tower {D} cells, Re={RE}, {STEPS:,} steps")
t0 = time.time()

# ------------------------------------------------------------------ main loop
for step in range(1, STEPS + 1):
    # outflow (right edge): copy from neighbour
    f[[3, 6, 7], :, -1] = f[[3, 6, 7], :, -2]
    rho = f.sum(axis=0)
    ux = (f * c[:, 0, None, None]).sum(axis=0) / rho
    uy = (f * c[:, 1, None, None]).sum(axis=0) / rho
    # inflow (left edge): steady wind
    ux[:, 0], uy[:, 0], rho[:, 0] = U0, 0.0, 1.0
    feq = equilibrium(rho, ux, uy)
    f[:, :, 0] = inflow
    # collision
    fout = f - (f - feq) / TAU
    # bounce-back on the tower walls
    fout[:, solid] = f[opp][:, solid]
    # streaming
    for i in range(9):
        f[i] = np.roll(np.roll(fout[i], c[i, 0], axis=1), c[i, 1], axis=0)

    if step >= AVG_FROM:
        speed = np.hypot(ux, uy)
        sum_u += speed; n_avg += 1
        if (step - AVG_FROM) % frame_every == 0 and len(frames) < FRAMES:
            vort = (np.roll(uy, -1, axis=1) - np.roll(uy, 1, axis=1)) \
                 - (np.roll(ux, -1, axis=0) - np.roll(ux, 1, axis=0))
            vort[solid] = np.nan
            frames.append(vort.astype(np.float32))
    if step % max(1, STEPS // 20) == 0:
        el = time.time() - t0
        print(f"  {step / STEPS:5.0%}  step {step:,}  elapsed {el:5.0f} s  "
              f"remaining ~{el / step * (STEPS - step):5.0f} s")
    if not np.isfinite(ux).all():
        raise SystemExit("Simulation became unstable. Try without --big.")

mean_speed = sum_u / max(n_avg, 1) / U0       # 1.0 = open wind
mean_speed[solid] = np.nan
print(f"Done in {time.time() - t0:.0f} s. Making outputs...")

# ------------------------------------------------------------------ façade wind exposure
def face_band(p1, p2, depth=3, n=60):
    """Average wind speed in a thin band just outside one face of the tower."""
    t = np.linspace(0.05, 0.95, n)
    pts = p1 + (p2 - p1) * t[:, None]
    edge = (p2 - p1) / np.linalg.norm(p2 - p1)
    normal = np.array([edge[1], -edge[0]])            # outward for counter-clockwise corners
    vals = []
    for d in range(2, 2 + depth):
        q = np.round(pts + normal * d).astype(int)
        ok = (q[:, 0] >= 0) & (q[:, 0] < NX) & (q[:, 1] >= 0) & (q[:, 1] < NY)
        vals.append(mean_speed[q[ok, 1], q[ok, 0]])
    return np.nanmean(np.concatenate(vals))

names = ["Side (bottom)", "Leeward face (back)", "Side (top)", "Windward face (front)"] \
    if abs(args.angle) < 1 else [f"Face {k + 1}" for k in range(4)]
exposure = {names[k]: face_band(corners_xy[k], corners_xy[(k + 1) % 4]) for k in range(4)}
order = ["Windward face (front)", "Side (top)", "Side (bottom)", "Leeward face (back)"] \
    if abs(args.angle) < 1 else names

# ------------------------------------------------------------------ animation
lim = np.nanpercentile(np.abs(np.stack(frames)), 99)
fig, ax = plt.subplots(figsize=(10, 10 * NY / NX + 0.6), dpi=90)
im = ax.imshow(frames[0], cmap="RdBu_r", vmin=-lim, vmax=lim, origin="lower", interpolation="bilinear")
ax.add_patch(Polygon(corners_xy, closed=True, color="#202020"))
ax.set_axis_off()
ax.set_title("SkynovaX virtual wind tunnel · wind → · swirl in the wake (2D lattice-Boltzmann CFD)",
             fontsize=10, loc="left")
writer = PillowWriter(fps=20)
with writer.saving(fig, "wind_tunnel_animation.gif", dpi=90):
    for fr in frames:
        im.set_data(fr); writer.grab_frame()
plt.close(fig)

# ------------------------------------------------------------------ summary figure
fig = plt.figure(figsize=(14, 8.4))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1], width_ratios=[1.6, 1])
ax1 = fig.add_subplot(gs[0, 0]); ax2 = fig.add_subplot(gs[1, 0]); ax3 = fig.add_subplot(gs[:, 1])

ax1.imshow(frames[-1], cmap="RdBu_r", vmin=-lim, vmax=lim, origin="lower", interpolation="bilinear")
ax1.add_patch(Polygon(corners_xy, closed=True, color="#202020"))
ax1.set_title("Snapshot: swirling wake behind the tower (red/blue = spin direction)", loc="left", fontsize=10)
ax1.set_axis_off()

im2 = ax2.imshow(mean_speed, cmap="viridis", vmin=0, vmax=1.4, origin="lower", interpolation="bilinear")
ax2.add_patch(Polygon(corners_xy, closed=True, color="#202020"))
ax2.contour(mean_speed, levels=[0.5], colors="white", linewidths=0.8)
ax2.set_title("Average wind speed (1.0 = open wind) · white line = half-speed sheltered zone", loc="left", fontsize=10)
ax2.set_axis_off()
fig.colorbar(im2, ax=ax2, fraction=0.025, pad=0.01)

vals = [exposure[k] for k in order]
ax3.barh(order[::-1], vals[::-1], color="#257de0", height=.55)
for i, v in enumerate(vals[::-1]):
    ax3.text(v + 0.02, i, f"{v:.2f}", va="center")
ax3.axvline(1, color="#666666", ls="--", lw=1); ax3.text(1.01, 3.35, "open wind", fontsize=9, color="#666666")
ax3.set_xlim(0, max(1.5, max(vals) + 0.2))
ax3.set_title("Wind next to each façade face\n(average, relative to open wind)", loc="left", fontsize=11)
ax3.spines[["top", "right"]].set_visible(False)

fig.suptitle(f"SkynovaX · 2D virtual wind tunnel · Re ≈ {RE} (scaled) · qualitative flow patterns, not exact speeds",
             x=0.01, ha="left", fontsize=12)
fig.tight_layout()
fig.savefig("wind_tunnel_summary.png", dpi=130)
print("\nWind next to each face (1.0 = open wind):")
for k in order:
    print(f"  {k:26s} {exposure[k]:.2f}")
print("\nSaved: wind_tunnel_animation.gif and wind_tunnel_summary.png")
