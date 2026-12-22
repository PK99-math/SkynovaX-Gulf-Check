# Day 3 – uncertainty and sensitivity (EnergyPlus 26.2.0, Bahrain TMYx; MODELLED)

Runs used: 449 finished, 0 with errors.

## 1. Uncertainty: bad (P5) / likely (P50) / good (P95) over the sampled buildings

Each sample is a different possible building (setpoint, loads, glass, insulation, colours, chiller...) and a different
quality of SkynovaX layers (coating new-aged, film strength). SkynovaX = coating walls + roof + window film.

| tower | n_samples | result | bad_P5 | likely_P50 | good_P95 | mean | min | max | P50_CI90 |
|---|---|---|---|---|---|---|---|---|---|
| skynovax | 120 | base_EUI_kWh_m2 | 120 | 142 | 162 | 142 | 114 | 171 | 139 to 145 |
| skynovax | 120 | saved_pct_electricity | 0.92 | 1.59 | 2.65 | 1.66 | 0.66 | 3.24 | 1.47 to 1.71 |
| skynovax | 120 | saved_pct_cooling | 1.65 | 2.59 | 4.12 | 2.74 | 1.15 | 4.55 | 2.45 to 2.92 |
| skynovax | 120 | saved_GWh | 1.29 | 2.32 | 3.76 | 2.39 | 0.932 | 4.33 | 2.09 to 2.46 |
| skynovax | 120 | saved_kWh_per_m2_facade | 13 | 23.2 | 37.6 | 23.9 | 9.32 | 43.3 | 21.2 to 24.6 |
| skynovax | 120 | saved_t_CO2 | 1,168 | 2,097 | 3,393 | 2,159 | 841 | 3,907 | 1.88e+03 to 2.22e+03 |
| skynovax | 119 | summer_aft_cut_pct | 0.404 | 0.863 | 1.5 | 0.903 | 0.334 | 1.97 | 0.808 to 0.928 |
| slender_glass | 50 | base_EUI_kWh_m2 | 148 | 177 | 199 | 176 | 142 | 214 | 172 to 180 |
| slender_glass | 50 | saved_pct_electricity | 2.28 | 4.42 | 7.36 | 4.66 | 1.79 | 8.45 | 4.03 to 4.88 |
| slender_glass | 50 | saved_pct_cooling | 3.73 | 6.33 | 9.68 | 6.55 | 2.95 | 10.1 | 5.68 to 7.13 |
| slender_glass | 50 | saved_GWh | 0.297 | 0.649 | 1 | 0.658 | 0.258 | 1.37 | 0.558 to 0.689 |
| slender_glass | 50 | saved_kWh_per_m2_facade | 10.6 | 23.2 | 35.9 | 23.5 | 9.2 | 49 | 19.8 to 24.5 |
| slender_glass | 50 | saved_t_CO2 | 268 | 585 | 906 | 594 | 232 | 1,237 | 510 to 618 |
| slender_glass | 50 | summer_aft_cut_pct | 1.72 | 3.36 | 5.61 | 3.55 | 1.36 | 6.5 | 3.16 to 3.73 |
| residential | 30 | base_EUI_kWh_m2 | 95 | 114 | 136 | 114 | 88.7 | 137 | 110 to 118 |
| residential | 30 | saved_pct_electricity | 2.34 | 3.63 | 6.75 | 3.87 | 2.19 | 8.25 | 3 to 4.03 |
| residential | 30 | saved_pct_cooling | 3.95 | 6.1 | 9.93 | 6.47 | 3.67 | 13.3 | 5.22 to 6.73 |
| residential | 30 | saved_GWh | 0.136 | 0.195 | 0.417 | 0.231 | 0.127 | 0.485 | 0.167 to 0.241 |
| residential | 30 | saved_kWh_per_m2_facade | 7.39 | 10.6 | 22.6 | 12.5 | 6.88 | 26.3 | 9.11 to 13.1 |
| residential | 30 | saved_t_CO2 | 123 | 176 | 376 | 208 | 114 | 438 | 150 to 218 |
| residential | 30 | summer_aft_cut_pct | 2.73 | 3.9 | 6.31 | 4.24 | 2.67 | 6.99 | 3.59 to 4.62 |

## 2. Claims vs the whole uncertainty range (SkynovaX tower)

| claim | samples | samples_meeting_claim | best_sample | P50 | needed |
|---|---|---|---|---|---|
| Coating cuts cooling electricity >= 20 % (doc 00 B4) | 120 | 0 | 4.55 | 2.59 | 20 |
| Saves >= 20.1 GWh/yr on the reference tower (doc 00 B4) | 120 | 0 | 4.33 | 2.32 | 20.1 |
| Total >= 21.1 GWh/yr (doc 00 E2; capture + water add < 0.2 GWh, Part 0) | 120 | 0 | 4.33 | 2.32 | 21.1 |

## 3. Which inputs matter most (top 6)

