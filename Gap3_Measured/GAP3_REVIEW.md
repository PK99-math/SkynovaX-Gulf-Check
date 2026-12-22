# Gap 3 - self-review (13 Dec 2026, 17:31 (file time; first written as "17:45" by mistake, corrected 17:40); written by Claude for Pratham to check)

Question: is the window-film saving still right when the model uses as much energy as measured Gulf offices?
Plan and rules fixed before any run: GAP3_PLAN.md (decisions 12 Dec 21:27). All numbers MODELLED (EnergyPlus 26.2.0);
level matching to yearly totals only (not an ASHRAE Guideline 14 calibration). Every number below is in the named file
(Gap3_Measured/results/).

## 1. What ran
- Step A (gap3_calibration.csv, gap3_calibration_runs.csv): 8 cases, 19 runs. Matched within 5 %: 4 of 8 (SkynovaX tower
  more-equipment 252 and 24/7-AC 244; slender tower more-equipment 249 = the Day 4A tower unchanged; slender 24/7-AC 408).
  Cap 32.28 W/m2 reached: 3 (SkynovaX 318 and 342; slender 379). Slender 24/7-AC already 312 at 10.76 W/m2 (target 250).
  Energy levels covered: 244-408 kWh/m2/yr. Two test cases from 12 Dec reproduced to the digit on the laptop.
- Step B (gap3_runs.csv): 194 runs, 0 errors, no air-conditioning size increase needed.
- Reproducibility (gap3_checks.csv): with the gap 3 changes off, electricity = Day 4A exactly (191,777,925 and
  187,220,278 kWh). PASS.

## 2. Pre-registered rule (gap3_checks.csv)
- Share of the 96 headline comparisons (Prestige 70 / 40 Exterior) within +/- 0.5 points of Day 4A: 22 of 96 = 0.229
  (must be >= 0.90) -> NOT ROBUST -> the report gives the matched range.
- Without the 12 slender 'L250' comparisons (Day 4A tower unchanged, announced before step B): 10 of 84 = 0.119
  (gap3_explain_share.csv).
- Change vs Day 4A over all 96: from -4.68 to +0.43 points, median -1.51: the matched towers save LESS, never clearly more.

## 3. Film saving, % of electricity, median of 6 cities (gap3_summary.csv)
| Tower | Case | Energy use | Prestige 70 Ext. | Prestige 40 Ext. | SN 40/23 new glass |
|---|---|---|---|---|---|
| SkynovaX | Day 4A model | 180 | 2.34 | 2.97 | 4.15 |
| SkynovaX | more equipment, ~250 | 244 | 1.63 | 2.05 | 2.97 |
| SkynovaX | more equipment, cap | 310 | 1.24 | 1.59 | 2.24 |
| SkynovaX | AC 24/7, ~250 | 233 | 0.36 | 0.34 | 0.59 |
| SkynovaX | AC 24/7, cap | 332 | 0.41 | 0.47 | 0.69 |
| Slender glass | Day 4A model (= more equipment, 250) | 243 | 3.17 | 3.61 | 5.78 |
| Slender glass | more equipment, cap | 373 | 2.88 | 3.37 | 4.81 |
| Slender glass | AC 24/7, at 10.76 W/m2 | 305 | 0.38 | -0.12 | -0.33 |
| Slender glass | AC 24/7, ~400 | 401 | 0.96 | 0.81 | 1.04 |
(Energy use = median kWh/m2/yr of the matched base towers over the 6 cities.)

## 4. Why (gap3_explain_enduse.csv; explanation written after the results, changes nothing)
- More equipment: the film still saves about the same ENERGY per m2 (SkynovaX Prestige 40: cooling -4.4 / -4.2 vs
  -4.7 kWh/m2 in Day 4A; slender: -13.8 vs -12.6). The % falls only because the building's total is bigger.
- AC 24/7: the VAV boxes' ELECTRIC REHEAT runs all night (heating setpoint 21 C held 24 h). Base reheat rises
  (slender 12 -> 44 kWh/m2), and the film adds MORE reheat (+12 to +14 vs +7.8 in Day 4A) while saving less cooling
  (-9 to -11 vs -12.6). The two nearly cancel. So the 24/7 result is really a "24/7 AC WITH electric reheat at 21 C"
  result. Gulf offices may not reheat at night; which air systems are common was not found in a source (Day 4A open
  question). Why the SkynovaX tower's cooling saving also halves under 24/7 (-2.2 vs -4.7) was not checked.

## 5. What it means for the report (to be decided with Pratham)
- The 2.6-3.2 % headline is NOT robust. Honest wording (rule): "2.6-3.2 % in the model as built; about 1.2-3.4 % where
  equipment had to be added to match measured use (3.2-3.6 % for the slender tower, whose Day 4A model already
  matched 250 with no change) [corrected twice: 13 Dec 18:49 to "1.2-3.6", and 14 Dec 17:18 after the independent
  review (Gap4_Check/review/), because 3.6 is the unchanged slender case, not a case with equipment added]; close to zero (-0.1 to 1.0 %) if the
  air-conditioning runs 24/7 with electric reheat". Per m2 of floor, the saving with more equipment is about the same as
  in Day 4A.
- The bill-saving case for film gets weaker; the report's main message (film = heat safety, not bill savings) gets
  stronger. The heat-safety results were NOT re-tested on matched towers (out of gap 3 scope).
- Suggested follow-up (NOT in the plan; needs Pratham's yes): the 24/7 case with cooling-only air boxes (no reheat),
  about 96 runs (~40 min), labelled as a sensitivity done after the results.

## 6. Limits
Yearly totals only; few measured buildings, mostly Kuwait; floor-area definitions differ; 4 of 8 targets not hit exactly
(reported); plug-load cap is an ASSUMPTION; 24/7 + electric reheat is a strong assumption; today's weather only.

## 7. Extra check: cooling-only air boxes (added 18:22; plan GAP3_PLAN.md section 9, agreed AFTER the results)
96 runs, 0 errors, no AC size increase (gap3_noreheat_runs.csv). Results: results/GAP3_NOREHEAT.md,
gap3_noreheat_summary.csv, gap3_noreheat_enduse.csv, gap3_noreheat_unmet_heating.csv. Does NOT change the verdict.
Prestige 40 Exterior saving, median of 6 cities, AC 24/7, with reheat -> cooling-only:
- SkynovaX tower: ~250: 0.34 -> 1.45 %; high: 0.47 -> 1.14 %.  (Day 4A: 2.97 / 3.02 %.)
- Slender tower:  ~250: -0.12 -> 5.34 %; high: 0.81 -> 4.28 %. (Day 4A: 3.61 / 7.28 %.)
Meaning:
- Reheat explains almost all of the collapse in the slender glass tower, but only part of it in the SkynovaX tower:
  there the film's cooling saving itself is about half of Day 4A (-2.3 vs -4.5 kWh/m2) even with no reheat. Why was
  NOT checked.
- BIG LIMIT: without reheat the rooms are too cold for many occupied hours (median 1,749-2,891 h/yr below the 21 C
  heating setpoint; with reheat 0 h). Same as Day 4A study 'e' (~1,900 h). So cooling-only is an UPPER bound and
  reheat at 21 C all night a LOWER bound; a real tower is likely in between. Which air systems Gulf offices use is still
  not sourced.
- Honest overall range for Prestige 40 Ext. in towers matched to measured energy use: about -0.1 % to 5.3 % (all cases),
  depending mostly on how the air-conditioning is run, not on the film. The headline must say this.
