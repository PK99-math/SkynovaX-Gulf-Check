# Day 2 – Part B: each SkynovaX layer on 6 baseline towers

**MODELLED with EnergyPlus 26.2.0, not measured.** Each case changes one thing vs its Part A baseline.

## Electricity saved per year (positive = saving)

| Tower | Era | Layer | Saved GWh | % of electricity | % of cooling | kWh/m2 facade | kWh/m2 treated surface | Summer-afternoon demand change | Unmet h |
|---|---|---|---|---|---|---|---|---|---|
| residential | existing | coat_roof_aged | 0.003 | 0.05 | 0.09 | 0.18 | 2.53 (roof) | -0.05 % | 139 |
| residential | existing | coat_roof_new | 0.004 | 0.06 | 0.10 | 0.20 | 2.82 (roof) | -0.11 % | 97 |
| residential | existing | coat_walls_ESW_new | 0.074 | 1.12 | 1.74 | 4.00 | 8.20 (opaque walls) | -0.83 % | 141 |
| residential | existing | coat_walls_aged | 0.049 | 0.75 | 1.17 | 2.68 | 4.13 (opaque walls) | -0.57 % | 140 |
| residential | existing | coat_walls_new | 0.083 | 1.26 | 1.97 | 4.51 | 6.94 (opaque walls) | -0.96 % | 142 |
| residential | existing | full_stack_new | 0.328 | 4.98 | 7.87 | 17.80 | 16.63 (whole envelope) | -5.09 % | 181 |
| residential | existing | pcm_inner | 0.001 | 0.02 | -0.03 | 0.06 | 0.09 (opaque walls) | -0.19 % | 139 |
| residential | existing | pcm_outer | 0.001 | 0.02 | 0.03 | 0.08 | 0.12 (opaque walls) | -0.06 % | 135 |
| residential | existing | window_upgrade | 0.234 | 3.55 | 5.60 | 12.69 | 36.25 (windows) | -3.96 % | 177 |
| residential | new | coat_roof_aged | -0.000 | -0.01 | -0.01 | -0.02 | -0.29 (roof) | +0.01 % | 146 |
| residential | new | coat_roof_new | 0.001 | 0.03 | 0.05 | 0.08 | 1.08 (roof) | -0.03 % | 146 |
| residential | new | coat_walls_ESW_new | 0.049 | 0.91 | 1.59 | 2.64 | 5.41 (opaque walls) | -0.74 % | 149 |
| residential | new | coat_walls_aged | 0.033 | 0.61 | 1.07 | 1.77 | 2.72 (opaque walls) | -0.51 % | 148 |
| residential | new | coat_walls_new | 0.055 | 1.02 | 1.80 | 2.97 | 4.57 (opaque walls) | -0.85 % | 149 |
| residential | new | full_stack_new | 0.169 | 3.14 | 5.63 | 9.15 | 8.55 (whole envelope) | -3.56 % | 237 |
| residential | new | pcm_inner | -0.000 | -0.01 | -0.06 | -0.02 | -0.03 (opaque walls) | -0.19 % | 146 |
| residential | new | pcm_outer | 0.002 | 0.03 | 0.04 | 0.09 | 0.14 (opaque walls) | -0.07 % | 143 |
| residential | new | window_upgrade | 0.109 | 2.03 | 3.67 | 5.92 | 16.91 (windows) | -2.61 % | 232 |
| skynovax | existing | coat_roof_aged | 0.036 | 0.02 | 0.07 | 0.36 | 1.76 (roof) | -0.02 % | 40 |
| skynovax | existing | coat_roof_new | 0.135 | 0.07 | 0.17 | 1.35 | 6.61 (roof) | -0.05 % | 39 |
| skynovax | existing | coat_walls_ESW_new | 1.245 | 0.64 | 1.01 | 12.45 | 27.66 (opaque walls) | -0.04 % | 41 |
| skynovax | existing | coat_walls_aged | 0.773 | 0.40 | 0.63 | 7.73 | 12.88 (opaque walls) | -0.03 % | 41 |
| skynovax | existing | coat_walls_new | 1.277 | 0.66 | 1.05 | 12.77 | 21.28 (opaque walls) | -0.06 % | 40 |
| skynovax | existing | full_stack_new | 3.915 | 2.02 | 3.26 | 39.15 | 32.52 (whole envelope) | -0.81 % | 58 |
| skynovax | existing | pcm_inner | 0.005 | 0.00 | 0.06 | 0.05 | 0.08 (opaque walls) | +0.03 % | 40 |
| skynovax | existing | pcm_outer | -0.283 | -0.15 | -0.07 | -2.83 | -4.72 (opaque walls) | +0.11 % | 42 |
| skynovax | existing | window_upgrade | 2.825 | 1.46 | 2.19 | 28.25 | 70.62 (windows) | -0.81 % | 35 |
| skynovax | new | black_walls | -0.414 | -0.30 | -0.56 | -4.14 | -6.91 (opaque walls) | -0.00 % | 40 |
| skynovax | new | coat_roof_aged | -0.009 | -0.01 | -0.01 | -0.09 | -0.43 (roof) | +0.01 % | 40 |
| skynovax | new | coat_roof_new | 0.042 | 0.03 | 0.05 | 0.42 | 2.04 (roof) | -0.01 % | 40 |
| skynovax | new | coat_walls_ESW_new | 0.666 | 0.48 | 0.91 | 6.66 | 14.79 (opaque walls) | +0.01 % | 39 |
| skynovax | new | coat_walls_aged | 0.384 | 0.28 | 0.52 | 3.84 | 6.40 (opaque walls) | -0.03 % | 40 |
| skynovax | new | coat_walls_new | 0.710 | 0.51 | 0.97 | 7.10 | 11.83 (opaque walls) | -0.00 % | 40 |
| skynovax | new | full_stack_new | 2.055 | 1.48 | 2.66 | 20.55 | 17.07 (whole envelope) | -0.43 % | 33 |
| skynovax | new | pcm_inner | 0.072 | 0.05 | 0.08 | 0.72 | 1.20 (opaque walls) | +0.04 % | 38 |
| skynovax | new | pcm_outer | 0.018 | 0.01 | 0.05 | 0.18 | 0.30 (opaque walls) | +0.09 % | 38 |
| skynovax | new | window_upgrade | 1.249 | 0.90 | 1.55 | 12.49 | 31.23 (windows) | -0.54 % | 35 |
| slender_glass | existing | coat_roof_aged | 0.006 | 0.03 | 0.06 | 0.22 | 3.93 (roof) | -0.03 % | 58 |
| slender_glass | existing | coat_roof_new | 0.012 | 0.06 | 0.12 | 0.41 | 7.21 (roof) | -0.06 % | 58 |
| slender_glass | existing | coat_walls_ESW_new | 0.064 | 0.33 | 0.66 | 2.29 | 7.63 (opaque walls) | -0.22 % | 59 |
| slender_glass | existing | coat_walls_aged | 0.041 | 0.22 | 0.43 | 1.48 | 3.70 (opaque walls) | -0.15 % | 60 |
| slender_glass | existing | coat_walls_new | 0.069 | 0.36 | 0.72 | 2.46 | 6.15 (opaque walls) | -0.25 % | 58 |
| slender_glass | existing | full_stack_new | 0.942 | 4.89 | 6.86 | 33.63 | 31.81 (whole envelope) | -3.71 % | 46 |
| slender_glass | existing | pcm_inner | 0.037 | 0.19 | 0.16 | 1.31 | 3.28 (opaque walls) | -0.12 % | 57 |
| slender_glass | existing | pcm_outer | -0.027 | -0.14 | -0.01 | -0.98 | -2.44 (opaque walls) | +0.07 % | 59 |
| slender_glass | existing | window_upgrade | 0.883 | 4.58 | 6.02 | 31.52 | 52.54 (windows) | -3.49 % | 48 |
| slender_glass | new | coat_roof_aged | -0.001 | -0.01 | -0.01 | -0.03 | -0.53 (roof) | +0.01 % | 47 |
| slender_glass | new | coat_roof_new | 0.002 | 0.02 | 0.03 | 0.08 | 1.38 (roof) | -0.02 % | 46 |
| slender_glass | new | coat_walls_ESW_new | 0.042 | 0.33 | 0.62 | 1.50 | 5.01 (opaque walls) | -0.20 % | 46 |
| slender_glass | new | coat_walls_aged | 0.030 | 0.23 | 0.43 | 1.06 | 2.66 (opaque walls) | -0.13 % | 47 |
| slender_glass | new | coat_walls_new | 0.049 | 0.38 | 0.72 | 1.75 | 4.36 (opaque walls) | -0.22 % | 46 |
| slender_glass | new | full_stack_new | 0.477 | 3.71 | 5.73 | 17.03 | 16.11 (whole envelope) | -2.64 % | 42 |
| slender_glass | new | pcm_inner | 0.023 | 0.18 | 0.15 | 0.84 | 2.09 (opaque walls) | -0.06 % | 46 |
| slender_glass | new | pcm_outer | -0.000 | -0.00 | 0.04 | -0.02 | -0.04 (opaque walls) | +0.06 % | 48 |
| slender_glass | new | window_upgrade | 0.419 | 3.26 | 4.84 | 14.98 | 24.96 (windows) | -2.46 % | 42 |

