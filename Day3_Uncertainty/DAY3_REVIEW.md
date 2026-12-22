# Day 3 – uncertainty and sensitivity: senior-engineer self-review (3 Dec 2026)

Full tables: `results/day3_summary.md`. Figures: `results/figures/day3_fig1-3`. Inputs and ranges with sources:
`inputs/day3_parameters.csv`. Fixed Latin Hypercube samples (SALib, seed 20261203): `inputs/day3_samples_*.csv`.
Scripts: `make_samples.py` -> `run_day3.py` (449 EnergyPlus runs) -> `analyse_day3.py`.

## What was run
- A: 200 possible buildings (120 SkynovaX-type, 50 slender glass, 30 residential), each with and without SkynovaX
  (coating walls + roof + window film; 16 uncertain inputs varied together). 400 runs, 6 time steps per hour.
- B: 10 of them again at 20 time steps per hour. C: PCM melting point moved up 0-12 C (outside / room side).
- D: 6 Day-2 towers, SkynovaX added as a retrofit (old air flows and chiller kept) vs re-sized.
- 449 runs on Pratham's laptop, 0 errors.

## Checks
- Reproducibility: all 9 result CSVs produced on Pratham's laptop and on Claude's machine are byte-for-byte identical
  (different numpy versions: 1.26 and 2.5).
- The no-PCM reference of study C gives 138.8629 GWh, exactly the Day 2 Part A CondFD check of the same tower.
- Time step: 6 vs 20 steps per hour changes the saving by -0.064 percentage points on average (range -0.167 to +0.015);
  6 steps slightly UNDER-states the saving. Baseline energy is 0.4-3.1 % lower at 6 steps; it cancels in the paired saving.
- Sensitivity: a linear model explains 95-100 % of the spread (R2), so the variance shares (SRC squared) are valid.
  Borgonovo delta was also computed; its noise floor (the delta of inputs that cannot matter) is 0.12 (SkynovaX tower),
  0.24 (slender) and 0.34 (residential), so delta is only usable for the 120-sample tower and agrees there.
- Bootstrap 90 % confidence intervals are given for every median.

## Results that are solid
- No sampled building meets any doc 00 claim (0 of 120): best case 4.33 GWh/yr vs 20.1 claimed; best cooling cut 4.55 % vs 20 %.
- SkynovaX tower: 0.9 / 1.6 / 2.6 % of electricity (P5 / P50 / P95) = 1.3 / 2.3 / 3.8 GWh/yr.
  Slender glass: 2.3 / 4.4 / 7.4 %. Residential: 2.3 / 3.6 / 6.8 %.
- What decides the saving: the window film strength (34 %), the original glass SHGC (19 %) and the glass share (8 %).
  The wall and roof coating values explain less than 2 % each.
- What decides the tower's energy: plug loads (45 %), lighting (38 %) and chiller efficiency (20 %), not the facade.
- PCM: moving the melting point up does not rescue it. Best case +0.22 % (room side, 25-29 C). Outside the insulation a
  34-38 C PCM cycles on 48 % of summer days but saves nothing, because the insulation separates it from the rooms.

## Results with caveats
- Retrofit: the slender glass tower keeps only 42-55 % of its saving if the old AC stays; the SkynovaX tower ~90 %,
  residential ~100 %. Day 2 Part B savings for glass towers therefore apply to NEW designs, not retrofits.
- Residential: 11 of 30 samples exceed 300 unmet cooling hours (fan-coils slightly small at the humid peak, known since
  Day 2). Saving with them 3.6 % median, without them 4.2 %: both are reported; the conclusion does not change.
- One of 240 SkynovaX-tower runs has no hourly meter file, so the afternoon-demand result uses 119 buildings.

## PCM thickness check (added 3 Dec, 23:28; closes a gap in the Day 3 plan)
`scripts/run_pcm_thickness.py` -> `results/day3_pcm_thickness.csv` (5 extra CondFD runs, 0 errors).
- Doubling the PCM from 10 to 20 mm (doc 03 range) does not change the verdict: best case is room-side PCM melting at
  25-29 C, saving 0.22 % (10 mm) -> 0.28 % (20 mm) of electricity. Outside the insulation: 0.01 % at either thickness,
  still melted on 82-97 % of summer wall-days.
- Numerical check: a finer wall grid (2 nodes in the PCM instead of 1) gives 0.289 % vs 0.282 % (difference 0.007 points).

## Honest comparison with what was planned for Day 3
- The plan said "thousands of runs"; 449 + 5 were run. A full-year tower run takes ~3 min even at 6 steps/hour, so
  thousands would have needed 12+ hours. 449 runs give stable ranges (bootstrap intervals above) but not thousands.
- SALib was used for the Latin Hypercube samples and for two sensitivity measures (Borgonovo delta, RBD-FAST). At these
  sample sizes those measures are noisy, so the headline ranking uses variance shares from regression (R2 0.95-1.00);
  the SALib measures are cross-checks. Full Sobol indices are planned on the AI surrogate (Day 4).
- PCM thickness was planned but first missed; closed by the check above.

## Limits
- Modelled, not measured. One typical weather year (Bahrain TMYx 2011-2025). Other Gulf cities and future climate: Day 4.
- Input ranges are partly assumptions; uniform distributions. Sample sizes are moderate (30-120 per tower).
- Full variance-based (Sobol) indices will be computed on the AI surrogate on Day 4.

## What this means for the design
- SkynovaX's real value is a high-performance WINDOW layer (selective film / better glass), worth roughly 1-8 % of a Gulf
  tower's electricity depending on how much glass it has. Wall coatings and PCM add very little.
- Day 4 should optimise the window layer (film strength vs daylight) and test it in 6 Gulf cities and future climates.
