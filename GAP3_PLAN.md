# Gap 3 plan - is the window saving still right when the model uses as much energy as real Gulf offices?
Written 12 Dec 2026, 21:40, by Claude for Pratham to check. NOTHING here has been run. Pratham reads and decides
(Sun 13 Dec, after school) BEFORE any gap 3 run. Decisions he must make are marked **[DECIDE]**.

## 1. The question
Our existing-tower models use 164-193 kWh/m2/yr (SkynovaX tower) and 228-273 (slender glass tower)
[Day4_Windows/results/day4a_benchmark.csv]. Real Gulf offices often use more. If the model uses too little energy, is
its film saving (2.6-3.2 % typical, Day 4A) still right? A saving in % can change when the whole-building energy changes,
because the % is "energy saved / total energy". This is the first thing a building-physics expert will ask.

## 2. What measured data exist (honest picture, checked tonight)
| Building(s) | Energy use, kWh/m2/yr | Measured? | Source |
|---|---|---|---|
| 9 office / bank buildings, Kuwait City (6-32 floors, 11,545-46,230 m2 conditioned) | 234, 251, 293, 372, 403, 404, 424, 432, 632 (median 403, mean 383 - computed by us from the table) | yes (annual bills) | Al-Anzi (2007), Table 5 in Krarti (2014), UN-ESCWA case study Kuwait |
| Saudi office (2019) | 232.4 | yes | Buildings 2022, 12(11):1900 (already in inputs/benchmarks_measured.csv) |
| Typical UAE office | 257.1 | model checked against 4 measured offices (within 5.4 %) | Sustainability 2018, 10(5):1404 |
| 10 Qatar commercial buildings | 181 (average) | NO - simulated baseline | Buildings 2015, 5(2):700 (context only) |
| Typical US high-rise office (old) | about 375 | survey, 1996 | Todesco (1996), quoted in Krarti (2014) (context only) |

What this means:
- Measured Gulf office energy use spreads very widely (about 230 to 630). Our earlier summary "232-410" was only part of it.
- The slender glass tower (228-273) already sits at the LOW end of the measured offices. The SkynovaX tower (164-193) is
  below all of them, mostly because 88 % of its huge floor plate is windowless core (Day 4A review).
- Limits of the data: few buildings, mostly Kuwait, no Bahrain office found; floor-area definitions differ between studies
  (gross vs conditioned); totals may include parking, data rooms, outdoor lighting. Only YEARLY totals exist, so this is
  "matching the level", NOT a calibration to ASHRAE Guideline 14 (that needs monthly or hourly bills of one building).

## 3. Method
Two energy-use levels to match **[DECIDE]**:
- LOW target 250 kWh/m2/yr - the lower cluster of the evidence (232.4 Saudi; 234 and 251 Kuwait; 257.1 UAE).
- HIGH target 400 kWh/m2/yr - the middle of the Kuwait measured buildings (median 403).

Two different ways to raise the energy use, because they may change the film's % saving differently:
- **Route L (more equipment):** raise the plug-load density only (stands in for all extra electrical equipment: IT, data
  rooms, kitchens). Prototype hours kept.
- **Route H (longer AC hours):** air-conditioning and fans run 24 hours, 7 days, at the occupied setpoint (no night/weekend
  setback). Round-the-clock HVAC operation is reported in energy audits of hot-climate buildings (e.g. ESL-IC-10-10-82,
  Texas A&M Energy Systems Lab conference paper); for Gulf offices it is an ASSUMPTION scenario. If 24/7 alone does not
  reach the target, plug loads are then raised as in route L.

How the level is matched (fixed before any run):
- Calibration case: Bahrain, today's weather, double tinted glass (the Day 4A base), each tower separately.
- Knob: plug-load density, searched by halving the interval between 10.76 W/m2 (Day 4A existing tower) and a cap of
  32.3 W/m2 (3 x 10.76; **[DECIDE]** ASSUMPTION for the highest plausible office equipment density), at most 5 tries,
  stop when within +/- 5 % of the target. If the cap is reached first, the cap is used and the EUI reached is reported.
- At most 40 calibration runs (2 towers x 2 routes x 2 targets x up to 5).

Main runs (same model, engine and retrofit rules as Day 4A):
- 8 matched towers (2 towers x 2 routes x 2 targets) x 6 cities x 4 windows (tinted base; 3M Prestige 70 Exterior and
  Prestige 40 Exterior, the two films behind the 2.6-3.2 % headline; Guardian SN 40/23 new glass) = 192 runs.
- Base towers sized for themselves (90.1 App. G ladder); film / new glass keep the base AC (retrofit), as Day 4A.
- Reproducibility check first: with the new switch OFF, 2 Day 4A cases must give exactly the same kWh as in day4a_runs.csv.
- About 234 runs in total, about 1.5-1.8 h on 12 cores (calibration ~25 min, main ~65 min).

Not in gap 3 (stated in the report): cooling-only air systems, future climates and power cuts on the matched towers,
residential towers.

