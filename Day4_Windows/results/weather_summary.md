# Day 4A - weather checks

Script: `scripts/check_weather.py`. Data: TMYx 2011-2025 (climate.onebuilding.org) and Future Weather Generator (CMIP6 ensemble) files already in `EnergyPlus_Day1/`.

## 1. Design days (sizing)

All 14 design days found in every city: **True**

| city | clg_04pct_DB_C | clg_04pct_WB_C | htg_99_6pct_DB_C | ddy_vs_epw_location_km | design_DB_above_chiller_curve_limit |
|---|---|---|---|---|---|
| Bahrain | 41.70 | 31.30 | 12.60 | 0.39 | no |
| Doha | 44.70 | 31.30 | 12.60 | 0.51 | no |
| Dubai | 43.50 | 30.50 | 14.10 | 0.69 | no |
| Kuwait | 48.30 | 29.00 | 4.30 | 0.35 | YES |
| Muscat | 42.50 | 30.90 | 15.50 | 0.21 | no |
| Riyadh | 45.00 | 21.80 | 4.70 | 0.24 | no |

## 2. Weather file health

60 files read; files with != 8760 hours or missing-value codes: **0**

## 3. Future Weather Generator present-day file minus TMYx (criticism R4)

| city | comparison | DNI_kWh_m2 | DHI_kWh_m2 | mean_sky_IR_W_m2 | mean_DB_C | JJA_mean_DB_C | JJA_mean_daily_max_C | max_DB_C | mean_dewpoint_C | JJA_mean_w_g_per_kg | CDD18_3 | GHI_kWh_m2 | hours_above_46_11C |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bahrain | FWG present-day minus TMYx 2011-2025 | -258.97 | 250.92 | 55.39 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0 |
| Doha | FWG present-day minus TMYx 2011-2025 | -199.53 | 214.59 | 47.72 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 |
| Dubai | FWG present-day minus TMYx 2011-2025 | -251.62 | 213.50 | 40.65 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.01 | 0.00 | 0.00 | 0 |
| Kuwait | FWG present-day minus TMYx 2011-2025 | -211.15 | 198.24 | 35.39 | 0.00 | 0.00 | 0.00 | 0.00 | 0.03 | 0.01 | 0.00 | 0.00 | 0 |
| Muscat | FWG present-day minus TMYx 2011-2025 | -262.86 | 251.29 | 42.61 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0 |
| Riyadh | FWG present-day minus TMYx 2011-2025 | -137.45 | 156.65 | 11.63 | 0.00 | 0.00 | 0.00 | 0.00 | 0.03 | 0.01 | 0.00 | 0.00 | 0 |

Positive = the FWG present-day file is higher than TMYx. Its temperatures and humidity are the same as TMYx, but FWG re-processes the sun (it reads the hour labels as hour-ends and splits global sun into direct and diffuse with its own model) and re-computes the sky infrared. So even with NO climate change the FWG files have different direct sun, diffuse sun and night-sky radiation. Consequence for Day 4: the effect of climate change is measured as (FWG future - FWG present-day), never as (FWG future - TMYx); and the window-film saving is reported for both TMYx and FWG present-day as a check of how much the sun-splitting method matters.

## 3b. The real cause of "future files run hot": baseline mismatch

FWG adds the CMIP6 warming measured from **1985-2014** to our TMYx **2011-2025** file and says so in its own manifests ("periodRelationship: MISMATCH, climateSignalRebased: False"). Part of that warming is already in TMYx. Estimated share: 0.363 of the 2050s warming (linear interpolation, ASSUMPTION). Day 4 reports future energy results raw AND rebased (climate effect scaled by energy_scale_factor).

