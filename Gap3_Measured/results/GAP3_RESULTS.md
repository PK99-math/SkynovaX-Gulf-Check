# Gap 3 - window saving in towers matched to measured Gulf office energy use (written by analyse_gap3.py)

All numbers MODELLED (EnergyPlus 26.2.0). Level matching to yearly totals only - not an ASHRAE Guideline 14 calibration.
Plan and decisions: GAP3_PLAN.md. Every number below is in the csv named in the heading.

## Calibration (gap3_calibration.csv)
| tower | route | target | plugs_W_m2 | EUI_kWh_m2 | status | tries | run_name | cool_sizing | unmet_occ_cooling_h | error |
|---|---|---|---|---|---|---|---|---|---|---|
| skynovax | L | 250.00 | 21.52 | 252.25 | matched | 3 | g3cal_skynovax_L250_p21.520 | 1.15 | 124.83 |  |
| skynovax | L | 400.00 | 32.28 | 318.04 | cap reached, EUI below target | 2 | g3cal_skynovax_L400_p32.280 | 1.15 | 123.33 |  |
| skynovax | H | 250.00 | 16.14 | 244.12 | matched | 4 | g3cal_skynovax_H250_p16.140 | 1.15 | 16.17 |  |
| skynovax | H | 400.00 | 32.28 | 342.33 | cap reached, EUI below target | 2 | g3cal_skynovax_H400_p32.280 | 1.15 | 20.33 |  |
| slender_glass | L | 250.00 | 10.76 | 249.31 | matched | 1 | g3cal_slender_glass_L250_p10.760 | 1.15 | 161.00 |  |
| slender_glass | L | 400.00 | 32.28 | 378.58 | cap reached, EUI below target | 2 | g3cal_slender_glass_L400_p32.280 | 1.15 | 168.67 |  |
| slender_glass | H | 250.00 | 10.76 | 312.38 | above target already at 10.76 W/m2 (knob cannot go lower) | 1 | g3cal_slender_glass_H250_p10.760 | 1.15 | 31.17 |  |
| slender_glass | H | 400.00 | 26.90 | 407.54 | matched | 4 | g3cal_slender_glass_H400_p26.900 | 1.15 | 39.83 |  |

## Checks (gap3_checks.csv)
| check | value | must_reach | result |
|---|---|---|---|
| reproduces Day 4A (none): electricity kWh | 191,777,925.000 | = 191777925.0 | PASS |
| reproduces Day 4A (PR70X): electricity kWh | 187,220,277.778 | = 187220277.8 | PASS |
| calibration cases matched within +/-5 % | 4.000 | 8 of 8 | PARTLY (see gap3_calibration.csv) |
| headline comparisons available | 96.000 | 96 | PASS |
| ROBUST rule: share of headline comparisons within +/-0.5 points | 0.229 | >= 0.90 | NOT ROBUST -> report the matched range |

