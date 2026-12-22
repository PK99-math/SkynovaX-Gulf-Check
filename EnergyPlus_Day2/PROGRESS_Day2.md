# SkynovaX – Day 2 progress

**All numbers are MODELLED (EnergyPlus 26.2.0), not measured.**

## Done
1. Whole-tower model (`scripts/build_tower_model.py`, `scripts/run_tower.py`): ground floor, 48 typical floors
   (zone multiplier), top floor with roof, lifts, one chiller plant. Same checked inputs and fixes as Day 1.
2. Four baseline towers (`results/towers_baseline.csv`):

| Tower | Era | Electricity | EUI (kWh/m²·yr) | Unmet h |
|---|---|---|---|---|
| SkynovaX (142.9 m square, 50 floors) | new code | 138.7 GWh/yr | 136 | 125 |
| SkynovaX | typical existing | 190.3 GWh/yr | 187 | 142 |
| Slender glass tower (40 m square, 50 floors, 60% glass) | new code | 12.9 GWh/yr | 161 | 151 |
| Slender glass tower | typical existing | 19.2 GWh/yr | 240 | 159 |

   Sanity check: the "existing slender glass tower" (240) falls inside the measured Kuwait office range (234–632).
   All cases are under the 300 unmet-hour limit.
   Doc 00 assumed 167 GWh/yr for the SkynovaX tower (house benchmark × floor area); the model gives 139 (new) to 190 (existing).

3. PREVIEW of the coating on opaque walls only (`results/preview_coating_walls.csv`), absorptance 0.70 → 0.30:

| Tower | Era | Saved | % of electricity | % of cooling | kWh per m² façade |
|---|---|---|---|---|---|
| SkynovaX | new | 0.43 GWh/yr | 0.31 % | 0.59 % | 4.3 |
| SkynovaX | existing | 0.71 GWh/yr | 0.38 % | 0.71 % | 7.1 |
| Slender glass | new | 0.05 GWh/yr | 0.36 % | 0.67 % | 1.7 |
| Slender glass | existing | 0.05 GWh/yr | 0.25 % | 0.56 % | 1.7 |

   Doc 00 (B4) claimed 20–30 % of cooling = 20–30 GWh/yr = 201–301 kWh per m² façade.
   **On opaque walls, the coating gives roughly 40–70× less than claimed.** Windows, roof and PCM are still to be tested (Day 2 proper).

## Still to do (Day 2) – as written on Day 1 evening; all done in Parts A-D below
- Coating on the roof; the window-coating question (vs. code glass SHGC 0.22).
- PCM (Rubitherm RT25HC) with the finite-difference solver at 20 timesteps/hour, incl. whether it can refreeze.
- Summer peak electricity and indoor temperature during a power cut.
- Residential tower type (DOE high-rise apartment prototype) – not built yet.
- Uncertainty ranges for each result.


---
## Part A – official baseline towers (2 Dec 2026, run on Pratham's laptop, `results/partA_baselines.csv`)
Settings: 20 timesteps/hour, furniture thermal mass (DOE/PNNL prototypes), residential tower added.
Reproducibility: Day 2 tower scripts gave identical numbers on Pratham's laptop and Claude's machine (152 numbers, 0 differences).
**These supersede the Day-1-evening preview numbers above.**

| Tower | Electricity/yr | kWh/m2 | Peak W/m2 | Unmet h |
|---|---|---|---|---|
| SkynovaX, new code | 138.9 GWh | 136 | 59 | 39 |
| SkynovaX, existing | 193.8 GWh | 190 | 101 | 41 |
| Slender glass, new | 12.9 GWh | 161 | 61 | 46 |
| Slender glass, existing | 19.3 GWh | 241 | 98 | 59 |
| Residential, new | 5.4 GWh | 104 | 28 | 146 |
| Residential, existing | 6.6 GWh | 127 | 38 | 137 |

Numerical checks (SkynovaX new): timestep 6 vs 20 -> 138.02 vs 138.86 GWh (0.6%); CTF vs CondFD (PCM solver) -> identical (138.86).

Where the room heat comes from (share of yearly sensible heat removed by the AC):

| Tower | Walls+roof | Windows | Air leaks | Inside (people, lights, plugs) |
|---|---|---|---|---|
| SkynovaX | 4% | 12-14% | 1-2% | 80-83% |
| Slender glass | 3-4% | 41-45% | 3-5% | 47-52% |
| Residential | 7% | 31-40% | 7-11% | 42-55% |

Conclusion for Part B: an opaque-wall coating can only act on 3-7% of the heat in any tower type; windows (12-45%) and the PCM are the main tests.

---
## Part B – each SkynovaX layer on the 6 baseline towers (DONE, 2 Dec 2026, Pratham's laptop, 57 runs, 0 errors)
One change at a time vs the Part A baseline. Values and sources: `inputs/inputs_and_sources_day2.csv` (rows "Part B").
Full tables: `results/partB_summary.md`; figures `results/figures/partB_fig1_savings.png`, `partB_fig2_pcm_cycling.png`.
Reproducibility: `residential_new__pcm_outer` = 5.364939 GWh on the laptop and on Claude's machine (identical).

