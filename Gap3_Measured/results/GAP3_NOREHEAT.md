# Gap 3 extra check - cooling-only air boxes (modelled, EnergyPlus 26.2.0)

Source of the new runs: Gap3_Measured/results/gap3_noreheat_runs.csv (96 runs, 0 errors). Plan: GAP3_PLAN.md section 9.
Film saving = % of yearly electricity, median (min-max) of 6 cities. Does NOT change the gap 3 verdict (NOT ROBUST).

| Tower | Case | Air boxes | Base energy use | Prestige 70 Ext. | Prestige 40 Ext. | SN 40/23 | max unmet cooling h |
|---|---|---|---|---|---|---|---|
| skynovax | AC 24/7, ~250 | electric reheat | 233.1 | 0.36 (0.28 to 0.5) | 0.34 (0.23 to 0.54) | 0.59 (0.29 to 1.01) | 96.33 |
| skynovax | AC 24/7, ~250 | cooling-only | 220.5 | 1.17 (1.12 to 1.29) | 1.45 (1.38 to 1.59) | 1.86 (1.69 to 2.03) | 96.33 |
| skynovax | AC 24/7, high | electric reheat | 331.9 | 0.41 (0.37 to 0.51) | 0.47 (0.4 to 0.59) | 0.69 (0.48 to 0.95) | 73.83 |
| skynovax | AC 24/7, high | cooling-only | 319.1 | 0.91 (0.87 to 0.94) | 1.14 (1.09 to 1.18) | 1.38 (1.3 to 1.48) | 73.83 |
| skynovax | Day 4A model | electric reheat | 180.1 | 2.34 (1.94 to 2.69) | 2.97 (2.37 to 3.45) | 4.15 (3.9 to 4.83) | 247.5 |
| skynovax | Day 4A model | cooling-only | 173.5 | 2.34 (2.1 to 2.53) | 3.02 (2.67 to 3.25) | 3.95 (3.6 to 4.37) | 245.33 |
| slender_glass | AC 24/7, ~250 | electric reheat | 304.8 | 0.38 (-0.43 to 0.87) | -0.12 (-1.3 to 0.44) | -0.33 (-1.4 to 1.49) | 52.83 |
| slender_glass | AC 24/7, ~250 | cooling-only | 253.1 | 4.4 (4.08 to 5.01) | 5.34 (4.85 to 6.21) | 6.72 (5.73 to 7.54) | 52.17 |
| slender_glass | AC 24/7, high | electric reheat | 401.0 | 0.96 (0.43 to 1.36) | 0.81 (0.05 to 1.3) | 1.04 (0.33 to 2.29) | 41.67 |
| slender_glass | AC 24/7, high | cooling-only | 351.6 | 3.5 (3.38 to 3.74) | 4.28 (4.08 to 4.63) | 5.34 (4.48 to 5.67) | 41.67 |
| slender_glass | Day 4A model | electric reheat | 242.7 | 3.17 (2.21 to 3.81) | 3.61 (2.24 to 4.42) | 5.78 (5.19 to 6.53) | 186.83 |
| slender_glass | Day 4A model | cooling-only | 228.2 | 5.74 (5.59 to 6.18) | 7.28 (6.87 to 7.61) | 9.6 (8.49 to 10.36) | 188.17 |

End-use change with Prestige 40 Ext. (kWh per m2 of floor per year, median of 6 cities): results/gap3_noreheat_enduse.csv
