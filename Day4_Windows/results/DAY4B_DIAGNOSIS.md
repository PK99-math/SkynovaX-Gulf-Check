# Day 4B diagnosis - why the learning models failed (EXPLORATORY; written by diagnose_day4b.py)

Written after the sitting-1 results. Changes no pass/fail result; no model here is adopted or used for any result.
Cross-validation repeat 0 only (to keep the run short). 372 Latin Hypercube pairs, 186 buildings.
All energy numbers are MODELLED (EnergyPlus). Every number below is in the csv named in the heading.

## Errors by group (day4b_diag_errors_by_group.csv); bias = mean of (prediction - EnergyPlus), points
| model | grouping | group | n | MAE | bias |
|---|---|---|---|---|---|
| straight line (adopted) | all | all | 372 | 1.003 | 0.035 |
| straight line (adopted) | air system | cooling-only | 192 | 1.231 | 0.167 |
| straight line (adopted) | air system | electric reheat | 180 | 0.760 | -0.105 |
| straight line (adopted) | base unmet cooling hours | 150-300 h | 221 | 1.010 | 0.035 |
| straight line (adopted) | base unmet cooling hours | >300 h | 104 | 1.063 | -0.061 |
| straight line (adopted) | base unmet cooling hours | <=150 h | 47 | 0.842 | 0.250 |
| straight line (adopted) | city | Dubai | 60 | 1.092 | 0.035 |
| straight line (adopted) | city | Muscat | 64 | 0.800 | 0.203 |
| straight line (adopted) | city | Bahrain | 64 | 1.229 | -0.240 |
| straight line (adopted) | city | Riyadh | 64 | 0.989 | -0.127 |
| straight line (adopted) | city | Kuwait | 62 | 0.914 | 0.152 |
| straight line (adopted) | city | Doha | 58 | 0.997 | 0.209 |
| straight line (adopted) | climate | today | 186 | 0.901 | 0.017 |
| straight line (adopted) | climate | future | 186 | 1.106 | 0.054 |
| straight line (adopted) | floor plate | middle third | 124 | 0.830 | 0.346 |
| straight line (adopted) | floor plate | small third | 124 | 1.449 | -0.553 |
| straight line (adopted) | floor plate | large third | 124 | 0.731 | 0.313 |
| straight line (adopted) | glass change (dSHGC x glass share) | middle third | 124 | 0.757 | -0.158 |
| straight line (adopted) | glass change (dSHGC x glass share) | large third | 124 | 1.161 | -0.614 |
| straight line (adopted) | glass change (dSHGC x glass share) | small third | 124 | 1.092 | 0.877 |
| straight line (adopted) | building energy use (EUI) | low third | 124 | 0.758 | 0.295 |
| straight line (adopted) | building energy use (EUI) | high third | 124 | 1.384 | -0.270 |
| straight line (adopted) | building energy use (EUI) | middle third | 124 | 0.868 | 0.081 |
| straight line (adopted) | sample | original 150 buildings | 300 | 0.989 | 0.074 |
| straight line (adopted) | sample | active-learning buildings | 72 | 1.062 | -0.125 |
| hybrid neural net (best that obeys physics) | all | all | 372 | 0.629 | -0.014 |
| hybrid neural net (best that obeys physics) | air system | cooling-only | 192 | 0.602 | -0.032 |
| hybrid neural net (best that obeys physics) | air system | electric reheat | 180 | 0.658 | 0.004 |
| hybrid neural net (best that obeys physics) | base unmet cooling hours | 150-300 h | 221 | 0.610 | -0.020 |
| hybrid neural net (best that obeys physics) | base unmet cooling hours | >300 h | 104 | 0.651 | 0.009 |
| hybrid neural net (best that obeys physics) | base unmet cooling hours | <=150 h | 47 | 0.668 | -0.040 |
| hybrid neural net (best that obeys physics) | city | Dubai | 60 | 0.528 | -0.101 |
| hybrid neural net (best that obeys physics) | city | Muscat | 64 | 0.418 | 0.056 |
| hybrid neural net (best that obeys physics) | city | Bahrain | 64 | 0.626 | -0.068 |
| hybrid neural net (best that obeys physics) | city | Riyadh | 64 | 0.770 | -0.121 |
| hybrid neural net (best that obeys physics) | city | Kuwait | 62 | 0.874 | -0.046 |
| hybrid neural net (best that obeys physics) | city | Doha | 58 | 0.549 | 0.209 |
| hybrid neural net (best that obeys physics) | climate | today | 186 | 0.640 | -0.025 |
| hybrid neural net (best that obeys physics) | climate | future | 186 | 0.617 | -0.004 |
| hybrid neural net (best that obeys physics) | floor plate | middle third | 124 | 0.573 | -0.160 |
| hybrid neural net (best that obeys physics) | floor plate | small third | 124 | 0.774 | -0.028 |
| hybrid neural net (best that obeys physics) | floor plate | large third | 124 | 0.539 | 0.145 |
| hybrid neural net (best that obeys physics) | glass change (dSHGC x glass share) | middle third | 124 | 0.465 | -0.204 |
| hybrid neural net (best that obeys physics) | glass change (dSHGC x glass share) | large third | 124 | 0.835 | -0.200 |
| hybrid neural net (best that obeys physics) | glass change (dSHGC x glass share) | small third | 124 | 0.586 | 0.361 |
| hybrid neural net (best that obeys physics) | building energy use (EUI) | low third | 124 | 0.574 | 0.061 |
| hybrid neural net (best that obeys physics) | building energy use (EUI) | high third | 124 | 0.718 | 0.079 |
| hybrid neural net (best that obeys physics) | building energy use (EUI) | middle third | 124 | 0.594 | -0.183 |
| hybrid neural net (best that obeys physics) | sample | original 150 buildings | 300 | 0.621 | -0.006 |
| hybrid neural net (best that obeys physics) | sample | active-learning buildings | 72 | 0.659 | -0.047 |
| Gaussian process (most accurate) | all | all | 372 | 0.413 | 0.026 |
| Gaussian process (most accurate) | air system | cooling-only | 192 | 0.395 | -0.001 |
| Gaussian process (most accurate) | air system | electric reheat | 180 | 0.432 | 0.053 |
| Gaussian process (most accurate) | base unmet cooling hours | 150-300 h | 221 | 0.414 | 0.029 |
| Gaussian process (most accurate) | base unmet cooling hours | >300 h | 104 | 0.394 | -0.014 |
| Gaussian process (most accurate) | base unmet cooling hours | <=150 h | 47 | 0.450 | 0.098 |
| Gaussian process (most accurate) | city | Dubai | 60 | 0.460 | -0.012 |
| Gaussian process (most accurate) | city | Muscat | 64 | 0.487 | 0.061 |
| Gaussian process (most accurate) | city | Bahrain | 64 | 0.474 | -0.013 |
| Gaussian process (most accurate) | city | Riyadh | 64 | 0.332 | -0.026 |
| Gaussian process (most accurate) | city | Kuwait | 62 | 0.409 | 0.044 |
| Gaussian process (most accurate) | city | Doha | 58 | 0.308 | 0.104 |
| Gaussian process (most accurate) | climate | today | 186 | 0.389 | 0.029 |
| Gaussian process (most accurate) | climate | future | 186 | 0.437 | 0.023 |
| Gaussian process (most accurate) | floor plate | middle third | 124 | 0.330 | -0.065 |
| Gaussian process (most accurate) | floor plate | small third | 124 | 0.535 | 0.118 |
| Gaussian process (most accurate) | floor plate | large third | 124 | 0.373 | 0.024 |
| Gaussian process (most accurate) | glass change (dSHGC x glass share) | middle third | 124 | 0.410 | -0.047 |
| Gaussian process (most accurate) | glass change (dSHGC x glass share) | large third | 124 | 0.463 | 0.058 |
| Gaussian process (most accurate) | glass change (dSHGC x glass share) | small third | 124 | 0.366 | 0.066 |
| Gaussian process (most accurate) | building energy use (EUI) | low third | 124 | 0.412 | 0.064 |
| Gaussian process (most accurate) | building energy use (EUI) | high third | 124 | 0.475 | 0.053 |
| Gaussian process (most accurate) | building energy use (EUI) | middle third | 124 | 0.352 | -0.040 |
| Gaussian process (most accurate) | sample | original 150 buildings | 300 | 0.390 | 0.047 |
| Gaussian process (most accurate) | sample | active-learning buildings | 72 | 0.509 | -0.062 |

