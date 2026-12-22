# Day 2 – Part C: hottest-day peak and power cut

**MODELLED with EnergyPlus 26.2.0, not measured.**

Hottest workday in the Bahrain weather file: 07/16. Power cut 12:00-20:00: AC, fans, lights, plugs and lifts off; people stay inside.

## 1. Afternoon peak electricity (12:00-18:00) on the hottest workday (positive = lower peak)

| tower | era | layer | base_afternoon_peak_MW | peak_cut_MW | peak_cut_pct | peak_cut_W_per_m2_facade |
|---|---|---|---|---|---|---|
| residential | existing | coat_roof_aged | 1.947 | 0.001 | 0.04 | 0.04 |
| residential | existing | coat_roof_new | 1.947 | -0.002 | -0.08 | -0.08 |
| residential | existing | coat_walls_ESW_new | 1.947 | 0.015 | 0.74 | 0.79 |
| residential | existing | coat_walls_aged | 1.947 | 0.01 | 0.53 | 0.56 |
| residential | existing | coat_walls_new | 1.947 | 0.017 | 0.89 | 0.94 |
| residential | existing | full_stack_new | 1.947 | 0.142 | 7.31 | 7.72 |
| residential | existing | pcm_inner | 1.947 | 0.004 | 0.19 | 0.21 |
| residential | existing | pcm_outer | 1.947 | -0.001 | -0.03 | -0.03 |
| residential | existing | window_upgrade | 1.947 | 0.124 | 6.35 | 6.7 |
| residential | new | coat_roof_aged | 1.444 | 0 | 0 | 0 |
| residential | new | coat_roof_new | 1.444 | 0 | 0.02 | 0.01 |
| residential | new | coat_walls_ESW_new | 1.444 | 0.011 | 0.76 | 0.6 |
| residential | new | coat_walls_aged | 1.444 | 0.008 | 0.54 | 0.43 |
| residential | new | coat_walls_new | 1.444 | 0.013 | 0.92 | 0.72 |
| residential | new | full_stack_new | 1.444 | 0.091 | 6.27 | 4.92 |
| residential | new | pcm_inner | 1.444 | 0.003 | 0.22 | 0.17 |
| residential | new | pcm_outer | 1.444 | -0.001 | -0.1 | -0.08 |
| residential | new | window_upgrade | 1.444 | 0.078 | 5.42 | 4.25 |
| skynovax | existing | coat_roof_aged | 54.542 | 0.012 | 0.02 | 0.12 |
| skynovax | existing | coat_roof_new | 54.542 | 0.026 | 0.05 | 0.26 |
| skynovax | existing | coat_walls_ESW_new | 54.542 | 0.008 | 0.02 | 0.08 |
| skynovax | existing | coat_walls_aged | 54.542 | 0.01 | 0.02 | 0.1 |
| skynovax | existing | coat_walls_new | 54.542 | 0.017 | 0.03 | 0.17 |
| skynovax | existing | full_stack_new | 54.542 | 0.417 | 0.76 | 4.17 |
| skynovax | existing | pcm_inner | 54.542 | 0.015 | 0.03 | 0.15 |
| skynovax | existing | pcm_outer | 54.542 | -0.057 | -0.1 | -0.57 |
| skynovax | existing | window_upgrade | 54.542 | 0.349 | 0.64 | 3.49 |
| skynovax | new | black_walls | 41.468 | 0 | 0 | 0 |
| skynovax | new | coat_roof_aged | 41.468 | -0.002 | -0.01 | -0.02 |
| skynovax | new | coat_roof_new | 41.468 | 0.008 | 0.02 | 0.08 |
| skynovax | new | coat_walls_ESW_new | 41.468 | 0.011 | 0.03 | 0.11 |
| skynovax | new | coat_walls_aged | 41.468 | 0.006 | 0.01 | 0.06 |
| skynovax | new | coat_walls_new | 41.468 | 0.014 | 0.03 | 0.14 |
| skynovax | new | full_stack_new | 41.468 | 0.19 | 0.46 | 1.9 |
| skynovax | new | pcm_inner | 41.468 | 0 | 0 | 0 |
| skynovax | new | pcm_outer | 41.468 | -0.024 | -0.06 | -0.24 |
| skynovax | new | window_upgrade | 41.468 | 0.153 | 0.37 | 1.53 |
| slender_glass | existing | coat_roof_aged | 5.511 | 0.001 | 0.02 | 0.05 |
| slender_glass | existing | coat_roof_new | 5.511 | 0.003 | 0.05 | 0.09 |
| slender_glass | existing | coat_walls_ESW_new | 5.511 | 0.012 | 0.22 | 0.43 |
| slender_glass | existing | coat_walls_aged | 5.511 | 0.008 | 0.15 | 0.29 |
| slender_glass | existing | coat_walls_new | 5.511 | 0.014 | 0.25 | 0.48 |
| slender_glass | existing | full_stack_new | 5.511 | 0.171 | 3.1 | 6.09 |
| slender_glass | existing | pcm_inner | 5.511 | 0.009 | 0.16 | 0.31 |
| slender_glass | existing | pcm_outer | 5.511 | -0.004 | -0.07 | -0.14 |
| slender_glass | existing | window_upgrade | 5.511 | 0.154 | 2.8 | 5.51 |
| slender_glass | new | coat_roof_aged | 3.898 | 0 | 0 | -0.01 |
| slender_glass | new | coat_roof_new | 3.898 | 0.002 | 0.04 | 0.06 |
| slender_glass | new | coat_walls_ESW_new | 3.898 | 0.008 | 0.21 | 0.29 |
| slender_glass | new | coat_walls_aged | 3.898 | 0.006 | 0.16 | 0.22 |
| slender_glass | new | coat_walls_new | 3.898 | 0.009 | 0.22 | 0.3 |
| slender_glass | new | full_stack_new | 3.898 | 0.073 | 1.88 | 2.61 |
| slender_glass | new | pcm_inner | 3.898 | 0.002 | 0.05 | 0.07 |
| slender_glass | new | pcm_outer | 3.898 | 0 | -0.01 | -0.01 |
| slender_glass | new | window_upgrade | 3.898 | 0.072 | 1.84 | 2.56 |

