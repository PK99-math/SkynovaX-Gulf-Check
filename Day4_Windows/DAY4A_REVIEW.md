# Day 4A - senior-engineer self-review (11 Dec 2026)

Every number below is in `results/day4a_headlines.csv` (with the file it comes from) or in the named result file.
All energy numbers are MODELLED (EnergyPlus 26.2.0), not measured.

## 1. Verdict in plain words
1. **The window layer is still the only part of SkynovaX that clearly works, and it is modest.** On an existing Gulf
   office tower with double tinted glass, real products save (median of 2 towers x 6 cities):
   new glass SN 40/23 **5.0 %** (3.9-6.5), Prestige 40 Exterior **3.2 %** (2.2-4.4), Prestige 70 Exterior **2.6 %**
   (1.9-3.8), clear interior film Prestige 70 **1.2 %** (0.8-1.9) of the building's electricity.
2. **Inside films on double glazing are nearly useless** (they absorb heat and keep it in the room). This agrees with a
   measured US government field test (LBNL/GSA, `inputs/field_studies.csv`). Outside films are 2-3x better.
3. **Air-conditioning type changes the answer for glass towers.** With "cool then re-heat" boxes (US baseline, used
   since Day 1) the slender glass tower saves 3.2 % with Prestige 70 Exterior; with cooling-only boxes 5.7 %. For the
   SkynovaX tower (88 % of each floor is interior) it makes no difference (2.3 % both). The truth for a real tower lies
   in between and depends on its air system (`results/day4a_noreheat.csv`).
4. **Money: at US prices, good films do NOT pay back on electricity alone.** Likely payback 24-28 years for the exterior
   spectrally selective films vs a likely 10-year outdoor life; new glass 56-64 years. Only cheap mirror films pay back
   (Silver P18: ~10 years) but they make offices too dark in 6 of 12 cases. A local Bahrain quote could change this
   (PENDING).
