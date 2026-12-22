# Day 4B sitting 2 - results (written by run_day4b_sitting2.py; every number is in the csv named in each heading)

All energy numbers are MODELLED (EnergyPlus 26.2.0), not measured. Model = learning model trained only on our EnergyPlus runs.

## Active learning (day4b_active_learning.csv)
| round | lhs_pairs | cv_MAE | cv_R2 |
|---|---|---|---|
| 1 | 324 | 1.062 | 0.732 |
| 2 | 348 | 1.036 | 0.734 |
| 3 | 372 | 1.011 | 0.762 |

## Pre-registered checks after active learning (day4b_checks.csv)
| check | value | must_reach | pass | if_fails | note |
|---|---|---|---|---|---|
| Accuracy on unseen buildings: R2 | 0.762 | >= 0.95 | FAIL | more runs (active learning); still failing -> no surrogate results used | mean of 3 repeats; worst repeat 0.754; 95 % interval 0.710-0.804 |
| Accuracy on unseen buildings: mean error (points) | 1.011 | <= 0.3 | FAIL | same | mean of 3 repeats; best/worst repeat 1.003/1.024; 95 % interval 0.899-1.122 |
| Leave-one-city-out mean error (points) | 1.022 | <= 0.5 | FAIL | model reported for seen cities only |  |
| Beats linear baseline (error vs linear) | 1.000 | <= 0.70 | FAIL | simpler model used |  |
| Physics rules broken (steps), adopted model | 0.000 | = 0 | PASS | constrained model adopted; all rates reported |  |
| 90 % interval coverage (%) | 91.039 | 85-95 | PASS | recalibrated, stated |  |
| Learning curve: error falls (MAE 100 % / MAE 25 %) | 0.736 | <= 0.75 | PASS | more runs |  |
| Learning curve: flattens (last step improves < 10 %) | 0.941 | >= 0.90 | PASS | more runs |  |

## Sobol vs SHAP (day4b_sobol_shap.csv)
| input | S1 | ST | ST_conf_mean | ST_low_models | ST_high_models | interaction_ST_minus_S1 | mean_abs_SHAP |
|---|---|---|---|---|---|---|---|
| new_SHGC_ratio | 0.558 | 0.592 | 0.077 | 0.542 | 0.654 | 0.035 | 1.259 |
| air_u | 0.090 | 0.091 | 0.011 | 0.054 | 0.116 | 0.001 | 0.583 |
| plate_m | 0.088 | 0.086 | 0.011 | 0.067 | 0.111 | -0.002 | 0.516 |
| new_U_frac | 0.069 | 0.073 | 0.010 | 0.061 | 0.095 | 0.004 | 0.437 |
| base_SHGC | 0.022 | 0.059 | 0.011 | 0.048 | 0.081 | 0.038 | 0.241 |
| city_u | 0.049 | 0.047 | 0.006 | 0.030 | 0.081 | -0.002 | 0.272 |
| clg_setpoint | 0.020 | 0.021 | 0.003 | 0.008 | 0.030 | 0.000 | 0.206 |
| wall_solar_abs | 0.017 | 0.018 | 0.002 | 0.008 | 0.049 | 0.001 | 0.144 |
| infil_mult | 0.009 | 0.010 | 0.001 | 0.004 | 0.020 | 0.001 | 0.159 |
| base_U | 0.002 | 0.009 | 0.002 | 0.003 | 0.016 | 0.007 | 0.126 |
| light_mult | 0.009 | 0.007 | 0.001 | 0.001 | 0.017 | -0.001 | 0.163 |
| roof_solar_abs | 0.007 | 0.007 | 0.001 | 0.000 | 0.019 | -0.000 | 0.172 |
| wwr | 0.005 | 0.005 | 0.001 | 0.000 | 0.010 | 0.000 | 0.066 |
| chiller_COP | 0.004 | 0.004 | 0.001 | 0.000 | 0.014 | -0.000 | 0.075 |
| new_LSG | 0.002 | 0.002 | 0.000 | 0.000 | 0.004 | 0.000 | 0.028 |
| wall_insul_m | 0.001 | 0.001 | 0.000 | 0.000 | 0.004 | 0.000 | 0.011 |
| occ_mult | 0.001 | 0.001 | 0.000 | 0.000 | 0.003 | -0.000 | 0.034 |
| base_LSG | 0.000 | 0.001 | 0.000 | 0.000 | 0.002 | 0.001 | 0.032 |
| plug_mult | 0.001 | 0.001 | 0.000 | 0.000 | 0.002 | -0.000 | 0.062 |

