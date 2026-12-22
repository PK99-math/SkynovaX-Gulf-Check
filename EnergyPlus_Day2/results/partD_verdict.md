# Day 2 – Part D: verdict on the SkynovaX claims (EnergyPlus 26.2.0, MODELLED, Bahrain)

Built only from the Part A-C result files by scripts/make_day2_verdict.py.

## Claims

| claim | claimed | model_result | verdict |
|---|---|---|---|
| B4: coating cuts cooling electricity by 20-30 % | 20-30 % of cooling | 2.57 to 3.41 % (new coating on walls + roof, plus window film; new / existing tower) | FAILS (17% of the low end of the claim) |
| B4: coating saves 20.1-30.1 GWh/yr on the reference tower | 20.1-30.1 GWh/yr | walls 0.38 to 1.28; roof -0.01 to 0.14; walls+roof+window film 2.00 to 4.24 GWh/yr | FAILS (21% of the low end of the claim) |
| B3/B4 method: compare against a BLACK wall (absorptance 0.95) | 201-301 kWh per m2 facade | black -> coated walls: 1.12 GWh/yr = 11.2 kWh per m2 facade (1.5 % of cooling) | FAILS (6% of the low end of the claim); and real Gulf towers are not black (baseline 0.70) |
| D3: PCM takes 3.33-5.56 MW off the afternoon peak | -3.33 to -5.56 MW | change in summer 12-18 h demand: 0.01 to 0.04 MW (outer/inner, new/existing) | FAILS (no saving at all in the model) |
| D2/doc 03: 10-20 mm facade PCM stores 0.6-1.0 kWh/m2 | 0.6-1.0 kWh/m2 | 10 mm x 850 kg/m3 x 180 kJ/kg = 0.42 kWh/m2 (needs ~15-25 mm for 0.6-1.0) | PARTLY (capacity math is fine for 15-25 mm, but see next row) |
| PCM melts by day and refreezes at night (12-24 h recharge) | daily full cycle | SkynovaX tower, PCM outside insulation, May-Oct: full cycle on 1 % of wall-days, stuck liquid on 96 % | FAILS |
| Night purge refreezes the PCM when outdoor air <= setpoint - 2 C | works on most nights | Bahrain May-Oct: 0 of 184 nights ever reach 22 C; mean night minimum 28.4-33.4 C | FAILS in summer |
| Total SkynovaX saving 21.1-32.0 GWh/yr (doc 00 E2) | 21.1-32.0 GWh/yr | full stack (coating new + window film + PCM): 2.06 to 3.92 GWh/yr | FAILS (19% of the low end of the claim) |
| D3 on the hottest workday: PCM cuts the afternoon peak by 3.33-5.56 MW | 3.33-5.56 MW | PCM alone: -0.057 to +0.015 MW (negative = peak goes UP); full stack: 0.19 to 0.42 MW | FAILS |
| Doc 03: PCM buffers heat and delays it by 6-12 h (tested as: rooms stay cooler during a power cut) | noticeably cooler rooms | PCM changes the hottest room after 8 h by -0.1 to +0.1 C | FAILS (no measurable effect in summer: the PCM is already melted) |
| (not claimed, tested) Full SkynovaX stack makes a power cut safer | - | hottest room after 8 h -2.2 to -0.7 C; hours in heat-index Danger change by -1 to 0 | PARTLY (about 1-2 C cooler, almost all from the window film; rooms still reach dangerous heat) |

## Every layer over the 6 towers (min to max)

| layer | saving_pct_electricity_min | saving_pct_electricity_max | saving_pct_cooling_min | saving_pct_cooling_max | afternoon_peak_cut_pct_min | afternoon_peak_cut_pct_max | powercut_T_change_8h_min | powercut_T_change_8h_max |
|---|---|---|---|---|---|---|---|---|
| coat_walls_new | 0.36 | 1.26 | 0.72 | 1.97 | 0.03 | 0.92 | -0.3 | -0.1 |
| coat_walls_aged | 0.22 | 0.75 | 0.43 | 1.17 | 0.01 | 0.54 | nan | nan |
| coat_walls_ESW_new | 0.33 | 1.12 | 0.62 | 1.74 | 0.02 | 0.76 | nan | nan |
| coat_roof_new | 0.02 | 0.07 | 0.03 | 0.17 | -0.08 | 0.05 | 0.0 | 0.0 |
| coat_roof_aged | -0.01 | 0.05 | -0.01 | 0.09 | -0.01 | 0.04 | nan | nan |
| window_upgrade | 0.9 | 4.58 | 1.55 | 6.02 | 0.37 | 6.35 | -2.1 | -0.6 |
| pcm_outer | -0.15 | 0.03 | -0.07 | 0.05 | -0.1 | -0.01 | 0.0 | 0.1 |
| pcm_inner | -0.01 | 0.19 | -0.06 | 0.16 | 0.0 | 0.22 | -0.1 | 0.0 |
| full_stack_new | 1.48 | 4.98 | 2.66 | 7.87 | 0.46 | 7.31 | -2.2 | -0.7 |

## Power cut: heat index range (x1 = EnergyPlus default; x10 = moisture taken up by furniture and walls)

| tower | era | place | T_max_C | HI_max_x1_C | category_x1 | HI_max_x10_C | category_x10 | RH_max_x1 | RH_max_x10 |
|---|---|---|---|---|---|---|---|---|---|
| residential | existing | typical floor | 34.5 | 62.6 | Extreme danger | 39.3 | Extreme caution | 100.0 | 63.6 |
| residential | existing | top floor | 36.3 | 69.3 | Extreme danger | 54.9 | Extreme danger | 99.3 | 83.0 |
| residential | new | typical floor | 31.5 | 49.7 | Danger | 33.0 | Extreme caution | 100.0 | 55.7 |
| residential | new | top floor | 32.6 | 60.5 | Extreme danger | 42.1 | Danger | 100.0 | 78.6 |
| skynovax | existing | typical floor | 35.9 | 62.6 | Extreme danger | 36.3 | Extreme caution | 100.0 | 53.3 |
| skynovax | existing | top floor | 36.9 | 72.6 | Extreme danger | 40.9 | Danger | 100.0 | 67.7 |
| skynovax | new | typical floor | 32.8 | 48.6 | Danger | 31.3 | Caution | 100.0 | 50.5 |
| skynovax | new | top floor | 33.3 | 61.8 | Extreme danger | 33.1 | Extreme caution | 100.0 | 61.8 |
| slender_glass | existing | typical floor | 41.2 | 71.6 | Extreme danger | 42.9 | Danger | 100.0 | 48.9 |
| slender_glass | existing | top floor | 41.2 | 77.9 | Extreme danger | 47.0 | Danger | 100.0 | 63.7 |
| slender_glass | new | typical floor | 36.4 | 56.6 | Extreme danger | 35.2 | Extreme caution | 98.4 | 46.8 |
| slender_glass | new | top floor | 36.3 | 68.2 | Extreme danger | 36.6 | Extreme caution | 100.0 | 58.1 |
