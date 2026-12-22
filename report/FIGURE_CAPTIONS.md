# Figure captions (draft, 16 Dec 2026) - figures made by `report/make_figures.py` from committed result files

**Figure 1. Every checkable SkynovaX claim, rated.** 107 claims from the design documents, rated RIGHT, PARTLY, WRONG or NOT
TESTED by a rule saved before any rating (Gap4_Check/CLAIMS_RULE.md); counts per layer. NOT TESTED means this study has no
evidence either way (mostly properties of materials that were never made), not that the claim is false. Data:
Gap4_Check/results/claims_table.csv.

**Figure 2. How far the headline claims are from the model.** For 11 headline numbers, how many times the claim is more
optimistic than the modelled likely value (log scale; for the payback claim, how many times too short). Claims within the
claimed range would sit at 1; the rule rates anything beyond 5 as WRONG. PCM peak-cut claims are not shown: the model gives
no measurable effect, so no ratio can be drawn. Modelled values, not measurements. Data: Gap4_Check/results/claims_table.csv.

**Figure 3. Real window products on existing office towers.** Saving in % of the whole building's electricity, for 8 3M
films on double tinted glass and 2 Guardian new-glass units; dot = median, line = range over 2 towers x 6 Gulf cities
(n = 12 per product), today's weather, air-conditioning kept at its existing size. Open markers: offices too dark (daylight
of 300 lux at 3 m from the window in less than half of working hours) in some of the 12 cases. Values from manufacturer
data sheets (typical, not specification limits). Data: Day4_Windows/results/day4a_product_ranking.csv.

**Figure 4. Is the film saving robust?** 3M Prestige 40 Exterior, median and range over 6 cities. "As built" is the Day 4A
model; the other rows are the same towers changed to match measured Gulf office energy use (about 250 kWh/m2 per year, or
higher), either by adding equipment or by running the air-conditioning 24 hours a day, with electric reheat (US baseline)
or cooling-only air boxes. The slender tower's "more equipment, ~250" row is the Day 4A model itself, which already
matched 250 with no change. Cooling-only rows leave rooms too cold for many hours (an upper bound). Data:
Gap3_Measured/results/gap3_summary.csv, gap3_noreheat_summary.csv.

**Figure 5. Heat safety: the film's strongest case.** (a) 96 future-climate cases (6 cities x 8 climate scenarios for the
2050s and 2080s x 2 towers) with the air-conditioning sized for today: occupied hours short of cooling without and with
3M Prestige 70 Exterior; dashed lines = 300 h (ASHRAE 90.1 Appendix G limit). (b) Hottest office during an 8-hour power cut
on the hottest workday (SkynovaX tower, 6 cities x 3 climates), without and with the same film, with default and 10x room
moisture buffering; points below the grey line are cooler with film. Data: Day4_Windows/results/day4a_climate.csv,
day4a_powercut.csv.

All figures: EnergyPlus 26.2.0 models unless stated; weather-file sun timing is an uncertainty that would lower film
savings by a median of about 2-5 % of their size (WeatherTiming_Check/WEATHER_TIMING.md).