## Sobol vs SHAP check (day4b_sobol_shap_check.csv)
| spearman_ST_vs_SHAP | must_reach | result |
|---|---|---|
| 0.935 | 0.800 | PASS |

## Out-of-range detector (day4b_out_of_range.csv)
| city | n | flagged_all_pct | flagged_worst20_pct | mean_err | mean_err_flagged | mean_err_not_flagged |
|---|---|---|---|---|---|---|
| Bahrain | 64 | 1.562 | 0.000 | 1.237 | 0.136 | 1.255 |
| Doha | 58 | 0.000 | 0.000 | 0.991 |  | 0.991 |
| Dubai | 60 | 5.000 | 8.333 | 1.105 | 1.165 | 1.102 |
| Kuwait | 62 | 30.645 | 23.077 | 0.977 | 0.745 | 1.079 |
| Muscat | 64 | 12.500 | 23.077 | 0.865 | 1.283 | 0.805 |
| Riyadh | 64 | 95.312 | 100.000 | 0.956 | 0.991 | 0.248 |

## Out-of-range check (day4b_out_of_range_check.csv)
| flags_worst20_pct | must_reach | false_alarm_on_ordinary_pct | result |
|---|---|---|---|
| 26.365 | 80 | 9.677 | FAIL (reported as weak) |