Doc 00 D3 claims the PCM alone takes 3.33-5.56 MW off the afternoon peak of the SkynovaX tower.

## 2. Power cut, no SkynovaX: hottest room (operative temperature, C; heat index max, C)

| tower | era | place | T_before | T_after_2h | T_after_4h | T_after_8h | T_max | HI_max | HI_category | h_danger_or_worse | RH_max |
|---|---|---|---|---|---|---|---|---|---|---|---|
| residential | existing | typical floor | 25.8 | 30 | 32.9 | 33.5 | 34.5 | 62.6 | Extreme danger | 7 | 100 |
| residential | existing | top floor | 26 | 32.7 | 35.3 | 34.7 | 36.3 | 69.3 | Extreme danger | 8 | 99.3 |
| residential | existing | typical floor core | 24.8 | 25.4 | 25.9 | 26.7 | 26.7 | 26.5 | Safe | 0 | 39.2 |
| residential | new | typical floor | 25.5 | 28.5 | 30.5 | 30.9 | 31.5 | 49.7 | Danger | 5 | 100 |
| residential | new | top floor | 25.6 | 30.1 | 31.9 | 31.6 | 32.6 | 60.5 | Extreme danger | 7 | 100 |
| residential | new | typical floor core | 24.8 | 25.3 | 25.6 | 26.2 | 26.2 | 25.8 | Safe | 0 | 39.2 |
| skynovax | existing | typical floor | 24.6 | 29.7 | 34 | 33.7 | 35.9 | 62.6 | Extreme danger | 6 | 100 |
| skynovax | existing | top floor | 24.9 | 31.3 | 35.3 | 34.4 | 36.9 | 72.6 | Extreme danger | 7 | 100 |
| skynovax | existing | typical floor core | 21.6 | 22.4 | 22.7 | 22.7 | 22.9 | 23.4 | Safe | 0 | 75.7 |
| skynovax | new | typical floor | 25.4 | 28.9 | 31.6 | 31.3 | 32.8 | 48.6 | Danger | 5 | 100 |
| skynovax | new | top floor | 25.6 | 29.9 | 32.4 | 31.6 | 33.3 | 61.8 | Extreme danger | 6 | 100 |
| skynovax | new | typical floor core | 22.5 | 23 | 23.3 | 23.2 | 23.4 | 24 | Safe | 0 | 77.7 |
| slender_glass | existing | typical floor | 25.1 | 32 | 38.5 | 37.5 | 41.2 | 71.6 | Extreme danger | 6 | 100 |
| slender_glass | existing | top floor | 25.4 | 33.3 | 39.3 | 37.1 | 41.2 | 77.9 | Extreme danger | 7 | 100 |
| slender_glass | existing | typical floor core | 22.2 | 23.3 | 24 | 24.7 | 24.7 | 25.1 | Safe | 0 | 68.8 |
| slender_glass | new | typical floor | 25.8 | 30.7 | 34.7 | 34 | 36.4 | 56.6 | Extreme danger | 5 | 98.4 |
| slender_glass | new | top floor | 26 | 31.5 | 35.1 | 33.6 | 36.3 | 68.2 | Extreme danger | 7 | 100 |
| slender_glass | new | typical floor core | 23.5 | 24.2 | 24.7 | 25.2 | 25.2 | 25.7 | Safe | 0 | 71.6 |

