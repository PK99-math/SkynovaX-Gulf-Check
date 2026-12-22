# Day 4B sitting 2 - self-review and Day 4B verdict (13 Dec 2026, 14:45; written by Claude for Pratham to check)

Every number is copied from the file named next to it (Day4_Windows/results/ unless stated). All energy numbers are
MODELLED (EnergyPlus 26.2.0), not measured. "Model" below = the learning model trained on our EnergyPlus runs.

## 1. What ran (day4b_sitting2_STATUS.txt), 20:23-22:12 on 12 Dec
- Active learning 3 rounds x 12 buildings, guided by Gaussian-process uncertainty (option B, RUN_PLAN_4B.md): 144 runs,
  0 errors, no sizing increase needed (d4bal1-3_runs.csv). Latin Hypercube pairs 300 -> 372.
- Models re-checked on all data (53 min), explanations, detector, search, 48 confirmation runs (0 errors, d4bconf_runs.csv).
- Spot check: one confirmation saving recomputed from the raw runs (SkynovaX tower, Bahrain, film, today) = 4.093 %,
  same as day4b_confirmation.csv.

## 2. Pre-registered checks after active learning (day4b_checks.csv)
| Rule | Value | Must reach | Result |
|---|---|---|---|
| Accuracy R2 (adopted = straight line) | 0.762 (95 % 0.710-0.804) | >= 0.95 | FAIL |
| Accuracy mean error | 1.011 points (95 % 0.899-1.122) | <= 0.3 | FAIL |
| Leave-one-city-out | 1.022 points | <= 0.5 | FAIL |
| Beats linear | 1.00 | <= 0.70 | FAIL |
| Physics rules, adopted | 0 steps | 0 | PASS |
| 90 % interval coverage | 91.0 % (half-width 2.24 points) | 85-95 % | PASS (too wide to be useful) |
| Learning curve falls | 0.736 | <= 0.75 | PASS |
| Learning curve flattens | 0.941 | >= 0.90 | PASS |
| Sobol vs SHAP agreement (U5) | Spearman 0.94 | >= 0.8 | PASS (but see section 4) |
| Out-of-range detector (U6) | flags 26 % of worst left-out-city cases | >= 80 % | FAIL (reported as weak) |
| Confirmation (U4) | 21 of 30 designs (70 %) inside the 90 % interval | >= 85 % | FAIL |

All models after active learning (day4b_models.csv): Gaussian process 0.409 points, R2 0.957, leave-one-city-out 0.579,
breaks physics in 95 test steps (was 0.403 / 0.951 / 0.507 / 133 in sitting 1 - note the new test set includes the 36
hardest buildings, chosen on purpose, so the two are not like-for-like). Hybrid neural net 0.636, R2 0.899, 1 broken
step (was 0.692). No model of any type reaches 0.3 points. Adoption steps gave the straight line again.

## 3. The search and confirmation show WHY a failed model must not be used
- The search (on the adopted straight-line model) picked the same extreme design in every case: SHGC 0.10-0.105, light
  transmittance 0.056 - a near-opaque mirror (day4b_search_picks.csv). The model said daylight at 3 m would be 61-74 % of
  work hours (rule >= 50 %).
- EnergyPlus says 15.9-30.7 % (day4b_confirmation.csv): every chosen design is TOO DARK by the Day 4A rule.
- Savings: SkynovaX tower 18 of 18 inside the interval; slender glass tower 3 of 12. Worst: Riyadh slender tower, film:
  model 5.51 %, EnergyPlus 0.59 %. (Likely cause, not proven: in the slender tower with electric reheat, cutting solar
  heat makes the reheat work harder - the Day 4A effect - which a straight line cannot capture.)
- The out-of-range detector flagged 0 of 36,864 candidate designs (day4b_search_flagged.csv), so it did not stop this.
- Lesson for the report: a search on an inaccurate model goes to the extremes where the model is most wrong. These 24
  designs are NOT recommendations.