## Designs chosen by the search (day4b_search_picks.csv)
| case | tower | city | kind | new_U | new_SHGC | new_VT | saving_pct | DA300_3m | unmet_2080_h | saving_low90 | saving_high90 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| skynovax_Bahrain | skynovax | Bahrain | film | 2.670 | 0.102 | 0.056 | 3.942 | 63.121 | 66.621 | 1.704 | 6.180 |
| skynovax_Bahrain | skynovax | Bahrain | new_glass | 1.030 | 0.105 | 0.056 | 5.866 | 62.102 | 53.491 | 3.628 | 8.104 |
| skynovax_Doha | skynovax | Doha | film | 2.670 | 0.102 | 0.056 | 4.002 | 63.795 | 78.294 | 1.764 | 6.240 |
| skynovax_Doha | skynovax | Doha | new_glass | 1.030 | 0.105 | 0.056 | 5.926 | 62.776 | 65.164 | 3.688 | 8.164 |
| skynovax_Dubai | skynovax | Dubai | film | 2.670 | 0.102 | 0.056 | 4.255 | 64.540 | 81.241 | 2.017 | 6.492 |
| skynovax_Dubai | skynovax | Dubai | new_glass | 1.030 | 0.105 | 0.056 | 6.178 | 63.521 | 68.111 | 3.940 | 8.416 |
| skynovax_Kuwait | skynovax | Kuwait | film | 2.670 | 0.102 | 0.056 | 3.533 | 62.327 | 94.152 | 1.295 | 5.771 |
| skynovax_Kuwait | skynovax | Kuwait | new_glass | 1.030 | 0.105 | 0.056 | 5.457 | 61.308 | 81.021 | 3.219 | 7.695 |
| skynovax_Muscat | skynovax | Muscat | film | 2.670 | 0.102 | 0.056 | 4.268 | 66.007 | 49.651 | 2.030 | 6.506 |
| skynovax_Muscat | skynovax | Muscat | new_glass | 1.030 | 0.105 | 0.056 | 6.192 | 64.988 | 36.520 | 3.954 | 8.430 |
| skynovax_Riyadh | skynovax | Riyadh | film | 2.670 | 0.102 | 0.056 | 3.501 | 65.493 | 71.832 | 1.263 | 5.739 |
| skynovax_Riyadh | skynovax | Riyadh | new_glass | 1.030 | 0.105 | 0.056 | 5.425 | 64.474 | 58.702 | 3.187 | 7.663 |
| slender_glass_Bahrain | slender_glass | Bahrain | film | 2.670 | 0.102 | 0.056 | 5.952 | 71.431 | 79.560 | 3.714 | 8.190 |
| slender_glass_Bahrain | slender_glass | Bahrain | new_glass | 1.030 | 0.105 | 0.056 | 7.876 | 70.412 | 66.429 | 5.638 | 10.114 |
| slender_glass_Doha | slender_glass | Doha | film | 2.670 | 0.102 | 0.056 | 6.011 | 72.105 | 91.233 | 3.773 | 8.249 |
| slender_glass_Doha | slender_glass | Doha | new_glass | 1.030 | 0.105 | 0.056 | 7.935 | 71.086 | 78.103 | 5.697 | 10.173 |
| slender_glass_Dubai | slender_glass | Dubai | film | 2.670 | 0.102 | 0.056 | 6.264 | 72.850 | 94.179 | 4.026 | 8.502 |
| slender_glass_Dubai | slender_glass | Dubai | new_glass | 1.030 | 0.105 | 0.056 | 8.188 | 71.831 | 81.049 | 5.950 | 10.426 |
| slender_glass_Kuwait | slender_glass | Kuwait | film | 2.670 | 0.102 | 0.056 | 5.542 | 70.637 | 107.090 | 3.305 | 7.780 |
| slender_glass_Kuwait | slender_glass | Kuwait | new_glass | 1.030 | 0.105 | 0.056 | 7.466 | 69.618 | 93.960 | 5.228 | 9.704 |
| slender_glass_Muscat | slender_glass | Muscat | film | 2.670 | 0.102 | 0.056 | 6.278 | 74.317 | 62.589 | 4.040 | 8.516 |
| slender_glass_Muscat | slender_glass | Muscat | new_glass | 1.030 | 0.105 | 0.056 | 8.201 | 73.298 | 49.459 | 5.964 | 10.439 |
| slender_glass_Riyadh | slender_glass | Riyadh | film | 2.670 | 0.102 | 0.056 | 5.510 | 73.803 | 84.771 | 3.272 | 7.748 |
| slender_glass_Riyadh | slender_glass | Riyadh | new_glass | 1.030 | 0.105 | 0.056 | 7.434 | 72.784 | 71.640 | 5.196 | 9.672 |