## Claims vs model (SkynovaX reference tower)

| Claim | Claimed | Model | Verdict |
|---|---|---|---|
| B4: coating cuts cooling electricity by 20-30 % | 20-30 % of cooling | 2.57 to 3.41 % (new coating on walls + roof, plus window film; new / existing tower) | **FAILS (17% of the low end of the claim)** |
| B4: coating saves 20.1-30.1 GWh/yr on the reference tower | 20.1-30.1 GWh/yr | walls 0.38 to 1.28; roof -0.01 to 0.14; walls+roof+window film 2.00 to 4.24 GWh/yr | **FAILS (21% of the low end of the claim)** |
| B3/B4 method: compare against a BLACK wall (absorptance 0.95) | 201-301 kWh per m2 facade | black -> coated walls: 1.12 GWh/yr = 11.2 kWh per m2 facade (1.5 % of cooling) | **FAILS (6% of the low end of the claim); and real Gulf towers are not black (baseline 0.70)** |
| D3: PCM takes 3.33-5.56 MW off the afternoon peak | -3.33 to -5.56 MW | change in summer 12-18 h demand: 0.01 to 0.04 MW (outer/inner, new/existing) | **FAILS (no saving at all in the model)** |
| D2/doc 03: 10-20 mm facade PCM stores 0.6-1.0 kWh/m2 | 0.6-1.0 kWh/m2 | 10 mm x 850 kg/m3 x 180 kJ/kg = 0.42 kWh/m2 (needs ~15-25 mm for 0.6-1.0) | **PARTLY (capacity math is fine for 15-25 mm, but see next row)** |
| PCM melts by day and refreezes at night (12-24 h recharge) | daily full cycle | SkynovaX tower, PCM outside insulation, May-Oct: full cycle on 1 % of wall-days, stuck liquid on 96 % | **FAILS** |
| Night purge refreezes the PCM when outdoor air <= setpoint - 2 C | works on most nights | Bahrain May-Oct: 0 of 184 nights ever reach 22 C; mean night minimum 28.4-33.4 C | **FAILS in summer** |
| Total SkynovaX saving 21.1-32.0 GWh/yr (doc 00 E2) | 21.1-32.0 GWh/yr | full stack (coating new + window film + PCM): 2.06 to 3.92 GWh/yr | **FAILS (19% of the low end of the claim)** |