## 3. What each SkynovaX layer changes during the cut (typical floor, hottest room; negative = cooler)

| tower | era | layer | change_T_after_4h | change_T_after_8h | change_HI_max | change_h_danger |
|---|---|---|---|---|---|---|
| residential | existing | check_humidity_cap10 | 0 | -0.1 | -23.3 | -7 |
| residential | existing | coat_roof_new | 0 | 0 | 0 | 0 |
| residential | existing | coat_walls_new | 0 | -0.3 | -0.2 | 0 |
| residential | existing | full_stack_new | -1 | -1.2 | -2.3 | 0 |
| residential | existing | pcm_inner | -0.1 | -0.1 | -0.2 | 0 |
| residential | existing | pcm_outer | 0.1 | 0 | 0.1 | 0 |
| residential | existing | window_upgrade | -0.9 | -1 | -2.1 | 0 |
| residential | new | check_humidity_cap10 | 0 | 0 | -16.7 | -5 |
| residential | new | coat_roof_new | 0 | 0 | 0 | 0 |
| residential | new | coat_walls_new | -0.1 | -0.2 | -0.3 | 0 |
| residential | new | full_stack_new | -0.7 | -0.7 | -1.9 | 0 |
| residential | new | pcm_inner | -0.1 | -0.1 | -0.3 | 0 |
| residential | new | pcm_outer | 0 | 0 | 0.1 | 0 |
| residential | new | window_upgrade | -0.6 | -0.6 | -1.8 | 0 |
| skynovax | existing | check_humidity_cap10 | -0.9 | -0.7 | -26.3 | -6 |
| skynovax | existing | coat_roof_new | 0 | 0 | 0 | 0 |
| skynovax | existing | coat_walls_new | -0.1 | -0.2 | -0.2 | 0 |
| skynovax | existing | full_stack_new | -1.6 | -1.6 | -3.9 | 0 |
| skynovax | existing | pcm_inner | -0.3 | -0.1 | -0.4 | 0 |
| skynovax | existing | pcm_outer | 0 | 0.1 | 0.2 | 0 |
| skynovax | existing | window_upgrade | -1.5 | -1.4 | -3.6 | 0 |
| skynovax | new | check_humidity_cap10 | -1.6 | -1.4 | -17.3 | -5 |
| skynovax | new | coat_roof_new | 0 | 0 | 0 | 0 |
| skynovax | new | coat_walls_new | 0 | -0.1 | -0.1 | 0 |
| skynovax | new | full_stack_new | -0.9 | -0.9 | -2.3 | -1 |
| skynovax | new | pcm_inner | -0.2 | -0.1 | -0.3 | 0 |
| skynovax | new | pcm_outer | 0 | 0.1 | 0.2 | 0 |
| skynovax | new | window_upgrade | -0.8 | -0.8 | -2.1 | -1 |
| slender_glass | existing | check_humidity_cap10 | -0.8 | -0.7 | -28.7 | -3 |
| slender_glass | existing | coat_roof_new | 0 | 0 | 0 | 0 |
| slender_glass | existing | coat_walls_new | -0.1 | -0.2 | -0.2 | 0 |
| slender_glass | existing | full_stack_new | -2.4 | -2.2 | -4 | 0 |
| slender_glass | existing | pcm_inner | -0.3 | -0.1 | -0.3 | 0 |
| slender_glass | existing | pcm_outer | 0.1 | 0.1 | 0.2 | 0 |
| slender_glass | existing | window_upgrade | -2.3 | -2.1 | -4 | 0 |
| slender_glass | new | check_humidity_cap10 | -1.6 | -1.5 | -21.4 | -5 |
| slender_glass | new | coat_roof_new | 0 | 0 | 0 | 0 |
| slender_glass | new | coat_walls_new | 0 | -0.1 | -0.2 | 0 |
| slender_glass | new | full_stack_new | -1.2 | -1.2 | -2.9 | 0 |
| slender_glass | new | pcm_inner | -0.1 | 0 | -0.3 | 0 |
| slender_glass | new | pcm_outer | 0.1 | 0.1 | 0.1 | 0 |
| slender_glass | new | window_upgrade | -1.2 | -1.2 | -2.9 | 0 |

## Limits

- Modelled, not measured. One hot day from a typical weather year; a real heatwave can be hotter (see future weather later).
- People are assumed to stay inside with windows closed (sealed tower). No backup generator.
- Heat index depends on room humidity; EnergyPlus ignores moisture taken up by furniture and walls by default.
  The "check_humidity_cap10" rows show the effect of 10x moisture buffering: use the temperature results as the main result.
- Hourly averages: "after 2 h" = average of the 2nd hour of the cut.
