# Day 4B run plan - sitting 1 (written 12 Dec 2026 before any 4B run; full plan DAY4_PLAN.md section 8)

## What runs
- 150 buildings from a Latin Hypercube sample (SALib 1.5.1, seed 20261212), inputs and sources in
  inputs/day4b_parameters.csv. Each building = existing office tower (Day 2/4A 'existing' settings) with sampled
  floor plate (30-145 m), glass share, old glass (U, SHGC, VT), new glass/film (U, SHGC, VT within the physical limit
  light-to-solar-gain <= 2.5 and VT <= 0.80), loads, setpoint, chiller COP, leakage, insulation, wall and roof colour,
  city (25 per city) and air system (75 electric reheat, 75 cooling-only).
- 4 EnergyPlus 26.2.0 runs per building (Day 4A run engine, timestep 6/h, daylight sensors on, no dimming):
  base today (AC sized for it; ASHRAE 90.1 App. G ladder if > 300 unmet hours), new today, base future, new future
  (future runs keep today's AC). One future file per building (8 FWG files, ~19 buildings each).
- 600 runs -> 300 pairs. Estimated 2.5-3.5 h on 12 cores (Day 4A annual runs took ~150-250 s each at 12 in parallel).
- Tested before release on Claude's machine (same EnergyPlus 26.2.0 Linux build): 2 extreme buildings (145 m plate,
  75 % glass, SHGC 0.72 -> 0.14, LSG 2.5; and a 30 m plate), 8 runs, 0 errors. One run had the
  EnergyPlus message 'warm-up did not converge after 25 days' for the ground-floor core of the 145 m plate
  (cooling-load check 0.052 vs 0.04); counted for every run by check_day4b_errfiles.py.

## Files written
- inputs/day4b_samples.csv, inputs/day4b_samples_buildings.csv (made by make_day4b_samples.py)
- results/day4b_weather_physics.csv (day4b_weather_physics.py: sun on facades + degree-hours, for the hybrid model U1)
- results/day4b_runs.csv (run_day4b.py; resumable)
- results/day4b_errfile_check.csv (check_day4b_errfiles.py)
- raw runs: WSL ~/SkynovaX_runs/d4b_* (~1.7 MB each, ~1 GB total; not backed up)

## Decisions on how the pre-registered rules are measured (fixed 12 Dec 2026, 15:30, before any 4B result; agreed by Pratham)
- Split: NO single held-out set. Repeated grouped cross-validation: the 150 buildings are split into 5 groups of 30,
  each group held out once while the model learns from the other 120 (+ all Day 4A pairs); repeated 3 times with
  different random splits (seeds 20261212, +1, +2). So every building is tested 3 times, and every pass/fail number
  rests on all 300 held-out pairs, not on 30. A building's today + future pairs always stay together.
- Pass/fail uses the mean over the 3 repeats. Also reported: the lowest and highest repeat, and a 95 % bootstrap
  interval (1,000 resamples of whole buildings) for the mean error and R2.
- Calibration of the 90 % prediction intervals is done INSIDE the training part of each split (nested: the 120 training
  buildings are split again 5 ways); the held-out 30 are never used to set the interval width.
- Leave-one-city-out: 6 runs, each city held out once (25 buildings, 50 pairs); mean error over the 6 cities.
- Pass/fail judged on held-out Day 4B Latin Hypercube buildings only. Day 4A pairs are always in training; their own
  held-out score is reported apart, for the adopted model.
- Day 3 pairs = check set only, never training. They are out of domain (new self-sized towers, dimming on, coatings in
  the stack), so they are reported as context, not pass/fail.
- Learning curve: 'falls' = error with all training buildings at least 25 % lower than with 25 % of them
  (MAE_100 <= 0.75 x MAE_25); 'flattens' = the last step (75 % -> 100 %) improves the error by less than 10 %.
- Physics-rule test: a step 'breaks' a rule only if the prediction moves the wrong way by more than 0.01 points.
- Search (U4): every one of 3,000 window designs per case is evaluated on the model (stated change from 'Bayesian-style
  search': the model is cheap, so checking all designs is exact). Designs flagged by the out-of-range detector (U6)
  can NOT be chosen for the guide or for confirmation.
- Model settings fixed in analyse_day4b.py before results; no tuning on test data.

## Settings added 12 Dec 2026, 16:55 (still before any 4B result; training runs in progress, no analysis run)
- Model settings in analyse_day4b.py fixed: gradient boosting 800 trees / learning rate 0.04 / 15 leaves; neural net
  ensemble of 5 (64-64); Gaussian process with Matern 2.5 kernel, one optimiser start (no restarts, to keep run time
  about 20-30 min); ridge line with built-in alpha choice. No setting is changed after results are seen.
- Monotonic constraints (physics) for the constrained model: saving falls with new SHGC, rises with old SHGC;
  unmet hours rise with new SHGC; daylight and glare rise with new VT.
- Active learning: 3 rounds x 12 buildings (48 runs each) chosen from 4,000 candidates (seed 20261213) where 10
  bootstrap copies of the adopted model disagree most; a pick removes its 5 % nearest neighbours (no near-copies).
- Sobol: Saltelli scheme, N = 512 (11,264 model evaluations), 5 bootstrap copies of the model for model error bars,
  plus SALib's own 95 % intervals. SHAP: permutation SHAP on the same 20 inputs, 50 background buildings,
  100 explained buildings, 5 permutations each (cost limit). Agreement = Spearman rank of Sobol total index vs mean |SHAP|.
- Out-of-range detector: flag if mean distance to the 5 nearest training pairs OR spread of 5 bootstrap models is
  above the 95th percentile seen on ordinary held-out buildings. Flagged designs cannot be chosen.
- Search: 12 cases (SkynovaX tower and slender glass tower, existing-tower loads as Day 4A, double tinted glass,
  electric reheat, 6 cities); 1,536 film designs + 1,536 new-glass designs per case; picks = best predicted saving with
  daylight at 3 m >= 50 % of work hours (the Day 4A 'too dark' rule), one film and one new glass per case.
- Confirmation: 24 designs re-run today + the 6 SkynovaX-tower film designs in 2080s SSP5-8.5 = 48 EnergyPlus runs.
- Testing: both analysis scripts were run end to end on Claude's machine with stand-in data (Day 4A pairs only) to
  catch errors; those test numbers are not results and are not saved in the project.

## Change agreed 12 Dec 2026, 20:15 - AFTER sitting 1 results, BEFORE any active-learning result
- Sitting 1 adopted the straight-line model (DAY4B_SITTING1_REVIEW.md). The written plan placed active-learning runs
  where bootstrap copies of the ADOPTED model disagree; a straight line cannot show where the learning is weak.
- Change (Pratham chose option B): active-learning runs go where the Gaussian process (most accurate model in sitting 1,
  CV error 0.403 points) is least sure, using its own predictive standard deviation (mean of today + future climate).
  Same pool (4,000, seed 20261213), same 12 buildings x 3 rounds, same 5 %-nearest-neighbour rule against near-copies.
- Unchanged: every pass/fail rule, the split, the adoption steps, all model settings, the search and confirmation design.
- Reason recorded so a reader can judge it: the change only decides WHERE extra EnergyPlus runs go; it cannot change how
  any model is judged.