## PCM: days per month with a full melt + refreeze cycle (SkynovaX new, PCM outside insulation, average of 4 sides)

| Month | Full cycle | Partial | Stuck liquid | Stuck solid | PCM temp range (C) |
|---|---|---|---|---|---|
| 1 | 34 % | 31 % | 0 % | 35 % | 12.9 to 41.4 |
| 2 | 38 % | 35 % | 0 % | 27 % | 10.6 to 37.2 |
| 3 | 55 % | 30 % | 0 % | 15 % | 15.5 to 39.7 |
| 4 | 23 % | 57 % | 18 % | 2 % | 14.3 to 49.1 |
| 5 | 6 % | 12 % | 81 % | 0 % | 21.0 to 51.5 |
| 6 | 0 % | 0 % | 100 % | 0 % | 28.1 to 50.8 |
| 7 | 0 % | 0 % | 100 % | 0 % | 30.3 to 53.6 |
| 8 | 0 % | 0 % | 100 % | 0 % | 31.2 to 55.0 |
| 9 | 0 % | 0 % | 100 % | 0 % | 28.6 to 52.1 |
| 10 | 0 % | 2 % | 98 % | 0 % | 25.6 to 49.6 |
| 11 | 11 % | 53 % | 32 % | 3 % | 15.1 to 49.4 |
| 12 | 31 % | 49 % | 0 % | 20 % | 15.7 to 46.5 |