Ranked by share of variance (SRC squared): valid because a linear model explains >= 95 % of the variance (R2 column).
Borgonovo delta and Spearman are shown as cross-checks. delta_noise_floor = the largest delta of inputs that CANNOT matter
(SkynovaX layer values for the baseline): a delta below it is noise at this sample size.

**Residential tower – base_EUI_kWh_m2** (n = 30, R2 = 0.99)

| input | variance_share_SRC2 | SRC | spearman | delta | delta_noise_floor |
|---|---|---|---|---|---|
| plug_mult | 0.318 | 0.564 | 0.609 | 0.201 | 0.342 |
| infil_mult | 0.272 | 0.522 | 0.668 | 0.161 | 0.342 |
| chiller_COP | 0.172 | -0.415 | -0.271 | 0.179 | 0.342 |
| win_SHGC | 0.088 | 0.297 | 0.181 | 0.161 | 0.342 |
| wwr | 0.06 | 0.244 | 0.325 | 0.29 | 0.342 |
| clg_setpoint | 0.034 | -0.184 | 0.035 | 0.317 | 0.342 |

**Residential tower – saved_pct_electricity** (n = 30, R2 = 0.96)

| input | variance_share_SRC2 | SRC | spearman | delta | delta_noise_floor |
|---|---|---|---|---|---|
| win_SHGC | 0.362 | 0.602 | 0.567 | 0.253 | 0.342 |
| wwr | 0.188 | 0.434 | 0.397 | 0.089 | 0.342 |
| win_SHGC_mult | 0.176 | -0.419 | -0.648 | 0.233 | 0.342 |
| plug_mult | 0.051 | -0.227 | -0.232 | 0.34 | 0.342 |
| coat_walls_abs | 0.04 | -0.2 | 0.241 | 0.123 | 0.342 |
| clg_setpoint | 0.027 | 0.165 | 0.279 | 0.017 | 0.342 |

**SkynovaX tower – base_EUI_kWh_m2** (n = 120, R2 = 1.00)

| input | variance_share_SRC2 | SRC | spearman | delta | delta_noise_floor |
|---|---|---|---|---|---|
| plug_mult | 0.452 | 0.672 | 0.617 | 0.217 | 0.124 |
| light_mult | 0.377 | 0.614 | 0.575 | 0.21 | 0.124 |
| chiller_COP | 0.196 | -0.443 | -0.391 | 0.281 | 0.124 |
| wwr | 0.025 | 0.157 | 0.259 | 0.069 | 0.124 |
| win_SHGC | 0.021 | 0.147 | -0.068 | 0.14 | 0.124 |
| clg_setpoint | 0.016 | -0.125 | 0.048 | 0.111 | 0.124 |

**SkynovaX tower – saved_pct_electricity** (n = 120, R2 = 0.95)

| input | variance_share_SRC2 | SRC | spearman | delta | delta_noise_floor |
|---|---|---|---|---|---|
| win_SHGC_mult | 0.336 | -0.579 | -0.611 | 0.28 | 0.124 |
| win_SHGC | 0.193 | 0.439 | 0.555 | 0.171 | 0.124 |
| wwr | 0.077 | 0.277 | 0.243 | 0.084 | 0.124 |
| plug_mult | 0.063 | -0.251 | -0.366 | 0.197 | 0.124 |
| clg_setpoint | 0.034 | -0.185 | -0.362 | 0.041 | 0.124 |
| light_mult | 0.025 | -0.16 | -0.218 | 0.118 | 0.124 |

**Slender glass tower – base_EUI_kWh_m2** (n = 50, R2 = 0.99)

| input | variance_share_SRC2 | SRC | spearman | delta | delta_noise_floor |
|---|---|---|---|---|---|
| plug_mult | 0.235 | 0.485 | 0.398 | 0.21 | 0.241 |
| chiller_COP | 0.219 | -0.468 | -0.409 | 0.196 | 0.241 |
| win_SHGC | 0.18 | 0.425 | 0.483 | 0.126 | 0.241 |
| light_mult | 0.16 | 0.4 | 0.296 | 0.214 | 0.241 |
| wwr | 0.143 | 0.379 | 0.158 | 0.128 | 0.241 |
| infil_mult | 0.056 | 0.237 | 0.441 | 0.052 | 0.241 |

**Slender glass tower – saved_pct_electricity** (n = 50, R2 = 0.97)

| input | variance_share_SRC2 | SRC | spearman | delta | delta_noise_floor |
|---|---|---|---|---|---|
| win_SHGC_mult | 0.443 | -0.665 | -0.645 | 0.249 | 0.241 |
| win_SHGC | 0.307 | 0.554 | 0.565 | 0.23 | 0.241 |
| wwr | 0.074 | 0.272 | 0.301 | 0.149 | 0.241 |
| light_mult | 0.035 | -0.186 | -0.409 | 0.124 | 0.241 |
| plug_mult | 0.02 | -0.142 | -0.353 | 0.047 | 0.241 |
| clg_setpoint | 0.008 | 0.088 | -0.183 | 0.229 | 0.241 |