## EnergyPlus confirmation (day4b_confirmation.csv)
| case | kind | climate | model_saving_pct | low90 | high90 | energyplus_saving_pct | inside | energyplus_DA300_3m | energyplus_unmet_new_h | energyplus_unmet_base_h |
|---|---|---|---|---|---|---|---|---|---|---|
| skynovax_Bahrain | film | today | 3.942 | 1.704 | 6.180 | 4.093 | True | 19.454 | 43.170 | 133.830 |
| skynovax_Bahrain | film | ssp585_2080 | 5.194 | 2.956 | 7.432 | 4.688 | True | 22.222 | 99.170 | 277.330 |
| skynovax_Bahrain | new_glass | today | 5.866 | 3.628 | 8.104 | 5.327 | True | 15.939 | 40.000 | 133.830 |
| skynovax_Doha | film | today | 4.002 | 1.764 | 6.240 | 4.064 | True | 19.943 | 53.500 | 247.500 |
| skynovax_Doha | film | ssp585_2080 | 5.202 | 2.964 | 7.440 | 4.828 | True | 21.801 | 106.670 | 795.500 |
| skynovax_Doha | new_glass | today | 5.926 | 3.688 | 8.164 | 5.320 | True | 16.580 | 50.330 | 247.500 |
| skynovax_Dubai | film | today | 4.255 | 2.017 | 6.492 | 4.656 | True | 20.852 | 52.670 | 152.830 |
| skynovax_Dubai | film | ssp585_2080 | 5.283 | 3.045 | 7.521 | 4.556 | True | 20.670 | 111.170 | 302.000 |
| skynovax_Dubai | new_glass | today | 6.178 | 3.940 | 8.416 | 6.159 | True | 18.276 | 46.330 | 152.830 |
| skynovax_Kuwait | film | today | 3.533 | 1.295 | 5.771 | 3.054 | True | 19.933 | 68.330 | 150.500 |
| skynovax_Kuwait | film | ssp585_2080 | 4.683 | 2.445 | 6.921 | 3.844 | True | 21.676 | 120.500 | 362.170 |
| skynovax_Kuwait | new_glass | today | 5.457 | 3.219 | 7.695 | 4.824 | True | 17.395 | 60.500 | 150.500 |
| skynovax_Muscat | film | today | 4.268 | 2.030 | 6.506 | 4.939 | True | 19.751 | 29.330 | 148.170 |
| skynovax_Muscat | film | ssp585_2080 | 5.437 | 3.199 | 7.675 | 6.106 | True | 22.979 | 68.000 | 208.330 |
| skynovax_Muscat | new_glass | today | 6.192 | 3.954 | 8.430 | 5.551 | True | 18.180 | 25.830 | 148.170 |
| skynovax_Riyadh | film | today | 3.501 | 1.263 | 5.739 | 3.402 | True | 20.000 | 36.330 | 131.500 |
| skynovax_Riyadh | film | ssp585_2080 | 4.665 | 2.427 | 6.903 | 4.607 | True | 21.370 | 90.170 | 315.330 |
| skynovax_Riyadh | new_glass | today | 5.425 | 3.187 | 7.663 | 4.810 | True | 17.874 | 30.330 | 131.500 |
| slender_glass_Bahrain | film | today | 5.952 | 3.714 | 8.190 | 3.060 | False | 29.971 | 31.000 | 161.000 |
| slender_glass_Bahrain | new_glass | today | 7.876 | 5.638 | 10.114 | 5.077 | False | 26.379 | 26.170 | 161.000 |
| slender_glass_Doha | film | today | 6.011 | 3.773 | 8.249 | 3.238 | False | 29.914 | 46.830 | 178.330 |
| slender_glass_Doha | new_glass | today | 7.935 | 5.697 | 10.173 | 4.979 | False | 26.475 | 35.830 | 178.330 |
| slender_glass_Dubai | film | today | 6.264 | 4.026 | 8.502 | 4.228 | True | 30.575 | 40.830 | 181.830 |
| slender_glass_Dubai | new_glass | today | 8.188 | 5.950 | 10.426 | 5.998 | True | 28.678 | 31.830 | 181.830 |
| slender_glass_Kuwait | film | today | 5.542 | 3.305 | 7.780 | 1.797 | False | 30.096 | 60.330 | 186.830 |
| slender_glass_Kuwait | new_glass | today | 7.466 | 5.228 | 9.704 | 5.357 | True | 27.375 | 47.670 | 186.830 |
| slender_glass_Muscat | film | today | 6.278 | 4.040 | 8.516 | 3.910 | False | 30.699 | 17.330 | 181.330 |
| slender_glass_Muscat | new_glass | today | 8.201 | 5.964 | 10.439 | 4.328 | False | 28.343 | 12.330 | 181.330 |
| slender_glass_Riyadh | film | today | 5.510 | 3.272 | 7.748 | 0.588 | False | 30.402 | 30.000 | 161.500 |
| slender_glass_Riyadh | new_glass | today | 7.434 | 5.196 | 9.672 | 3.535 | False | 28.448 | 21.500 | 161.500 |

## Confirmation check (day4b_confirmation_check.csv)
| designs | inside_90pct_interval_pct | must_reach | result |
|---|---|---|---|
| 30 | 70.000 | 85 | FAIL (EnergyPlus numbers reported, model flagged) |
