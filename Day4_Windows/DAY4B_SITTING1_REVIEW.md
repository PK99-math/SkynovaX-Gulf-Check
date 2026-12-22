# Day 4B sitting 1 - self-review (12 Dec 2026, 20:15; written by Claude for Pratham to check)

Every number below is copied from the file named next to it (all in Day4_Windows/results/ unless stated).
All energy numbers are MODELLED (EnergyPlus 26.2.0), not measured.

## 1. What was run
- 600 EnergyPlus runs = 150 sampled office towers x 4 (day4b_runs.csv). 600 of 600 finished without error.
  One run (d4b_s0103_bahrain_ssp126_2050_base) failed once at the csv-conversion step after a successful simulation;
  re-run OK (NOTES_LOG.md). One Ctrl+Z pause, resumed, no run lost (NOTES_LOG.md).
- Error files (day4b_errfile_check.csv): 600 completed, 0 severe errors other than 3 runs (0.5 %) with 'warm-up did not
  converge after 25 days' (buildings 112 Dubai and 138 Kuwait, 103-109 m plates). Proposed check: re-run those 3 with a
  50-day warm-up and compare (not done yet).
- Analysis: analyse_day4b.py, written and copied before any result (file time 16:54; results written 20:02), run once
  (2,826 s). One bug stopped it at its safety check before any number was computed (missing 'fwg_present' rows in
  day4b_weather_physics.csv); fixed, 54 existing rows checked identical, 6 rows added (NOTES_LOG.md).

## 2. Checks I did on the data before trusting it
- All 300 Latin Hypercube pairs recomputed from the raw runs: saving, the SHGC EnergyPlus actually used, plate size and
  city all match the pair table: 0 mismatches.
- Every run kept its sizing at 1.15 (no building needed the 90.1 App. G ladder) (day4b_runs.csv, cool_sizing).

## 3. What the EnergyPlus pairs show (no learning model) - day4b_saving_summary.csv
- 150 random towers, random but physically possible window changes: saving 0.01-11.5 % of electricity
  (P5 0.81, median 3.84, P95 9.52), today median 3.46 %, future climate median 4.45 %.
  These are NOT real products: real-product savings stay those of Day 4A.
- Model energy use of the sampled towers: median 160 kWh/m2/yr (P5 127, P95 209) - below the measured Gulf offices
  (232-410, inputs/benchmarks_measured.csv). Same gap as Day 4A (gap 3 in the plan).

## 4. Pre-registered checks (DAY4_PLAN.md 8.4, RUN_PLAN_4B.md) - day4b_checks.csv, day4b_models.csv
Adoption steps as coded before results: for each model type keep hybrid only if >= 10 % better leave-one-city-out
(LOCO); best type by cross-validated error; if it breaks a physics rule -> constrained gradient boosting (U2 text: 'gradient
boosting with monotonic constraints as the fix'); if that is not >= 30 % better than linear -> linear.
- Most accurate model: Gaussian process, CV error 0.403 points (worst repeat 0.433), R2 0.951, LOCO 0.507. It breaks
  physics rules in 133 test steps (R1 24, R2 109; 8.0 % / 12.5 % of test buildings).
- Constrained gradient boosting: 0.929 points, R2 0.774 -> only 13 % better than linear (1.068) -> LINEAR ADOPTED.

| Rule | Value | Must reach | Result |
|---|---|---|---|
| Accuracy R2 (adopted = linear) | 0.712 (95 % 0.637-0.770) | >= 0.95 | FAIL |
| Accuracy mean error | 1.068 points (95 % 0.940-1.200) | <= 0.3 | FAIL |
| Leave-one-city-out | 1.053 points | <= 0.5 | FAIL |
| Beats linear | 1.00 (it is linear) | <= 0.70 | FAIL |
| Physics rules, adopted | 0 steps | 0 | PASS |
| 90 % interval coverage | 91.0 % (half-width 2.33 points) | 85-95 % | PASS |
| Learning curve falls | 0.706 | <= 0.75 | PASS |
| Learning curve flattens | 0.961 | >= 0.90 | PASS |

The result on the main rule does NOT depend on the order of the adoption steps: no model of any type reaches 0.3 points
(best: Gaussian process 0.403; best that obeys physics: hybrid neural net 0.692) (day4b_models.csv).
The passing coverage is honest but not useful in practice: a +/- 2.33-point range on a saving of about 4 % is too wide.
Learning curve (linear): 1.513 -> 1.210 -> 1.112 -> 1.068 points at 30/60/90/120 buildings (day4b_learning_curve.csv).
Other outputs, linear, no rule: unmet hours R2 0.846; summer-afternoon demand cut R2 0.819; daylight at 3 m R2 0.317;
glare R2 0.814 (day4b_other_targets.csv). Day 4A pairs held out: 0.804 points, R2 0.574 (day4b_adopted_intervals.csv).
Day 3 check set (out of domain, context only): 1.75 points, R2 -0.43 (DAY4B_MODELS.md).

## 5. What it means (plain)
- Under the rules fixed in advance, no learning model is good enough yet. Pre-registered next step: active learning
  (more runs where the model is unsure); if still failing -> no learning-model number is used, and the decision guide is
  built from the EnergyPlus runs directly.
- The main report answer (claims fail; film saves ~2.6-3.2 % in typical existing towers; real value = heat safety) comes
  from EnergyPlus and is not affected.

## 6. Limits
- All energy numbers modelled. The sampled towers use less energy than measured Gulf offices (gap 3).
- The adoption steps were coded before results but the analysis script was NOT in the pre-registration git commit
  (6fb938b); its file time (16:54) is the evidence. To be committed now with that stated.
- 3 runs with a warm-up message (0.5 %) not yet re-checked.