## 4. Results to be produced and the rule fixed now **[DECIDE]**
- Calibration table: EUI of each matched tower vs its target.
- For each film: % saving and kWh/m2 saving, Day 4A model vs each matched tower, per tower and city.
- Rule: the 2.6-3.2 % headline is called ROBUST if, for both films, the % saving of the matched towers stays within
  +/- 0.5 percentage points of the Day 4A value in at least 90 % of the 96 comparisons (2 towers x 6 cities x 4 matched
  versions x 2 films). If not, the report's headline becomes the range: "2.6-3.2 % in the model as built; X-Y % when the
  model is matched to measured energy use", and the decision guide uses that range.
- Whatever the result, the kWh/m2 saving is also reported (it may be steadier than the %).

## 5. What will be built (after Pratham's yes)
- EnergyPlus_Day2/scripts/build_tower_model.py: one new switch `hvac_always_on` (default OFF = Days 1-4B unchanged).
- New folder Gap3_Measured/: inputs/gap3_benchmarks.csv (table above with sources), inputs/gap3_parameters.csv,
  scripts/run_gap3_calibration.py, scripts/run_gap3_main.py, scripts/analyse_gap3.py, results/, GAP3_REVIEW.md.
- Scripts tested on Claude's machine first (as for 4B); every number saved in a file.

## 6. Time for Pratham
Read this plan and decide: ~15 min. Start calibration, then main runs: 2 commands. Read results + self-review: ~15 min.

## 7. Decisions by Pratham, 12 Dec 2026, 21:27 (before any gap 3 run)
- Targets: 250 and 400 kWh/m2/yr.
- Plug-load cap: 32.3 W/m2 (3 x 10.76).
- Robustness rule: within +/- 0.5 percentage points in at least 90 % of the 96 comparisons.
Plan APPROVED in content; the run plan (exact runs, time, files) is shown again before the first run, as always.

## 8. Scripts written and tested on Claude's machine (12 Dec, 21:30-22:20) - NOT yet in this folder
To be copied in on 13 Dec morning, after sitting 2 has finished (so nothing can touch tonight's run):
EnergyPlus_Day2/scripts/build_tower_model.py (new switch hvac_always_on, default OFF), Gap3_Measured/inputs/
gap3_benchmarks.csv + gap3_parameters.csv, Gap3_Measured/scripts/gap3_common.py, run_gap3_calibration.py,
run_gap3_main.py, analyse_gap3.py.
Tests (same EnergyPlus 26.2.0 build):
- With the switch OFF, the model text is identical to before for all 6 tower/era cases and a Day 4A Bahrain case, and
  the 2 reproducibility runs give EXACTLY the Day 4A electricity (191,777,925 kWh base; 187,220,278 kWh with PR70X).
- Calibration logic, 2 test cases: SkynovaX tower route L target 250 -> matched at 21.52 W/m2 (252.3 kWh/m2/yr; 3 runs:
  10.76 -> 187.9, 32.28 -> 318.0); slender tower route H at 10.76 W/m2 already uses 312.4 (above the 250 target; the knob
  cannot go lower, so it is reported as 'above target'). So: the SkynovaX tower cannot reach 400 with equipment alone
  (318 at the cap), and 24/7 AC alone lifts the slender tower above 250. Both are handled by the rules already fixed
  (cap / above target are reported, the case still runs). These test runs will be repeated on the laptop.
- Analysis script tested end to end with stand-in data (those numbers are not results).

## 9. Extra check agreed AFTER the gap 3 results: cooling-only air boxes (Pratham's yes 13 Dec 17:38; written 17:42, before any run)
Why: in the 'AC 24/7' cases the film saving fell to about 0 because the VAV boxes' electric reheat (heating setpoint 21 C,
held 24 h) ran all night and the film added reheat (GAP3_REVIEW.md section 4). Whether Gulf offices reheat at night was
not found in a source, so the reheat is an ASSUMPTION that may make the 24/7 cases too pessimistic.
What: the same 4 route-H towers (same plug loads, gap3_calibration.csv), 6 cities, 4 windows = 96 runs; ONE change:
vav_reheat='None' (cooling-only boxes; the same switch as Day 4A study 'e'). Sizing and retrofit rules as gap 3.
Scripts: Gap3_Measured/scripts/run_gap3_noreheat.py, analyse_gap3_noreheat.py.
Reported (no pass/fail): film saving % (median, min-max of 6 cities) with vs without reheat for each case; base energy
use (it will be LOWER than the gap 3 targets, because the reheat energy is gone - the towers are NOT re-matched, so this
isolates the reheat effect only); max unmet cooling hours; end-use change with Prestige 40 Ext.
Fixed now: this check is labelled in the report as a sensitivity done after the results. It does NOT change the gap 3
verdict (NOT ROBUST, 22 of 96) or the rule. Whatever it shows, the report gives both numbers (with and without reheat).
Tests (17:42, Claude's machine): 96 jobs; vs gap 3 route H only 'vav_reheat' differs in 96 of 96; model text differs only
in the 15 VAV-box lines, 24/7 schedule present (2 cases checked); analysis run on stand-in data (gap 3 route-H rows
renamed) gives identical with/without columns and the same medians as gap3_summary.csv. EnergyPlus NOT run here.