## 4. Explanations (Sobol / SHAP) - not used as results
They were computed on the adopted straight line (R2 0.76); for a straight line the two methods are expected to agree, so
the 0.94 says little. Ranking (day4b_sobol_shap.csv): new SHGC share 0.59 of the variance, air system 0.09, floor plate
0.09, new U 0.07, old SHGC 0.06, city 0.05; everything else <= 0.02. It agrees with Day 3 (windows decide the saving),
but under the pre-registered rule no learning-model number is used.

## 5. Day 4B VERDICT (pre-registered outcome)
- The learning model failed accuracy after active learning -> NO learning-model number is used in the report or the
  decision guide (DAY4_PLAN.md 8.4).
- What Day 4B DOES give, straight from EnergyPlus: across 150 sampled towers, a physically possible window change saves
  0.01-11.5 % of electricity (median 3.84 %; day4b_saving_summary.csv, computed before active learning). The decision guide
  is built from EnergyPlus runs directly (Day 4A real products, 2 towers x 6 cities, both air systems) with that spread
  as the "other towers" range.
- Reportable findings: (1) the saving varies too much between towers to be predicted closely from simple facts with
  ~1,000 runs; (2) the most accurate model broke physics; (3) a search on an inaccurate model picked too-dark glass.
- Diagnosis script (diagnose_day4b.py) is next: it tests the likely reasons, to explain - not change - this result.

## 6. Limits
- All modelled; the sampled towers use less energy than measured Gulf offices (gap 3 tests this).
- Option B changed how active-learning runs were placed (decided after sitting 1, before any active-learning result).
- The detector and the search used the adopted straight line, as written in the plan.
- 3 sitting-1 runs had a warm-up message (re-check pending).

## Diagnosis summary (added 13 Dec 18:22; from results/DAY4B_DIAGNOSIS.md, exploratory, changes no result)
Run 17:36-18:20 on the laptop, repeat 0 only, 372 pairs / 186 buildings.
1. No single group causes the failure: the Gaussian process (most accurate, MAE 0.413) is about equally wrong in every
   city, climate, air system, size and energy-use group (0.31-0.54). It is a general shortfall, not one bad corner.
2. The straight line (adopted) is worst for cooling-only buildings (1.23 vs 0.76 with reheat) and small floor plates
   (1.45): it cannot learn how inputs interact.
3. More data would probably help: the GP learning curve (only 3 points, ROUGH) points to about 330 buildings for
   MAE 0.3, about 2.2x the 150 used.
4. Changing what the model predicts does not help (0.525, 0.432, 0.431 vs 0.413).
5. The MAE bar 0.3 is the strict one: with normal errors it equals R2 about 0.98, while the R2 bar 0.95 equals MAE about
   0.49. The GP passed R2 (0.951) and failed MAE. The bars stay as pre-registered; the report explains this.
6. All 30 physics-rule breaks of the GP are in ELECTRIC-REHEAT buildings (share cooling-only 0.000), and they are not
   further from the training data than other points. Gap 3 showed that with reheat a better film can ADD heating
   energy (slender AC 24/7: Prestige 40 Ext. -0.12 %). So the 'physics rules' may not hold exactly in EnergyPlus itself
   for reheat buildings. NOT checked; for a version 2 the rules should first be tested on EnergyPlus runs.

## Warm-up re-check (13 Dec, run 18:3x-18:41; results/day4b_warmup_check.csv, day4b_warmup_runs.csv)
The 3 runs with a 'warm-up did not converge' message were re-run with 50 instead of 25 warm-up days (3/3 OK, no errors).
The message still appears with 50 days, but yearly electricity changes by only -0.0004 %, +0.0001 % and -0.00004 %, and
unmet cooling hours do not change (154, 218.17, 396.33 h). So the message has NO effect on any result. Closed.