Electricity saved, range over the 6 towers (`results/partD_layer_ranking.csv`):

| Layer | % of electricity | % of cooling |
|---|---|---|
| Coating on walls, new (absorptance 0.30) | 0.36 to 1.26 | 0.72 to 1.97 |
| Coating on walls, aged 3 years (0.47) | 0.22 to 0.75 | 0.43 to 1.17 |
| Coating on roof, new | 0.02 to 0.07 | 0.03 to 0.17 |
| Window film (SHGC x0.75) | 0.90 to 4.58 | 1.55 to 6.02 |
| PCM outside insulation (doc 03 design) | -0.15 to 0.03 | -0.07 to 0.05 |
| PCM on the room side | -0.01 to 0.19 | -0.06 to 0.16 |
| Full stack (coating + film + PCM) | 1.48 to 4.98 | 2.66 to 7.87 |

PCM recharge (SkynovaX tower, PCM outside insulation): June-September the PCM is melted 100 % of days; May-Oct full
melt+refreeze on 1 % of wall-days. Bahrain May-Oct: 0 of 184 nights reach 22 C (mean night minimum 28.4-33.4 C).
Checks: PCM node positions verified in all 18 PCM cases; finer wall grid changes July energy by 0.15 %.

## Part C – hottest-day peak and 8-hour power cut (DONE, 48 runs, 0 errors)
Hottest workday in the weather file: 16 July (max 43.0 C). Power cut 12:00-20:00, AC/fans/lights/plugs/lifts off, people inside.
Full tables: `results/partC_summary.md`, `partC_heat_index_range.csv`; figure `results/figures/partC_fig1_powercut.png`.
- Afternoon peak on 16 July, SkynovaX tower: PCM alone -0.057 to +0.015 MW (doc 00 D3 claims 3.33-5.56 MW); full stack 0.19-0.42 MW.
- Power cut, hottest room on a typical floor after the cut, no SkynovaX: up to 32.8-35.9 C (SkynovaX tower), 36.4-41.2 C
  (slender glass), 31.5-34.5 C (residential).
- Full SkynovaX stack: 0.7-2.2 C cooler after 8 h, almost all from the window film; PCM -0.1 to +0.1 C; wall coating -0.1 to -0.3 C.
- Heat index is very uncertain (depends on room humidity): with EnergyPlus default moisture it reaches Danger/Extreme danger;
  with 10x moisture buffering it is Caution to Danger. Temperature is the robust result.

## Part D – verdict (`results/partD_verdict.md`, `partD_verdict.csv`, made by `scripts/make_day2_verdict.py`)
| Claim | Model | Verdict |
|---|---|---|
| Coating cuts cooling 20-30 % | 2.6-3.4 % (walls+roof+film, SkynovaX tower) | FAILS |
| Coating saves 20.1-30.1 GWh/yr | 2.0-4.2 GWh/yr | FAILS (about 1/5) |
| Black-wall comparison, 201-301 kWh/m2 | 11.2 kWh/m2 | FAILS (6 %) |
| PCM cuts afternoon peak 3.33-5.56 MW | no cut | FAILS |
| PCM melts by day, refreezes at night | 1 % of summer wall-days | FAILS |
| Night purge refreezes the PCM | 0 of 184 summer nights cool enough | FAILS in summer |
| Total 21.1-32.0 GWh/yr | 2.1-3.9 GWh/yr | FAILS (about 1/5) |
| PCM keeps rooms cooler in a power cut | -0.1 to +0.1 C | FAILS |
| (tested) Full stack makes a power cut safer | 0.7-2.2 C cooler | PARTLY |

## Senior-engineer self-review (Day 2)
What is solid:
- Every claim tested fails by 5-20x (corrected 13 Dec 2026: exact figures in partD_verdict.md give 6-21 % of each claim's
  low end = about 5-17x), and even the doc's own most generous comparison (black wall) fails. The gap is far larger
  than any input uncertainty, so the verdicts will not flip on Day 3 (Day 3 will put numbers on this).
- Reproduced on two machines; timestep, solver and PCM-grid checks passed; PCM node mapping verified.
- The physics is clear: walls carry only 3-7 % of the heat (Part A), so a wall coating cannot save 20-30 %; RT25HC melts at
  22-26 C but Bahrain summer nights stay at 28-33 C, so it never refreezes.
What could bias the numbers (stated in the limits):
- HVAC is re-sized for each case (new-building view). A retrofit keeps old equipment and would save somewhat less.
- Residential window-film / full-stack cases: smaller fan-coils raise unmet hours to 232-237 h (still under 300).
- The yearly maximum demand in office towers is the 5 am AC start-up; the afternoon peak is used instead.
- Heat index depends strongly on the moisture assumption; it is given as a range.
- One typical weather year; the hottest TMY day is not an extreme heatwave (future weather on Day 4).
- Not tested in EnergyPlus: fog/dew mesh (done separately), MOF carbon capture, CO2 storage, graphene control layer.
Leads for Days 3-4 (to TEST, not claims):
- Windows matter most: film/glass upgrades give the largest saving, peak cut and power-cut benefit.
- A PCM with a higher melting point (outside the insulation it sees 30-55 C in summer) might cycle; the optimizer should search it.
