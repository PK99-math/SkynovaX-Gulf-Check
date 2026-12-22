# Weather-file sun-timing check - PLAN (15 Dec 2026 ~21:00, BEFORE any calculation; needs Pratham's yes)

## Why
The independent review of the mesh check (finding F01) found, and Claude confirmed with a separate scan, that the sunlight in
the Bahrain weather file (TMYx 2011-2025, ERA5-based) fits the sun's position best at the START of each file hour - about
30 min earlier than the standard weather-file convention that EnergyPlus, Part 0 and the mesh check all use. Effect on the
mesh check: < 1 %. Unknown: the effect on Part 0 wall sun and on the EnergyPlus results (Day 2-4, gap 3). Pratham agreed
(15 Dec) to measure its size, plan first.

## Steps
1. Scan every weather file used in the project (Bahrain, weather_gulf, weather_future) with the same timing test
   (hours with more sun at the ground than at the top of the atmosphere; morning vs afternoon clearness; best-fit offset).
   Output: which files are offset and by how much.
2. Make a CORRECTED COPY of the Bahrain file: only the sunlight fields (global, direct, diffuse; the three daylight
   fields) moved 30 min later (each hour = average of that hour and the next). Nothing else changes. The copy must pass
   the same scan (best fit at mid-hour) and keep each day's total sunlight within 1 %.
3. Part 0 wall sun with the corrected copy (no EnergyPlus).
4. EnergyPlus: re-run, with the corrected copy, a SMALL set of Bahrain runs behind the headline savings (exact list and
   expected run time in a run plan, shown before running): the Day 2 Part A baseline towers + Part B main measures, and the
   Day 4A Bahrain film cases. Compare each saving (% of electricity) with the original file.
5. Decision rule (fixed now): if every compared saving moves by <= 0.2 percentage points AND no claims-table rating would
   change, the timing is recorded as a known limit with the numbers. If anything moves more, Claude reports it to Pratham
   and he decides whether more runs (other cities, Day 3/4B) are needed - nothing is re-run automatically.
6. The official weather file stays the MAIN result everywhere (the correction is our own estimate, not an official file);
   the corrected copy is a SENSITIVITY. Every change is logged in NOTES_LOG.

## Time (honest)
Claude about 1.5-2 h. Pratham: a few commands plus EnergyPlus run time (measured and stated in the run plan before running).
Suggested: Wed 16 Dec morning, before report sections 4-6.

**Approved by Pratham 15 Dec 20:59** (run Wed 16 Dec morning; 0.2 percentage-point limit confirmed). Run plan with the exact
EnergyPlus run list and measured run time still to be shown before any EnergyPlus run.
