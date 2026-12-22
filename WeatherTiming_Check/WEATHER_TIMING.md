# Weather-file sun timing - a check on the Gulf TMYx weather files (16 Dec 2026)

**Result in one line:** the sunlight in five of the six Gulf weather files fits the sun's position best about 30 minutes
earlier than the standard convention used by EnergyPlus, but published Bahrain wall measurements support the files as they
are. It is therefore reported as an **uncertainty**: with a timing-corrected file, the film and coating savings would be
slightly lower (median about 2-5 % of their size, at most 0.43 percentage points). No claims-table rating changes with the
official file, which stays the main input everywhere.

Plan and rules (fixed before any calculation): `PLAN.md`, `RUN_PLAN.md`. Scripts: `scripts/`. Results: `results/`.
How it was found: the independent review of the fog-mesh check (finding F01, `Gap4_Check/mesh_exposure/review/`).

## 1. The timing test - `results/weather_timing_scan.csv` (all 60 different weather files in the project)
For each file, the measured global sunlight was compared, hour by hour, with the sunlight at the top of the atmosphere
(averaged over the hour) for clock shifts from -1.5 to 0 h. The best fit, physically impossible hours (more sunlight at the
ground than at the top of the atmosphere) and morning vs afternoon clearness were recorded.

| Files | Best fit vs standard | Impossible hours: standard -> best fit | Morning / afternoon clearness (standard) |
|---|---|---|---|
| Bahrain, Doha, Kuwait, Muscat, Riyadh (each: today + 9 future files) | 30 min earlier | 216-258 -> 10-18 | about 0.54-0.57 / 0.74-0.78 |
| Dubai (today + 9 future files) | 6 min later (about standard) | about 255 -> about 242 | 0.72 / 0.67 |

A second, independent test points the same way: in the six original files, the file's own top-of-atmosphere column (not used
by EnergyPlus) is centred on the file hour, while the measured sunlight is centred one hour earlier - the files are not
consistent with themselves. (The future files recompute that column at the standard mid-hour but keep the shifted sunlight.)
Dubai's timing is about right, but it has many impossible hours at any timing - a separate data-quality question.

## 2. Evidence against a simple timing error
- Published Bahrain wall measurements (claims rows I07a-d) give **more** sun on the West wall (11.3 MJ/m2/day) than on the
  East wall (9.4). The official file reproduces this (W 11.60 > E 9.88); the corrected copy reverses it (E 11.03 > W 10.47)
  (`results/claims_check_wall_sun.csv`).
- Hazier, more humid mornings are plausible on the Gulf coast, so part of the morning/afternoon difference may be real weather.
Because the evidence is mixed, the timing was not "fixed"; it is treated as an uncertainty.

## 3. A corrected Bahrain copy (sensitivity only) - `results/corrected_epw_checks.csv`
Only the sunlight fields were moved 30 min later (each hour = mean of that hour and the next); everything else is unchanged.
Checks, all passed: best fit now at the standard mid-hour; morning / afternoon clearness 0.643 / 0.640 (was 0.543 / 0.748);
largest change of any daily total 0.36 %; annual global sunlight 2,145.6 -> 2,145.7 kWh/m2; no negative values.
It is our own correction, not an official file, and is not used for any main result.

## 4. Effect on sun on the walls (Part 0 method) - `results/part0_wall_sun_corrected.csv`
East +11.6 %, West -9.8 %, North +0.2 %, South -0.2 %; the four-wall total does not change (+0.01 %).
Claims rows (rule A): with the official file nothing changes; with the corrected copy only I07b (East wall) would move from
RIGHT to PARTLY (1.07x off). I04 (average wall, 979 kWh/m2/yr) is unchanged.

## 5. Effect on EnergyPlus savings - `results/WEATHER_TIMING_RESULTS.md`, `results/weather_timing_effect.csv`
67 runs (Bahrain; only the weather file changed): 25 Day 2 runs, 40 Day 4A runs (part b, real products) and 2 control runs
with the official file. **Both controls reproduce the committed results exactly**, so the comparison is valid.
(One Day 4A run first stopped at a file-copy step after the simulation, not a simulation error; it was re-run unchanged.)

| Set | Pairs | Change in saving (percentage points) | Within the 0.2-point limit |
|---|---|---|---|
| Day 2 (6 towers x coating, window upgrade, full stack; black-wall comparison) | 19 | -0.155 to +0.016 (median -0.040) | 19 of 19 |
| Day 4A (8 films on tinted and clear glass, 2 new-glass units, 2 towers) | 36 | -0.425 to +0.033 (median -0.127) | 31 of 36 |

- Over the limit: film S15X in all four cases (-0.25, -0.30, -0.33, -0.43) and PR40X on clear glass, SkynovaX tower (-0.22).
- Direction: 51 of 55 savings are LOWER with the corrected copy; relative to their size, median -2.4 % (Day 2) and -5.1 % (Day 4A).
- Building electricity before any change: -0.57 % to 0.00 %.
- Decision rule (fixed before the runs): over 0.2 points -> decision on further runs. Decision: no further runs; recorded as an
  uncertainty, because (a) the evidence on which timing is right is mixed (section 2), (b) more runs could not settle that, and
  (c) the effect only lowers the savings, which strengthens - never reverses - the main finding that the original claims are
  far too high.

## 6. What this means for the results
- All main results keep the official weather files.
- Film and coating savings in Bahrain may be overstated by about 2-5 % of their size (up to 0.43 points for S15X); paybacks
  would be about that much longer. Other cities with the same offset (Doha, Kuwait, Muscat, Riyadh) were not re-run; a similar
  size is likely but not shown. Dubai is not affected by the timing.
- Day 3 and Day 4B (the sampled towers) and gap 3 use the same files; not re-run (same direction expected).
- Not tested: whether the file's maker shifted the data on purpose; the hourly averaging used for the correction is a simple
  method (it smooths sunrise and sunset hours).
