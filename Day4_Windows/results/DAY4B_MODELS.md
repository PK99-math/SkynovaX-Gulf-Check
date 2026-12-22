# Day 4B sitting 1 - learning models (written by analyse_day4b.py; every number is in a csv beside this file)

Training data: 372 Day 4B Latin Hypercube pairs (186 buildings) + 444 Day 4A pairs. Pass/fail judged on held-out Day 4B buildings only: grouped 5-fold cross-validation repeated 3 times (every building tested 3 times), mean over repeats. All energy numbers are MODELLED (EnergyPlus), not measured.

Adopted model, 95 % bootstrap interval (1,000 resamples of buildings): mean error 0.899-1.122 points, R2 0.710-0.804. Day 4A pairs held out (reported apart): mean error 0.797, R2 0.561.

## Pre-registered checks (DAY4_PLAN.md 8.4)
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

## Every model (saving, % points)
| model | kind | hybrid | cv_MAE | cv_MAE_best_repeat | cv_MAE_worst_repeat | cv_R2 | cv_R2_worst_repeat | cv_max_err | loco_MAE | loco_R2 | viol_R1_pct_points | viol_R1_steps | viol_R2_pct_points | viol_R2_steps |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mean | mean | False | 2.209 | 2.203 | 2.215 | -0.034 | -0.037 | 7.970 | 2.208 | -0.028 |  |  |  |  |
| linear | linear | False | 1.011 | 1.003 | 1.024 | 0.762 | 0.754 | 4.740 | 1.022 | 0.758 | 0.000 | 0.000 | 0.000 | 0.000 |
| linear_hybrid | linear | True | 1.117 | 1.101 | 1.129 | 0.738 | 0.731 | 6.032 | 1.097 | 0.745 | 0.000 | 0.000 | 0.000 | 0.000 |
| gbm | gbm | False | 1.010 | 0.989 | 1.045 | 0.746 | 0.730 | 6.108 | 0.972 | 0.761 | 20.000 | 46.000 | 13.000 | 33.000 |
| gbm_hybrid | gbm | True | 0.746 | 0.717 | 0.782 | 0.823 | 0.817 | 6.401 | 0.776 | 0.807 | 7.000 | 15.000 | 9.000 | 18.000 |
| gbm_mono | gbm_mono | False | 1.008 | 0.983 | 1.047 | 0.753 | 0.734 | 5.312 | 0.950 | 0.774 | 0.000 | 0.000 | 0.000 | 0.000 |
| gbm_mono_hybrid | gbm_mono | True | 0.763 | 0.726 | 0.797 | 0.830 | 0.817 | 6.633 | 0.794 | 0.808 | 0.000 | 0.000 | 0.000 | 0.000 |
| nn | nn | False | 0.811 | 0.797 | 0.823 | 0.845 | 0.839 | 3.997 | 0.829 | 0.826 | 0.000 | 0.000 | 1.500 | 8.000 |
| nn_hybrid | nn | True | 0.636 | 0.622 | 0.658 | 0.899 | 0.892 | 4.818 | 0.659 | 0.885 | 0.000 | 0.000 | 0.500 | 1.000 |
| gp | gp | False | 0.409 | 0.386 | 0.427 | 0.957 | 0.953 | 2.537 | 0.579 | 0.919 | 4.500 | 14.000 | 10.500 | 81.000 |
| gp_hybrid | gp | True | 0.447 | 0.423 | 0.469 | 0.950 | 0.946 | 3.298 | 0.628 | 0.905 | 4.500 | 13.000 | 11.500 | 95.000 |

## Adoption steps
- linear: hybrid LOCO MAE 1.097 vs pure 1.022 -> pure kept (rule: >= 10 % less)
- gbm: hybrid LOCO MAE 0.776 vs pure 0.972 -> hybrid kept (rule: >= 10 % less)
- gbm_mono: hybrid LOCO MAE 0.794 vs pure 0.950 -> hybrid kept (rule: >= 10 % less)
- nn: hybrid LOCO MAE 0.659 vs pure 0.829 -> hybrid kept (rule: >= 10 % less)
- gp: hybrid LOCO MAE 0.628 vs pure 0.579 -> pure kept (rule: >= 10 % less)
- gp breaks physics rules (95 steps) -> constrained model adopted (rule U2)
- gbm_mono_hybrid is not >= 30 % better than linear (0.763 vs 1.011) -> simpler (linear) model used
- ADOPTED: linear

## Leave-one-city-out, adopted model
| city | MAE | R2 | max_err | n |
|---|---|---|---|---|
| Bahrain | 1.237 | 0.738 | 3.625 | 64 |
| Doha | 0.991 | 0.787 | 4.125 | 58 |
| Dubai | 1.105 | 0.796 | 2.988 | 60 |
| Kuwait | 0.977 | 0.626 | 4.654 | 62 |
| Muscat | 0.865 | 0.787 | 2.569 | 64 |
| Riyadh | 0.956 | 0.728 | 4.747 | 64 |

## 90 % prediction intervals: coverage 91.0 %, half-width 2.24 points

## Learning curve, adopted model
| fraction | lhs_buildings | MAE | n_predictions |
|---|---|---|---|
| 0.250 | 37 | 1.372 | 1116 |
| 0.500 | 74 | 1.178 | 1116 |
| 0.750 | 112 | 1.074 | 1116 |
| 1.000 | 149 | 1.011 | 1116 |

## Other outputs (no pre-registered rule; reported only)
| target | meaning | cv_MAE | cv_R2 | range_low | range_high |
|---|---|---|---|---|---|
| unmet_new_h | cooling hours not met with the new glass (resilience) | 18.629 | 0.805 | 13.830 | 531.830 |
| peak_cut_pct | summer-afternoon demand cut, % | 1.494 | 0.826 | -0.021 | 21.201 |
| DA300_3m_new | daylight at 3 m, % of work hours >= 300 lux | 10.872 | 0.406 | 4.531 | 98.582 |
| DGI_median_new | median glare index | 1.047 | 0.849 | 0.000 | 16.534 |

## Day 3 check set (out of domain: new self-sized towers, dimming on, coatings in the stack): MAE 1.64 points, R2 -0.27 - context only