## Error vs inputs, top 6 per model (day4b_diag_residual_vs_inputs.csv)
| model | input | spearman_abs_error |
|---|---|---|
| Gaussian process (most accurate) | new_VT | -0.221 |
| Gaussian process (most accurate) | plug_mult | -0.180 |
| Gaussian process (most accurate) | new_SHGC | -0.170 |
| Gaussian process (most accurate) | w_JJA_mean_w_g_per_kg | 0.161 |
| Gaussian process (most accurate) | phys_kWh_m2 | 0.157 |
| Gaussian process (most accurate) | plate_m | -0.135 |
| hybrid neural net (best that obeys physics) | new_VT | -0.221 |
| hybrid neural net (best that obeys physics) | occ_mult | -0.197 |
| hybrid neural net (best that obeys physics) | phys_kWh_m2 | 0.189 |
| hybrid neural net (best that obeys physics) | w_JJA_mean_daily_max_C | 0.179 |
| hybrid neural net (best that obeys physics) | new_SHGC | -0.158 |
| hybrid neural net (best that obeys physics) | w_JJA_mean_w_g_per_kg | -0.142 |
| straight line (adopted) | plate_m | -0.338 |
| straight line (adopted) | reheat | -0.312 |
| straight line (adopted) | base_EUI_kWh_m2 | 0.271 |
| straight line (adopted) | phys_kWh_m2 | 0.166 |
| straight line (adopted) | w_JJA_mean_w_g_per_kg | 0.146 |
| straight line (adopted) | w_DNI_kWh_m2 | -0.145 |

