# Weather timing check - RUN PLAN (16 Dec 2026 13:39, BEFORE any EnergyPlus run; needs Pratham's yes)
All scripts are written and committed before running. Claude tested steps 1-3 and the analysis logic in its workspace
(step 1 on 10 of the 60 files; step 4 job list checked on the project copy; analysis checked with stand-in data = 0 change).

| Step | Command (from the SkynovaX folder) | What it does | Time |
|---|---|---|---|
| 1 | `~/skynovax-venv/bin/python WeatherTiming_Check/scripts/scan_weather_timing.py` | timing test on all 60 unique weather files | ~5-10 min |
| 2-3 | `~/skynovax-venv/bin/python WeatherTiming_Check/scripts/make_corrected_epw.py` | corrected Bahrain copy + its checks + Part 0 wall sun | < 1 min |
| 4a | `~/skynovax-venv/bin/python WeatherTiming_Check/scripts/run_weather_timing.py --list` | prints the 67 runs (check) | seconds |
| 4b | `~/skynovax-venv/bin/python WeatherTiming_Check/scripts/run_weather_timing.py` | 26 Day 2 runs + 41 Day 4A runs, 12 at a time | ~45-60 min (from earlier run times: Day 2 runs 4-18 min each, Day 4A ~2.4 min each) |
| 5 | `~/skynovax-venv/bin/python WeatherTiming_Check/scripts/analyse_weather_timing.py` | controls, 55 saving comparisons, decision | seconds |

Runs (all Bahrain, only the weather file changes): Day 2 - 6 baseline towers + coat_walls_new, window_upgrade, full_stack_new on
each + SkynovaX new black walls (25, corrected file); Day 4A part b - 2 towers x (double tinted + double clear base, 8 films on
each) + 2 new-glass units (40, corrected file); 2 CONTROLS with the original file (must reproduce committed results within
0.001 %, else STOP). Raw run folders go to ~/SkynovaX_runs (names start wt_; no earlier run folder is touched).
Decision rule (PLAN.md, approved 15 Dec): every saving moves <= 0.2 percentage points -> known limit; else Pratham decides.
If step 2's checks fail (best fit not at -0.5 h +/- 0.1, any daily total off by > 1 %, other fields changed): STOP before step 4.

**Approved by Pratham 16 Dec 13:42** (big run starts only after Claude checks steps 1-3 and the --list output).