## 4. Numerical check: 6 vs 20 time steps per hour (10 paired samples)

| sample_id | base_GWh_ts6 | base_GWh_ts20 | base_diff_pct | saved_pct_ts6 | saved_pct_ts20 | saved_pct_diff_points |
|---|---|---|---|---|---|---|
| 0 | 129 | 130 | -0.434 | 1.27 | 1.25 | 0.015 |
| 1 | 158 | 159 | -0.563 | 0.986 | 1.01 | -0.021 |
| 2 | 148 | 148 | -0.424 | 1.15 | 1.16 | -0.01 |
| 3 | 143 | 144 | -0.841 | 2.65 | 2.73 | -0.088 |
| 4 | 131 | 135 | -2.49 | 1.85 | 1.97 | -0.121 |
| 5 | 153 | 154 | -0.665 | 1.32 | 1.41 | -0.083 |
| 6 | 158 | 159 | -0.476 | 1.05 | 1.06 | -0.009 |
| 7 | 171 | 172 | -0.455 | 0.961 | 0.949 | 0.012 |
| 8 | 147 | 151 | -3.12 | 2 | 2.17 | -0.167 |
| 9 | 157 | 158 | -0.539 | 2.07 | 2.24 | -0.166 |

## 5. PCM with higher melting points (SkynovaX tower, new; 10 mm; CondFD 20/h)

| pcm_position | pcm_shift_C | melting_range_C | saved_GWh | saved_pct_electricity | summer_aft_cut_pct | pcm_full_cycle_pct_MayOct | pcm_stuck_melted_pct_MayOct |
|---|---|---|---|---|---|---|---|
| inner | 0 | 22-26 | 0.074 | 0.053 | 0.08 | 0 | 87.8 |
| inner | 3 | 25-29 | 0.303 | 0.218 | 0.077 | 0 | 0 |
| inner | 6 | 28-32 | -0.067 | -0.049 | 0.101 | 0 | 0 |
| inner | 9 | 31-35 | -0.004 | -0.003 | 0.065 | 0 | 0 |
| inner | 12 | 34-38 | -0.004 | -0.003 | 0.065 | 0 | 0 |
| outer | 0 | 22-26 | 0.02 | 0.014 | 0.022 | 1.09 | 96.5 |
| outer | 3 | 25-29 | 0.014 | 0.01 | 0.022 | 1.5 | 82.2 |
| outer | 6 | 28-32 | 0 | 0 | 0.019 | 7.47 | 47.1 |
| outer | 9 | 31-35 | 0.004 | 0.003 | 0.024 | 22.6 | 2.72 |
| outer | 12 | 34-38 | -0.004 | -0.003 | 0.045 | 47.7 | 0 |

## 6. Retrofit (old air flows + chiller kept) vs re-sized (new design)

| tower | era | saved_pct_resized | saved_pct_retrofit | retrofit_vs_resized | unmet_h_base | unmet_h_retrofit |
|---|---|---|---|---|---|---|
| residential | existing | 4.94 | 4.91 | 0.994 | 134 | 55.7 |
| residential | new | 3.09 | 3.54 | 1.15 | 141 | 76.5 |
| skynovax | existing | 1.96 | 1.76 | 0.897 | 116 | 90.7 |
| skynovax | new | 1.45 | 1.33 | 0.917 | 101 | 82.3 |
| slender_glass | existing | 4.89 | 2.07 | 0.423 | 156 | 112 |
| slender_glass | new | 3.67 | 2.03 | 0.554 | 126 | 97.7 |

## 7. Unmet-hours check

11 of 200 samples have more than 300 unmet cooling hours (ASHRAE 90.1 App. G limit) in either run (residential: 11). Saving with and without them:

| tower | samples | n | saved_pct_P5 | saved_pct_P50 | saved_pct_P95 |
|---|---|---|---|---|---|
| residential | all samples | 30 | 2.34 | 3.63 | 6.75 |
| residential | only samples with <= 300 unmet h | 19 | 2.72 | 4.21 | 7.25 |
| skynovax | all samples | 120 | 0.92 | 1.59 | 2.65 |
| skynovax | only samples with <= 300 unmet h | 120 | 0.92 | 1.59 | 2.65 |
| slender_glass | all samples | 50 | 2.28 | 4.41 | 7.36 |
| slender_glass | only samples with <= 300 unmet h | 50 | 2.28 | 4.41 | 7.36 |

## Limits

- Modelled, not measured; one typical weather year (Bahrain TMYx 2011-2025). Other cities and future climate: Day 4.
- Input ranges are partly assumptions (see inputs/day3_parameters.csv). Uniform distributions inside each range.
- Study A uses 6 time steps per hour (check in section 4) and re-sizes the HVAC for every building (new-building view);
  section 6 shows how much a retrofit (old HVAC kept) changes the saving.
- PCM study: the RT25HC curve is shifted, not a real product data sheet; same 180 kJ/kg latent heat assumed.