## Summary over the 6 cities (gap3_summary.csv)
| product | tower | route | target | EUI_matched_median | saving_pct_matched_median | saving_pct_matched_min | saving_pct_matched_max | saving_pct_day4a_median | delta_median | delta_min | delta_max | kWh_m2_matched_median | kWh_m2_day4a_median |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PR40X | skynovax | H | 250 | 233.09 | 0.34 | 0.23 | 0.54 | 2.97 | -2.60 | -3.11 | -2.04 | 0.80 | 5.51 |
| PR40X | skynovax | H | 400 | 331.93 | 0.47 | 0.40 | 0.59 | 2.97 | -2.48 | -3.00 | -1.90 | 1.58 | 5.51 |
| PR40X | skynovax | L | 250 | 244.35 | 2.05 | 1.59 | 2.67 | 2.97 | -0.84 | -0.94 | -0.79 | 5.12 | 5.51 |
| PR40X | skynovax | L | 400 | 310.47 | 1.59 | 1.31 | 2.08 | 2.97 | -1.36 | -1.49 | -1.06 | 5.02 | 5.51 |
| PR40X | slender_glass | H | 250 | 304.84 | -0.12 | -1.30 | 0.44 | 3.61 | -3.68 | -4.68 | -2.79 | -0.36 | 8.90 |
| PR40X | slender_glass | H | 400 | 401.01 | 0.81 | 0.05 | 1.30 | 3.61 | -2.71 | -3.56 | -1.92 | 3.31 | 8.90 |
| PR40X | slender_glass | L | 250 | 242.72 | 3.61 | 2.24 | 4.42 | 3.61 | 0.00 | 0.00 | 0.00 | 8.90 | 8.90 |
| PR40X | slender_glass | L | 400 | 373.47 | 3.37 | 2.66 | 4.01 | 3.61 | -0.24 | -0.55 | 0.43 | 12.68 | 8.90 |
| PR70X | skynovax | H | 250 | 233.09 | 0.36 | 0.28 | 0.50 | 2.34 | -1.96 | -2.33 | -1.59 | 0.84 | 4.33 |
| PR70X | skynovax | H | 400 | 331.93 | 0.41 | 0.37 | 0.51 | 2.34 | -1.91 | -2.29 | -1.52 | 1.39 | 4.33 |
| PR70X | skynovax | L | 250 | 244.35 | 1.63 | 1.29 | 2.09 | 2.34 | -0.67 | -0.75 | -0.60 | 4.06 | 4.33 |
| PR70X | skynovax | L | 400 | 310.47 | 1.24 | 1.06 | 1.65 | 2.34 | -1.05 | -1.21 | -0.88 | 3.93 | 4.33 |
| PR70X | slender_glass | H | 250 | 304.84 | 0.38 | -0.43 | 0.87 | 3.17 | -2.74 | -3.52 | -2.07 | 1.19 | 7.82 |
| PR70X | slender_glass | H | 400 | 401.01 | 0.96 | 0.43 | 1.36 | 3.17 | -2.14 | -2.88 | -1.53 | 3.91 | 7.82 |
| PR70X | slender_glass | L | 250 | 242.72 | 3.17 | 2.21 | 3.81 | 3.17 | 0.00 | 0.00 | 0.00 | 7.82 | 7.82 |
| PR70X | slender_glass | L | 400 | 373.47 | 2.88 | 2.35 | 3.36 | 3.17 | -0.29 | -0.55 | 0.14 | 10.86 | 7.82 |
| SN4023 | skynovax | H | 250 | 233.09 | 0.59 | 0.29 | 1.01 | 4.15 | -3.65 | -4.25 | -3.02 | 1.39 | 7.45 |
| SN4023 | skynovax | H | 400 | 331.93 | 0.69 | 0.48 | 0.95 | 4.15 | -3.54 | -4.16 | -3.08 | 2.29 | 7.45 |
| SN4023 | skynovax | L | 250 | 244.35 | 2.97 | 2.75 | 3.42 | 4.15 | -1.24 | -1.41 | -0.89 | 7.41 | 7.45 |
| SN4023 | skynovax | L | 400 | 310.47 | 2.24 | 2.10 | 2.59 | 4.15 | -1.92 | -2.25 | -1.61 | 7.04 | 7.45 |
| SN4023 | slender_glass | H | 250 | 304.84 | -0.33 | -1.40 | 1.49 | 5.78 | -6.00 | -6.94 | -5.04 | -1.00 | 14.26 |
| SN4023 | slender_glass | H | 400 | 401.01 | 1.04 | 0.33 | 2.29 | 5.78 | -4.66 | -5.48 | -4.24 | 4.19 | 14.26 |
| SN4023 | slender_glass | L | 250 | 242.72 | 5.78 | 5.19 | 6.53 | 5.78 | 0.00 | 0.00 | 0.00 | 14.26 | 14.26 |
| SN4023 | slender_glass | L | 400 | 373.47 | 4.81 | 4.43 | 5.30 | 5.78 | -0.99 | -1.50 | -0.46 | 18.04 | 14.26 |