| city | climate | warming_vs_1985_2014_C | model_spread_sd_C | warming_in_file_C | check_file_minus_requested_C | warming_already_in_TMYx_C | rebased_warming_vs_today_C | energy_scale_factor | future_minus_today_DNI_pct | future_minus_today_DHI_pct | future_minus_today_GHI_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Bahrain | ssp126_2050 | 1.608 | 0.476 | 1.608 | -0.000 | 0.730 | 0.878 | 0.546 | -9.505 | 48.340 | 0.565 |
| Bahrain | ssp245_2050 | 1.851 | 0.469 | 1.850 | -0.000 | 0.730 | 1.121 | 0.605 | -11.974 | 51.390 | -0.670 |
| Bahrain | ssp370_2050 | 2.107 | 0.514 | 2.111 | 0.004 | 0.730 | 1.377 | 0.653 | -16.306 | 56.852 | -2.798 |
| Bahrain | ssp585_2050 | 2.486 | 0.600 | 2.489 | 0.003 | 0.730 | 1.756 | 0.706 | -12.557 | 52.179 | -0.976 |
| Bahrain | ssp126_2080 | 1.718 | 0.541 | 1.717 | -0.001 | 0.730 | 0.988 | 0.575 | -7.999 | 46.638 | 1.324 |
| Bahrain | ssp245_2080 | 2.714 | 0.619 | 2.711 | -0.004 | 0.730 | 1.984 | 0.731 | -10.568 | 49.794 | 0.022 |
| Bahrain | ssp370_2080 | 3.686 | 0.803 | 3.687 | 0.001 | 0.730 | 2.955 | 0.802 | -17.254 | 58.267 | -3.268 |
| Bahrain | ssp585_2080 | 4.611 | 1.032 | 4.611 | -0.000 | 0.730 | 3.881 | 0.842 | -13.488 | 53.645 | -1.445 |
| Doha | ssp126_2050 | 1.612 | 0.475 | 1.612 | 0.000 | 0.737 | 0.875 | 0.543 | -7.312 | 38.926 | 0.451 |
| Doha | ssp245_2050 | 1.866 | 0.490 | 1.867 | 0.001 | 0.737 | 1.129 | 0.605 | -9.857 | 41.811 | -0.834 |
| Doha | ssp370_2050 | 2.135 | 0.563 | 2.133 | -0.002 | 0.737 | 1.398 | 0.655 | -14.066 | 46.743 | -2.896 |
| Doha | ssp585_2050 | 2.513 | 0.646 | 2.515 | 0.003 | 0.737 | 1.776 | 0.707 | -10.464 | 42.558 | -1.157 |
| Doha | ssp126_2080 | 1.713 | 0.542 | 1.716 | 0.003 | 0.737 | 0.976 | 0.570 | -5.916 | 37.491 | 1.155 |
| Doha | ssp245_2080 | 2.734 | 0.641 | 2.736 | 0.002 | 0.737 | 1.997 | 0.730 | -8.490 | 40.398 | -0.149 |
| Doha | ssp370_2080 | 3.745 | 0.882 | 3.744 | -0.001 | 0.737 | 3.008 | 0.803 | -15.034 | 48.074 | -3.368 |
| Doha | ssp585_2080 | 4.681 | 1.114 | 4.681 | 0.000 | 0.737 | 3.944 | 0.843 | -11.521 | 44.049 | -1.681 |
| Dubai | ssp126_2050 | 1.531 | 0.466 | 1.534 | 0.003 | 0.704 | 0.827 | 0.540 | -9.405 | 39.091 | 0.385 |
| Dubai | ssp245_2050 | 1.790 | 0.495 | 1.792 | 0.002 | 0.704 | 1.086 | 0.607 | -11.851 | 41.865 | -0.873 |
| Dubai | ssp370_2050 | 2.037 | 0.590 | 2.033 | -0.003 | 0.704 | 1.332 | 0.654 | -15.816 | 46.563 | -2.847 |
| Dubai | ssp585_2050 | 2.409 | 0.655 | 2.407 | -0.002 | 0.704 | 1.704 | 0.708 | -12.619 | 42.851 | -1.277 |
| Dubai | ssp126_2080 | 1.631 | 0.517 | 1.629 | -0.002 | 0.704 | 0.927 | 0.568 | -8.044 | 37.637 | 1.097 |
| Dubai | ssp245_2080 | 2.641 | 0.661 | 2.637 | -0.004 | 0.704 | 1.936 | 0.733 | -10.682 | 40.732 | -0.270 |
| Dubai | ssp370_2080 | 3.623 | 0.924 | 3.624 | 0.001 | 0.704 | 2.918 | 0.806 | -16.697 | 47.808 | -3.293 |
| Dubai | ssp585_2080 | 4.517 | 1.151 | 4.518 | 0.000 | 0.704 | 3.813 | 0.844 | -13.615 | 44.262 | -1.772 |
| Kuwait | ssp126_2050 | 1.807 | 0.556 | 1.802 | -0.005 | 0.826 | 0.981 | 0.543 | -7.402 | 37.471 | 0.630 |
| Kuwait | ssp245_2050 | 2.099 | 0.579 | 2.099 | -0.000 | 0.826 | 1.274 | 0.607 | -9.418 | 39.588 | -0.460 |
| Kuwait | ssp370_2050 | 2.366 | 0.637 | 2.358 | -0.008 | 0.826 | 1.541 | 0.651 | -13.782 | 44.578 | -2.693 |
| Kuwait | ssp585_2050 | 2.832 | 0.760 | 2.833 | 0.001 | 0.826 | 2.007 | 0.708 | -10.014 | 40.325 | -0.784 |
| Kuwait | ssp126_2080 | 1.940 | 0.654 | 1.943 | 0.002 | 0.826 | 1.115 | 0.574 | -6.100 | 36.267 | 1.351 |
| Kuwait | ssp245_2080 | 3.109 | 0.760 | 3.112 | 0.003 | 0.826 | 2.283 | 0.734 | -8.101 | 38.296 | 0.230 |
| Kuwait | ssp370_2080 | 4.184 | 1.010 | 4.185 | 0.001 | 0.826 | 3.358 | 0.803 | -14.657 | 45.844 | -3.145 |
| Kuwait | ssp585_2080 | 5.298 | 1.290 | 5.293 | -0.006 | 0.826 | 4.473 | 0.844 | -10.603 | 41.236 | -1.106 |
| Muscat | ssp126_2050 | 1.380 | 0.407 | 1.380 | -0.000 | 0.642 | 0.738 | 0.535 | -10.423 | 48.192 | 0.132 |
| Muscat | ssp245_2050 | 1.645 | 0.405 | 1.646 | 0.000 | 0.642 | 1.003 | 0.610 | -12.983 | 51.218 | -1.158 |
| Muscat | ssp370_2050 | 1.854 | 0.489 | 1.854 | 0.001 | 0.642 | 1.212 | 0.654 | -16.432 | 55.331 | -2.892 |
| Muscat | ssp585_2050 | 2.201 | 0.519 | 2.200 | -0.000 | 0.642 | 1.559 | 0.708 | -13.698 | 52.155 | -1.523 |
| Muscat | ssp126_2080 | 1.505 | 0.476 | 1.506 | 0.001 | 0.642 | 0.863 | 0.573 | -9.290 | 46.946 | 0.724 |
| Muscat | ssp245_2080 | 2.427 | 0.552 | 2.425 | -0.002 | 0.642 | 1.785 | 0.735 | -12.218 | 50.415 | -0.761 |
| Muscat | ssp370_2080 | 3.343 | 0.774 | 3.346 | 0.002 | 0.642 | 2.701 | 0.808 | -17.693 | 56.999 | -3.515 |
| Muscat | ssp585_2080 | 4.185 | 0.939 | 4.183 | -0.002 | 0.642 | 3.543 | 0.847 | -14.900 | 53.772 | -2.128 |
| Riyadh | ssp126_2050 | 1.924 | 0.573 | 1.925 | 0.000 | 0.904 | 1.020 | 0.530 | -5.069 | 27.530 | 0.211 |
| Riyadh | ssp245_2050 | 2.299 | 0.625 | 2.298 | -0.001 | 0.904 | 1.395 | 0.607 | -7.184 | 29.486 | -0.963 |
| Riyadh | ssp370_2050 | 2.657 | 0.695 | 2.657 | 0.000 | 0.904 | 1.753 | 0.660 | -10.929 | 33.360 | -2.935 |
| Riyadh | ssp585_2050 | 3.088 | 0.786 | 3.089 | 0.000 | 0.904 | 2.184 | 0.707 | -7.711 | 30.093 | -1.267 |
| Riyadh | ssp126_2080 | 2.054 | 0.690 | 2.052 | -0.002 | 0.904 | 1.150 | 0.560 | -3.931 | 26.565 | 0.853 |
| Riyadh | ssp245_2080 | 3.350 | 0.781 | 3.348 | -0.002 | 0.904 | 2.446 | 0.730 | -6.148 | 28.566 | -0.403 |
| Riyadh | ssp370_2080 | 4.667 | 1.079 | 4.667 | 0.001 | 0.904 | 3.763 | 0.806 | -12.164 | 34.879 | -3.567 |
| Riyadh | ssp585_2080 | 5.807 | 1.331 | 5.807 | 0.000 | 0.904 | 4.903 | 0.844 | -8.719 | 31.228 | -1.808 |

