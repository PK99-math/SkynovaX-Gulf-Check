# Day 4A step 2 - check runs

Runs: 10, errors: 0

## Reproducibility (new city code path vs Day 3)

| run | Day 4 kWh | Day 3 kWh | difference % | pass (<0.01 %) |
|---|---|---|---|---|
| d4chk_R1_bahrain_skynovax | 138,016,044 | 138,016,044 | +0.0000 | PASS |
| d4chk_R2_bahrain_residential | 5,365,947 | 5,365,947 | +0.0000 | PASS |

## All check runs

| name | city | climate | EUI_kWh_m2 | unmet_occ_cooling_h | cool_sizing | DA300 | UDI_100_2000 | UDI_over2000 | DGI_over22 | max_indoor_C | summer_aft_MW | runtime_s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| d4chk_C_riyadh_skynovax | Riyadh | today | 110.51 | 99.17 | 1.15 | 94.21 | 71.27 | 25.23 | 12.08 | 27.46 | 20.96 | 105.50 |
| d4chk_F2_bahrain_skynovax_ssp585_2080 | Bahrain | ssp585_2080 | 163.83 | 195.00 | 1.15 | 92.78 | 65.85 | 30.40 | 11.60 | 27.52 | 36.09 | 125.20 |
| d4chk_R1_bahrain_skynovax | Bahrain | today | 135.26 | 101.17 | 1.15 | 91.35 | 69.90 | 24.55 | 11.52 | 27.22 | 29.07 | 125.30 |
| d4chk_F1_bahrain_skynovax_fwgpresent | Bahrain | fwg_present | 137.09 | 109.00 | 1.15 | 92.78 | 67.28 | 28.95 | 11.60 | 27.33 | 29.17 | 125.30 |
| d4chk_C_doha_skynovax | Doha | today | 130.54 | 114.00 | 1.15 | 91.23 | 69.99 | 24.30 | 11.01 | 27.49 | 25.08 | 143.40 |
| d4chk_C_muscat_skynovax | Muscat | today | 125.20 | 111.00 | 1.15 | 95.80 | 73.55 | 24.12 | 11.90 | 27.09 | 22.89 | 145.10 |
| d4chk_C_dubai_skynovax | Dubai | today | 129.70 | 134.83 | 1.15 | 94.70 | 72.68 | 25.03 | 12.59 | 27.38 | 24.02 | 145.30 |
| d4chk_R2_bahrain_residential | Bahrain | today | 103.51 | 141.00 | 1.15 |  |  |  |  | 28.18 | 1.12 | 148.30 |
| d4chk_C_kuwait_skynovax | Kuwait | today | 123.42 | 127.00 | 1.15 | 92.63 | 70.63 | 24.66 | 13.66 | 27.51 | 25.17 | 158.00 |
| d4chk_S1_residential_sample3_rule | Bahrain | today | 114.92 | 138.33 | 1.35 |  |  |  |  | 26.78 | 1.34 | 228.70 |

EUI = site electricity per m2 of floor. DA300 = % of occupied daylight hours with >= 300 lux at the middle-floor sensors; UDI = useful daylight 100-2000 lux; DGI_over22 = % of hours with discomfort glare above the limit.
