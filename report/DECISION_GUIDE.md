# Decision guide: window layer for existing Gulf office towers (draft)

Built only from EnergyPlus results (no learning model is used: none passed its pre-registered rules in Day 4B).
Script: report/make_decision_guide.py. Sources: Day4_Windows/results/day4a_products.csv, day4a_noreheat.csv,
day4a_powercut.csv, day4b_saving_summary.csv; Gap3_Measured/results/gap3_noreheat_summary.csv. All modelled, not measured.

**What to do, in one line: an exterior solar-control film that keeps daylight (or better glass when windows are replaced),
chosen for heat safety; expect a modest bill saving that depends on how the air-conditioning is run.**

Existing tower, double tinted glass, today's weather, air-conditioning kept at its existing size:

| Tower | City | Best film that keeps daylight | Saving % (reheat / cooling-only) | Likely payback, yr (US prices) | Best new glass (at replacement) | Power cut: C cooler with 3M Prestige 70 Exterior |
|---|---|---|---|---|---|---|
| Large floor plate (SkynovaX reference, 40 % glass) | Bahrain | 3M Prestige 40 Exterior | 3.0 / 3.0 | 11 | Guardian SN 40/23: 4.2 %, payback 29 yr | 3.6-3.7 |
| Large floor plate (SkynovaX reference, 40 % glass) | Doha | 3M Prestige 40 Exterior | 2.9 / 3.0 | 12 | Guardian SN 40/23: 4.2 %, payback 30 yr | 3.1-3.2 |
| Large floor plate (SkynovaX reference, 40 % glass) | Dubai | 3M Prestige 40 Exterior | 3.3 / 3.1 | 11 | Guardian SN 40/23: 4.8 %, payback 26 yr | 3.2 |
| Large floor plate (SkynovaX reference, 40 % glass) | Kuwait | 3M Prestige 40 Exterior | 2.4 / 2.7 | 15 | Guardian SN 40/23: 4.0 %, payback 32 yr | 3.7 |
| Large floor plate (SkynovaX reference, 40 % glass) | Muscat | 3M Prestige 40 Exterior | 3.5 / 3.2 | 11 | Guardian SN 40/23: 4.1 %, payback 32 yr | 3.0-3.5 |
| Large floor plate (SkynovaX reference, 40 % glass) | Riyadh | 3M Prestige 40 Exterior | 2.7 / 2.8 | 15 | Guardian SN 40/23: 3.9 %, payback 36 yr | 3.0 |
| Slender glass tower (60 % glass) | Bahrain | 3M Prestige 40 Exterior | 3.5 / 7.3 | 39 | Guardian SN 40/23: 5.7 %, payback 86 yr | not run |
| Slender glass tower (60 % glass) | Doha | 3M Prestige 40 Exterior | 3.7 / 7.3 | 38 | Guardian SN 40/23: 5.8 %, payback 87 yr | not run |
| Slender glass tower (60 % glass) | Dubai | 3M Prestige 40 Exterior | 4.4 / 7.4 | 32 | Guardian SN 40/23: 6.5 %, payback 79 yr | not run |
| Slender glass tower (60 % glass) | Kuwait | 3M Thinsulate CC75 | 3.3 / 4.6 | 39 | Guardian SN 40/23: 6.5 %, payback 77 yr | not run |
| Slender glass tower (60 % glass) | Muscat | 3M Prestige 40 Exterior | 4.3 / 7.6 | 34 | Guardian SN 40/23: 5.2 %, payback 102 yr | not run |
| Slender glass tower (60 % glass) | Riyadh | 3M Thinsulate CC75 | 2.9 / 4.3 | 47 | Guardian SN 40/23: 5.3 %, payback 101 yr | not run |

## Read this with the table
- Eligible films (daylight kept in all 12 cases): 3M Thinsulate CC75, 3M Ceramic 40, 3M Prestige 40 Exterior, 3M Prestige 70 (interior), 3M Prestige 70 Exterior. Left out because offices became too dark in some cases: NV25, S15X, SP18 (3M Night Vision 25, Silver 15 External, Silver P18).
- **Towers matched to measured Gulf energy use** save less (3M Prestige 40 Exterior, % of electricity, median and range of 6 cities):
  SkynovaX-type tower: 0.3 (0.2 to 0.5) with 24 h air-conditioning and electric reheat, 1.4 (1.4 to 1.6) with cooling-only boxes;
  slender glass tower: -0.1 (-1.3 to 0.4) and 5.3 (4.8 to 6.2).
  With more equipment instead of 24 h air-conditioning: about 1.2-3.4 % (Gap3_Measured/GAP3_REVIEW.md).
- **Other towers:** across 300 sampled tower cases (150 towers, today and one future climate), a physically possible window change saved 0.01-11.5 % (median 3.84 %) (Day 4B). A tower not like these two may fall anywhere in that range.
- **Heat safety** (the main reason): with the film, 0 of 96 future-climate cases run short of cooling for more than 300 h a year
  (40 without); in a power cut the hottest office is 3.0-5.1 C cooler across cities and climates (Day4_Windows/results/day4a_headlines.csv).
- **Prices** are US prices until Bahrain quotes arrive; paybacks may change. Payback is on electricity alone.
- **Weather-file timing** may make these savings about 2-5 % of their size smaller (WeatherTiming_Check/WEATHER_TIMING.md).
- Interior films save about half as much as exterior films (Day 4A).