check_file_minus_requested_C should be close to 0 (the file contains the warming the models asked for). DNI/DHI columns show how much the future files change the direct and diffuse sun; this changes window-film results and is reported, not corrected.

## 4. Hours above the chiller curve limit (46.11 C)

Above 46.11 C EnergyPlus holds the chiller capacity and efficiency at their 46.11 C values, so results for those hours are **optimistic** (real chillers lose more capacity and efficiency, or trip). Count per file:

| city | today | fwg_present | ssp126_2050 | ssp245_2050 | ssp370_2050 | ssp585_2050 | ssp126_2080 | ssp245_2080 | ssp370_2080 | ssp585_2080 |
|---|---|---|---|---|---|---|---|---|---|---|
| Bahrain | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 2 | 11 | 33 |
| Doha | 5 | 5 | 55 | 57 | 75 | 95 | 57 | 101 | 171 | 273 |
| Dubai | 1 | 1 | 20 | 20 | 22 | 56 | 20 | 58 | 97 | 162 |
| Kuwait | 158 | 158 | 482 | 612 | 640 | 727 | 605 | 793 | 979 | 1171 |
| Muscat | 0 | 0 | 5 | 5 | 5 | 8 | 6 | 11 | 17 | 23 |
| Riyadh | 0 | 0 | 88 | 153 | 175 | 346 | 145 | 361 | 610 | 866 |