## Night-purge weather check (Bahrain TMYx 2011-2025, nights 20:00-06:00)

| Month | Mean night minimum (C) | Nights that reach 22 C | Nights with 4 h below 22 C |
|---|---|---|---|
| 1 | 17.0 | 31 / 31 | 31 |
| 2 | 17.0 | 28 / 28 | 27 |
| 3 | 19.9 | 26 / 31 | 26 |
| 4 | 23.7 | 6 / 30 | 6 |
| 5 | 29.1 | 0 / 31 | 0 |
| 6 | 31.6 | 0 / 30 | 0 |
| 7 | 33.4 | 0 / 31 | 0 |
| 8 | 33.4 | 0 / 31 | 0 |
| 9 | 31.6 | 0 / 30 | 0 |
| 10 | 28.4 | 0 / 31 | 0 |
| 11 | 24.0 | 5 / 30 | 5 |
| 12 | 19.4 | 25 / 31 | 25 |

## Numerical checks

| case | nodes_rule | nodes_in_output | pcm_nodes | match | normal_MWh | fine_MWh | diff_pct |
|---|---|---|---|---|---|---|---|
| residential_existing__full_stack_new | 13 | 13 | 2-3 | True |  |  |  |
| residential_existing__pcm_inner | 13 | 13 | 11-12 | True |  |  |  |
| residential_existing__pcm_outer | 13 | 13 | 2-3 | True |  |  |  |
| residential_new__full_stack_new | 14 | 14 | 2-3 | True |  |  |  |
| residential_new__pcm_inner | 14 | 14 | 12-13 | True |  |  |  |
| residential_new__pcm_outer | 14 | 14 | 2-3 | True |  |  |  |
| skynovax_existing__full_stack_new | 13 | 13 | 2-3 | True |  |  |  |
| skynovax_existing__pcm_inner | 13 | 13 | 11-12 | True |  |  |  |
| skynovax_existing__pcm_outer | 13 | 13 | 2-3 | True |  |  |  |
| skynovax_new__full_stack_new | 14 | 14 | 2-3 | True |  |  |  |
| skynovax_new__pcm_inner | 14 | 14 | 12-13 | True |  |  |  |
| skynovax_new__pcm_outer | 14 | 14 | 2-3 | True |  |  |  |
| slender_glass_existing__full_stack_new | 13 | 13 | 2-3 | True |  |  |  |
| slender_glass_existing__pcm_inner | 13 | 13 | 11-12 | True |  |  |  |
| slender_glass_existing__pcm_outer | 13 | 13 | 2-3 | True |  |  |  |
| slender_glass_new__full_stack_new | 14 | 14 | 2-3 | True |  |  |  |
| slender_glass_new__pcm_inner | 14 | 14 | 12-13 | True |  |  |  |
| slender_glass_new__pcm_outer | 14 | 14 | 2-3 | True |  |  |  |
| PCM wall grid: fine vs normal (residential new, PCM outside, July only) |  |  |  |  | 656.11 | 657.11 | 0.152 |

## Limits

- Modelled, not measured; one weather year (TMYx 2011-2025). Future weather comes later.
- Coating ageing from one 3-year UAE field study; window film is an assumption (SHGC x0.75, VT x0.85).
- PCM: enthalpy curve shape (how the 180 kJ/kg is spread over 22-26 C) is an assumption; no hysteresis or sub-cooling.
  PCM temperatures are reported for the typical middle floor only.
- No night-purge vents or sky panels are modelled: the weather table shows when they could work at all.
- HVAC is re-sized for every case (as for a NEW building designed with the layer). Part of the saving (fans, electric reheat)
  comes from smaller equipment; a RETROFIT keeps the old equipment and would save somewhat less. The % of cooling column
  is the cleaner measure. In the residential tower the smaller fan-coils also raise unmet hours (up to 237 h, still < 300).
- "peak_change_MW" is the yearly maximum, which in the office towers is the early-morning AC start-up, not the grid peak;
  use the summer-afternoon column (and Part C) for peak demand.