## H1 Gaussian-process learning curve (day4b_diag_gp_learning_curve.csv) - extrapolation is ROUGH (3 points)
| fraction | lhs_training_buildings | MAE | powerlaw_slope | rough_buildings_needed_for_0.3 |
|---|---|---|---|---|
| 0.333 | 50 | 0.633 | -0.393 | 331.531 |
| 0.667 | 99 | 0.479 | -0.393 | 331.531 |
| 1.000 | 149 | 0.413 | -0.393 | 331.531 |

## H2 / H3 other ways to set up the problem (day4b_diag_target_test.csv)
| test | MAE_pct_points | note |
|---|---|---|
| GP predicts % saving directly (reference) | 0.413 | same as above |
| GP predicts kWh/m2 saved, divided by the building's energy use (from its base EnergyPlus run) | 0.525 | in real life the energy use would come from the building's bills |
| GP predicts % saving with the building's energy use as an extra input | 0.432 | same remark |
| GP trained separately for each air system | 0.431 | own grouped 5-fold split inside each air system |

## H5 how strict the bar is (day4b_diag_strictness.csv)
| saving_sd_points | MAE_bar | error_sd_if_normal | R2_equivalent_to_MAE_bar | R2_bar | MAE_equivalent_to_R2_bar |
|---|---|---|---|---|---|
| 2.723 | 0.300 | 0.376 | 0.981 | 0.950 | 0.486 |

## H6 where the Gaussian process breaks physics (day4b_diag_physics_breaks.csv)
| rule | points | n | mean_distance_to_5_nearest_training_pairs | mean_base_SHGC | mean_new_SHGC | share_cooling_only |
|---|---|---|---|---|---|---|
| R1 lower new SHGC never lowers the saving | breaks the rule | 9 | 5.358 | 0.616 | 0.616 | 0.000 |
| R1 lower new SHGC never lowers the saving | obeys the rule | 191 | 5.146 | 0.502 | 0.502 | 0.560 |
| R2 hotter old glass never lowers the saving | breaks the rule | 21 | 4.862 | 0.361 | 0.157 | 0.000 |
| R2 hotter old glass never lowers the saving | obeys the rule | 179 | 5.041 | 0.425 | 0.339 | 0.598 |