5. **Future climate: the saving holds, and the film protects the AC.** The film's saving stays about the same into the
   2080s (rebased 2.0-4.9 %). With the AC sized for today, 40 of 96 future base cases run short of cooling for more
   than 300 h/yr; with Prestige 70 Exterior **0 of 96** do. (Caution: 2 of 12 cases already exceed 300 h with the
   future-weather tool's present-day file, i.e. with no warming; see section 4.)
6. **Power cut (8 h, hottest workday):** the film keeps the hottest office **3.0-5.1 C cooler** (hottest operative
   temperature without film 37.2-47.5 C). No blinds are modelled, so this is the best case for the film.
7. **Doc 00 claims still fail.** The best real window product on the SkynovaX tower in Bahrain saves 8.1-8.4 GWh/yr
   (`results/day4a_products.csv`), about 40 % of the 20.1 GWh claimed for the whole SkynovaX stack.
8. **CO2:** doc 00's grid factor 0.902 kg/kWh is a real published value (Ember lifecycle) but the top end. Bahrain's own
   UN report gives about **0.57** (0.51-0.64) for burning gas at the plant in 2022. All CO2 is now given with
   0.475 / 0.568 / 0.902 (`results/day4a_co2_day3.csv`). The Day 3 Part 0 carbon-capture verdict does not change.

## 2. Pre-registered checks (DAY4_PLAN.md section 2, RUN_PLAN_4A.md)
| Check | Result | Status |
|---|---|---|
| Runs without error | 696 of 696 (12 Riyadh power-cut runs failed first, fixed and re-run) | PASS |
| Reproducibility: new city code vs Day 3 (office + residential) | difference 0.0000 % | PASS |
| Daylight sensors without dimming change nothing else | electricity identical to the kWh | PASS |
| Unmet cooling hours <= 300, today | 132-248 h in all 12 tower-city base cases (tinted glass) | PASS (little spare capacity) |
| Unmet cooling hours <= 300, future, AC sized for today | 40 of 96 base cases fail; 0 of 96 with film | REPORTED (it is the result) |
| Baseline energy inside measured Gulf range (232-410 kWh/m2/yr) | slender tower 228-273: inside (one city 4 below); SkynovaX tower 164-193: BELOW | PARTLY FAILS, explained below |
| Too dark (DA300 at 3 m < 50 %) | Silver P18 and Silver 15 External on tinted glass: 6 of 12 each | FLAGGED |
| Timestep check | not repeated on Day 4 (Day 3: -0.06 points on savings) | carried over from Day 3 |
| Surrogate / optimum checks | Day 4B | - |

**Baseline check, SkynovaX tower below the measured range:** the 142.9 m floor plate is 88 % interior (no windows,
lower loads per m2), and the measured studies are of ordinary, older buildings. So its % savings are NOT typical of Gulf
towers; the slender glass tower is the representative case. This is stated wherever SkynovaX-tower numbers are used.

## 3. Problems found and fixed during 4A (in order)
1. Residential tower short of cooling (Day 3 flaw): cause = chiller at 100 % and humid rooms, not the fan-coils alone.
   Fix = ASHRAE 90.1 Appendix G rule (enlarge AC step by step until <= 300 h): worst sample 481 -> 138 h.
2. Future weather "runs hot": cause found in the tool's own records - warming measured from 1985-2014 added on top of
   2011-2025 data (0.64-0.90 C counted twice) AND the sun / night-sky are re-processed. Fix: climate effect measured
   from the tool's own present-day file and rebased (`results/weather_summary.md`).
3. Chiller data stop at 46.1 C (Kuwait 158-1,171 h/yr above): checked with extended curves - at most 2.1 % more
   electricity. Small.
4. Daylight sensors without dimming: first method rejected by EnergyPlus; second method checked to the kWh.
5. Glare index: the "% of hours above 22" hardly changes with glass darkness (sun in view without blinds); median glare
   added.
6. Heat index invalid at power-cut conditions -> indoor wet-bulb (Stull 2011) used, limit ~31 C (Vecellio 2022).
   Humidity depends on moisture buffering: every cut run with x1 and x10.
7. Riyadh's hottest workday is 1 August: the power-cut code could not handle the 1st of a month. Fixed; Day 2 models
   proven identical.
8. Analysis bug: the climate table was empty (shared runs not found). Fixed and made to warn loudly.
9. Reheat finding (section 1, point 3): 132 extra runs added the same evening.
10. My own wording said cooling-only boxes are "common in the Gulf" without a source: removed.

## 4. Limits and open items (keep in every report)
- **Prices:** film prices are US installed prices (LBNL/GSA 2025, Architect magazine). Bahrain quote PENDING (Pratham,
  Sunday). New-glass price is an ASSUMPTION ($300-1,000/m2): no reliable source found; glazing contractor PENDING.
- **Film life outdoors in the Gulf:** ASSUMPTION 10 years (7-15).
- **Air system:** how common reheat vs cooling-only boxes are in Gulf offices is NOT sourced. Cooling-only with a fixed
  12.8 C supply over-cools rooms (~1,900 too-cold hours a year), so it is an upper bound.
- **Future unmet hours:** partly caused by the future-weather tool's sun/sky processing (present-day file, no warming:
  2 of 12 cases already > 300 h). The film result (0 of 96) does not depend on this.
- **Daylight:** EnergyPlus split-flux method at two points, no blinds, no ray-tracing. Glare is the worst case.
- **Thermal breakage** of tinted double glazing with interior films (warned by GSA) is not modelled.
- **Grid factor:** gas energy content in the Bahrain calculation is an ASSUMPTION (35.5 MJ/m3, 33-38); Pratham searched
  the report, not given.
- **Existing-tower inputs** (older insulation, loads, leakage, setpoint) are the Day 2 ASSUMPTIONS; one typical weather
  year per climate.

## 5. Plan vs done (honest)
| Planned (DAY4_PLAN 4A) | Done |
|---|---|
| ~8 real products, ~100 runs | 10 products on 2 base glasses, all 6 cities (240 runs; clear glass everywhere at Pratham's request) |
| Climate stress test ~216 runs | 216 + present-day file per city (sun-processing check) |
| 2080s power cut ~24 runs | 72 (today + 2 scenarios, x1 and x10 moisture) |
| - | added: chiller check above 46 C (36), cooling-only air system (132) |
| Measured Gulf benchmarks | 5 published values found (Saudi, UAE, Kuwait, Qatar residential); none for Bahrain offices |
| Measured window-film field studies | 1 strong study (LBNL/GSA 2025) + 2 GSA summaries; no Gulf field study found |
| Verify grid factor | done: 3 sources incl. Bahrain's own UN report |
| Local film price | NOT done yet (Friday; call on Sunday) |

## 6. Effect on earlier days
- Day 3 used the reheat air system too, so Day 3 savings for glass towers are probably on the LOW side; the Day 3
  verdict (0 of 120 samples meet the doc 00 claims) does not change: even the best real product reaches ~40 % of the claim.
- All Days 2-3 CO2 numbers used 0.902 and are now to be read as the top of a range (0.475-0.902; 0.568 from Bahrain data).
