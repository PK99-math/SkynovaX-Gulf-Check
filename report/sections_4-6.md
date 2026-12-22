# Sections 4–7: Results, what they mean, limits and conclusion

Every number comes from a file in the project folder, named in \[square brackets\] so it can be checked.

## 4. Results

All energy numbers in this section come from EnergyPlus models. None is a measurement of a real building.

### 4.1 Overview: every claim, rated

Every claim in the SkynovaX documents that can be checked was put in one table: 107 rows \[Gap4\_Check/results/CLAIMS\_TABLE.md\]. The rating rule was written and saved in git **before** any claim was rated \[Gap4\_Check/CLAIMS\_RULE.md, commit 04e4ef0\]:

- **RIGHT:** our likely value is inside the claimed range (a single number counts as ±10 %).
- **PARTLY:** the right direction but up to 5 times off, or true only in some cases.
- **WRONG:** more than 5 times off, the opposite effect, or physically impossible.
- **NOT TESTED:** this study has no evidence either way (mostly properties of materials that were never made).

Only the likely value decides the rating; the best case is shown but cannot rescue a claim.

| Layer | RIGHT | PARTLY | WRONG | NOT TESTED |
| --- | --- | --- | --- | --- |
| Cool coating | 1 | 0 | 6 | 15 |
| Water (dew, fog, mesh) | 0 | 4 | 9 | 8 |
| PCM | 0 | 2 | 5 | 4 |
| Carbon capture | 1 | 2 | 1 | 5 |
| CO2 storage | 2 | 2 | 4 | 2 |
| Sensing layer | 2 | 3 | 0 | 1 |
| Whole building | 0 | 0 | 4 | 0 |
| Inputs used in the documents | 5 | 4 | 0 | 2 |
| Arithmetic in the documents | 5 | 3 | 0 | 0 |
| Prototype data | 5 | 0 | 0 | 0 |
| **Total (107)** | **21** | **20** | **29** | **37** |

An independent re-check (a separate AI reviewer that had only the files, not the work that made them) recomputed the 14 headline numbers of the project from the raw results and matched all 14 \[Gap4\_Check/review/REVIEW\_SUMMARY.md\]. The changes made after that review are listed in \[Gap4\_Check/REVIEW\_RESPONSE.md\].

The pattern is clear. The **big energy, water and carbon claims are WRONG**, usually by 5 to several thousand times. Many **inputs, physical constants and small calculations are RIGHT**. The prototype's recorded data match what the README says.

### 4.2 Cool coating

- **On the walls, a new cool coating saves 0.36–1.26 % of a tower's electricity; on the roof, 0.02–0.07 %** (6 towers, Bahrain) \[EnergyPlus\_Day2/results/partD\_verdict.md\]. After three years of ageing, the wall saving falls to 0.22–0.75 %.
- **Claim: 20–30 % less cooling electricity.** Over 120 sampled versions of the reference tower, the likely value is 2.59 % of cooling, and the best sample reaches 4.55 %; none of the 120 reaches 20 % \[Day3\_Uncertainty/results/day3\_summary.md, section 2\]. Rating: WRONG, 7.7 times too high \[claims row C01\].
- **Claim: 20.1–30.1 GWh/yr saved.** Likely 2.32 GWh/yr, best 4.33 \[same file\]. WRONG, 8.7 times too high \[C02\]. The CO2, money and per-m² claims built on this number are WRONG by the same factor \[C03–C05\].
- **The amount of sun heat the coating keeps off the wall is right:** the documents say 553–622 kWh/m² per year against a black wall; the model gives 620 \[C06, RIGHT\]. The mistake is in the next step. Heat kept off the outside of a wall is not the same as electricity saved: the insulation slows the heat down and much of it goes back to the outside air before it reaches the rooms (the model includes this), and the comparison used a black wall, while real Gulf walls absorb about 70 % of sunlight, not 95 %. Against a black wall the model saves 11.2 kWh per m² of facade, 6 % of the claimed 201–301 \[partD\_verdict.md\].

### 4.3 Window layer: the part that works

**Size of the saving.** In Day 2, a moderate window upgrade saved 0.9–4.6 % of electricity across the 6 towers \[partD\_verdict.md\]. Day 4A used 10 real products from manufacturer data sheets, on existing towers in 6 cities \[Day4\_Windows/results/DAY4A\_RESULTS.md, section 1\]:

| Product (on double tinted glass) | Saving, % of electricity: median (range) | Too dark at 3 m from the window | Likely payback, median |
| --- | --- | --- | --- |
| 3M Prestige 70 Exterior (PR70X) | 2.57 (1.94–3.81) | 0 of 12 cases | 27.9 yr |
| 3M Prestige 40 Exterior (PR40X) | 3.17 (2.24–4.42) | 0 of 12 | 23.6 yr |
| 3M Prestige 70, interior (PR70) | 1.19 (0.76–1.88) | 0 of 12 | 57.7 yr |
| 3M Silver P18 / 3M Silver 15 External (dark reflective films) | 2.89 / 3.70 | 6 of 12 | 9.8 / 22.2 yr |
| New glass: Guardian SN 40/23 | 5.01 (3.90–6.53) | 0 of 12 | 56.4 yr |

Exterior films save more than interior films. The two dark films make half of the offices too dark. Paybacks use US prices, because Bahrain quotes have not arrived; at those prices the films that keep enough daylight do not pay back on electricity alone (likely paybacks 23.6–57.7 years) \[DAY4A\_RESULTS.md\].

**Heat safety: the main value.** With the air-conditioning sized for today's weather, 40 of 96 future-climate cases (2050s and 2080s, 6 cities) run short of cooling for more than 300 occupied hours a year without film; with Prestige 70 Exterior, none do \[Day4\_Windows/results/day4a\_headlines.csv\]. In an 8-hour power cut on the hottest workday, the film keeps the hottest office 3.0–5.1 °C cooler; without film the hottest office reaches 37.2–47.5 °C \[same file\]. Whether the air becomes dangerous to the body depends strongly on how much moisture furniture and walls soak up, which is uncertain \[DAY4A\_RESULTS.md, section 3\]. The measured danger line for young, healthy adults at light activity is about 31 °C wet-bulb in humid heat but about 25–28 °C in dry heat (Vecellio et al. 2022). In the dry cities the hottest office without film reaches 27.5–29.5 °C wet-bulb in Kuwait and 25.8–27.9 °C in Riyadh (with film 26.4–28.3 and 24.6–26.7 °C), so it is inside or above the dry-heat range \[Day4\_Windows/results/day4a\_powercut.csv\]. The power-cut flag used 31 °C for every city, so it understates the risk there.

**How robust is the saving?** Three checks test the 2.6–3.2 % headline:

1. **Air-conditioning type.** With cooling-only air boxes instead of electric reheat, the slender glass tower's Prestige 70 Exterior saving rises from 3.17 % to 5.74 %; the reference tower does not change (2.34 % both) \[DAY4A\_RESULTS.md, section 4b\].
2. **Towers matched to measured Gulf energy use (gap 3).** The reference tower model uses less energy (164–193 kWh/m² per year) than measured Gulf offices (232–410). When the towers were changed to match measured use, only 22 of 96 headline comparisons stayed within ±0.5 points: **NOT ROBUST** by the rule fixed before the runs \[Gap3\_Measured/GAP3\_REVIEW.md\]. The saving is about 1.2–3.4 % where equipment was added (3.2–3.6 % for the slender tower), close to zero (−0.1 to 1.0 %) if the air-conditioning runs 24 hours a day with electric reheat, and up to about 1.5 % (reference tower) or 5.3 % (slender tower) with 24-hour cooling-only air boxes. In energy per m² of floor, the saving with more equipment is about the same as before; the percentage falls because the building's total is bigger. **The saving depends mostly on how the air-conditioning is run, not on the film.**
3. **Many different towers (Day 4B).** Across 150 sampled office towers, a physically possible window change saves 0.01–11.5 % of electricity, median 3.84 % \[Day4\_Windows/DAY4B\_SITTING2\_REVIEW.md\]. A learning model trained on these EnergyPlus runs was meant to predict the saving for any tower. **No model passed the accuracy rules fixed before the runs** (the adopted model: R² 0.76 against 0.95 needed; average error 1.0 points against 0.3), so no model number is used. When a search for the best window used that model anyway, it picked near-mirror glass that EnergyPlus showed to be too dark in every case (daylight 15.9–30.7 % of work hours against 50 % needed) \[same file\]. This is a useful warning: a search on an inaccurate model goes to exactly the designs where the model is most wrong.

**Weather-file timing.** The sunlight in five of the six Gulf weather files fits the sun's position best about 30 minutes earlier than EnergyPlus assumes, while published Bahrain wall measurements support the files as they are \[WeatherTiming\_Check/WEATHER\_TIMING.md\]. With a timing-corrected Bahrain file, the film and coating savings are slightly lower: 51 of 55 savings fall, by a median of 2–5 % of their size and at most 0.43 points. This is reported as an uncertainty; it does not change any rating.

### 4.4 Phase-change material (PCM)

- **The PCM almost never works as a daily heat battery in Bahrain.** With RT25HC outside the insulation, it completes a full melt-and-refreeze cycle on 1 % of wall-days from May to October and stays melted on 96 % \[partD\_verdict.md\]. It needs cool nights, but 0 of 184 May–October nights reach 22 °C; the mean night minimum is 28.4–33.4 °C \[same file\]. Night ventilation therefore cannot refreeze it in summer \[P05, PARTLY\].
- **Claimed 3.33–5.56 MW off the afternoon peak; modelled 0.01–0.04 MW** \[partD\_verdict.md\]. On the hottest workday, the PCM alone changes the peak by −0.057 to +0.015 MW (it can even raise it). In a power cut it changes the hottest room by −0.1 to +0.1 °C.
- **A higher melting point does not rescue it:** the best higher-melting version tested saves 0.22 % of electricity \[day3\_summary.md, section 5\].
- The storage arithmetic itself is fine: 10 mm stores 0.42 kWh/m²; 0.6–1.0 kWh/m² needs about 15–25 mm \[P01, PARTLY\].

### 4.5 Water: dew, fog and the mesh

- **Dew on the facade: about 0.1 L per m² per year (range 0.0–0.4), against 412 claimed** \[New\_results/01\_Dew\_Mode\_Real\_Results.md; W03, WRONG\]. A vertical wall sees too little cold sky at night. A roof panel tilted at 30° does better, 5.7 L/m² per year (1.5–20.9), close to the only Gulf field measurement found (about 6 L/m² per year in Abu Dhabi) \[same file\].
- **Fog is too rare.** Bahrain airport recorded about 8 fog hours a year (2012–2025), never a full fog day; government records give 0–6 fog days a year \[Day3\_Part0/results/part0\_summary.md\]. The claimed 2.4–2.8 L per hour per panel assumes a mesh efficiency of 0.80; measured meshes reach 0.05–0.25 \[same file; W07, WRONG\].
- **Evaporative cooling with harvested water** (claimed 15–20 % less cooling energy) would need 44,928–59,905 m³ of water a year for the reference tower; dew gives about 7 m³ \[same file; W10, WRONG\].
- **Mesh durability.** The claimed coating tests ("passed" 1,000 h UV and salt spray) were never done, so they stay NOT TESTED; for scale, 1,000 h of lamp light equals about 115–291 days of Bahrain sun \[Gap4\_Check/mesh\_exposure/MESH\_EXPOSURE.md\]. The 15–25-year life of the 316L wire is **PARTLY**: two published ways of describing pit growth disagree (median 212 years vs about 4 years for a 0.15 mm wire), and the answer depends mostly on the wire thickness, which the documents do not give; in the model, a wire thicker than 0.16 mm would survive both \[same file\]. Measured Gulf data back the PARTLY rating and show the site matters more than the model suggests. In a 4-year outdoor test in Dubai, 316L sheets on the shore had pits 80–120 µm deep after 2 years and 98–185 µm after 4 years. That is deeper than both model cases, so a 0.15 mm wire would be pierced in about 2 years there, and even a 0.25 mm wire within about 4. Sheets 14 km inland showed only shallow etching after 4 years \[Mameng et al. 2016, 2017; Gap4\_Check/mesh\_exposure/GULF\_FIELD\_EVIDENCE.md\]. No data cover 0–14 km from the sea or more than 4 years, and the SkynovaX documents do not say how far the tower is from the sea, so which case applies is not known.

### 4.6 Carbon capture and storage

- **The capture arithmetic holds, but the amount is tiny:** 79.5 t CO2 a year with the documents' own numbers, 0.06 % of the tower's own electricity emissions (125,286 t/yr) \[part0\_summary.md\].
- **Releasing the CO2 from the sorbent costs too much energy:** 50–101 GJ per tonne, 7–14 times commercial direct air capture \[same file\]. With that heat from the grid, the tiles add about 1,516 t CO2 a year instead of removing it; with free solar heat, the net effect is about zero \[same file; K05, WRONG\].
- **Mineral storage with freshly made lime emits more CO2 than it stores:** making the lime releases 189 t to lock up 80 t, a net gain of about 110 t a year \[same file; S04, WRONG\]. It only works with alkaline wastes.
- A 0.2 m³ foam panel holds about 3.6 kg of CO2, not 40 \[S07, WRONG\]. Of the two numbers for how much CO2 one tonne of Ca(OH)2 binds, 0.59 t is right and 0.44 t is a mix-up with the CO2 share of CaCO3 \[S01 RIGHT, S02 PARTLY\].

### 4.7 Sensing and control layer

- The sensor network's power use (44 MWh/yr) is inside the claimed 29.2–87.6 \[G02, RIGHT\].
- Each node needs 197 cm² (south wall) to 406 cm² (north wall, worst month) of thin-film solar, not 94, but this is still at most about 6 % of the node's patch of wall \[part0\_summary.md; G01 PARTLY, G06 RIGHT\].
- The layer is not fully self-powered: the edge computers and actuators are not in the power budget \[G03, PARTLY\]. MXene sensors oxidise in humid air within weeks to months; their facade life is unproven \[G04, PARTLY\].

### 4.8 The whole facade

**Claimed total saving: 21.1–32.0 GWh a year. Modelled: 2.06–3.92 GWh** for the full stack in Day 2, and a likely 2.32 GWh (best 4.33) over 120 sampled towers in Day 3 \[partD\_verdict.md; day3\_summary.md\]. **WRONG, about 9 times too high** \[H01\]. Carbon capture and water add less than 0.2 GWh \[day3\_summary.md\]. Almost all of the real saving comes from the window layer: in the reference tower, film strength and the original glass explain about half of the variation in the saving (34 % and 19 %), the coatings less than 2 % each \[day3\_summary.md, section 3; PROJECT\_STATUS\_READ\_FIRST.md, section 7\].

## 5. What the results mean

### 5.1 Why the claims were too high

The same few mistakes explain most of the WRONG ratings:

1. **Heat kept off the outside was counted as electricity saved.** The coating calculation got the sunlight right (C06) but treated all of it as cooling load, and compared against a black wall.
2. **The PCM melts at the wrong temperature for the Gulf.** It needs nights below about 22 °C; Bahrain summer nights stay near 28–33 °C.
3. **Best-case efficiencies were used as typical.** Fog mesh efficiency 0.80 instead of 0.05–0.25; dew rates far above the physical limit for a vertical wall.
4. **Side effects were left out.** The energy to release captured CO2, and the CO2 released by making lime, are larger than the CO2 they handle.

These are calculation mistakes in documents written before any simulation. Finding them is the point of this check.

### 5.2 What is worth doing

- **The window layer, for heat safety.** An exterior solar-control film (or better glass when windows are replaced) keeps a today-sized air-conditioner working in future heat waves and keeps offices 3–5 °C cooler in a power cut. That is its strongest case. The bill saving is modest (about 1.2–3.4 % in towers matched to measured use by adding equipment, close to zero if the air-conditioning runs all night with electric reheat) and depends on how the air-conditioning is run.
- **Choose films that keep daylight.** The two darkest films made half of the offices too dark. Exterior films save about twice as much as interior films.
- **Dew collection belongs on roofs, not facades,** and gives a few litres per m² a year at most: useful for a demonstration, not for a building's water supply.
- **Not worth pursuing in this form:** RT25HC PCM in Gulf facades, facade fog harvesting in Bahrain, MOF capture with heat from the grid, and storage in freshly made lime.

### 5.3 How sure are these results?

- **Ranges, not single numbers:** bad / likely / good values throughout, and 120–200 sampled buildings in Day 3.
- **Rules before results:** every pass/fail rule was saved in git before the runs it judged, and failed rules are reported as failed (gap 3: NOT ROBUST; Day 4B: no model passed).
- **Repeatable:** results re-made on a second computer matched exactly; control runs in later checks reproduced earlier results to the kWh \[WeatherTiming\_Check/results/weather\_timing\_controls.csv\].
- **The direction is solid; the exact size is not.** Gap 3 and the weather timing moved the film saving down or left it about the same. Only cooling-only air boxes raised it (slender tower 3.17 → 5.74 %), and that case leaves rooms too cold, so it is an upper bound. Even that upper bound is far below the claims, so the main finding, that the claims are far too high, holds in every check. The exact saving of a real tower depends on its air-conditioning and its actual energy use.

### 5.4 What would change these conclusions

- Measurements on a real building or a test box (planned with an ESP32 logger).
- Bahrain prices for film and glass (requested; US prices used until then).
- Knowing which air-conditioning systems Gulf offices actually use (not found in any source).
- Lab tests of the coatings and the mesh, which would turn NOT TESTED rows into real ratings.

## 6. Limits

1. **Modelled, not measured.** All energy numbers come from EnergyPlus models. Only the prototype rows of the claims table are measured data.
2. **The reference tower model uses less energy than measured Gulf offices** (164–193 vs 232–410 kWh/m² per year). Gap 3 tested what this does to the film saving (section 4.3); the heat-safety results were not re-tested on matched towers \[GAP3\_REVIEW.md\].
3. **Air-conditioning type is uncertain.** The US baseline (variable air volume with electric reheat) was used; cooling-only boxes give up to about twice the film saving in glassy towers but leave rooms too cold for many hours. Which system Gulf offices use was not found in a source.
4. **Weather.** One typical year per city. Future files come from one tool and were rebased to today's files. The sunlight timing in five of six files is uncertain (section 4.3), and the Dubai file has many physically impossible sunlight hours at any timing \[WEATHER\_TIMING.md\].
5. **Prices** are US prices until Bahrain quotes arrive; paybacks may change.
6. **Grid CO2 factor:** results are given for 0.475, 0.568 and 0.902 kg CO2 per kWh; the right value for Bahrain depends on the method.
7. **Non-thermal layers** (capture, storage, sensing, fog) were checked with mass and energy balances and published data, not with tests on SkynovaX parts.
8. **The mesh check is not a lab test.** Its pit-growth limit (80 µm for 316, at 98 % humidity and 600 µg/cm² of salt) is a computed bound from Chen & Kelly (2010), not a measurement \[Gap4\_Check/mesh\_exposure/SOURCES\_STATUS.md\]. Measured Gulf shore data go past that limit (up to 185 µm in 4 years), so the model's worst case is too mild for a mesh on the shore; the Gulf data are for sheets, not wire, at one very severe site \[Gap4\_Check/mesh\_exposure/GULF\_FIELD\_EVIDENCE.md\].
9. **Some ratings needed judgement** where the rule alone did not decide; those rows and the reasons are listed with the claims table.
10. **The dew model has not been tested with a physical dew panel.**
11. **Assumptions are labelled** in the inputs tables (for example the PCM melt curve, the film values in Days 2–3, and the wire size of the mesh).
12. **The power-cut danger flag used 31 °C wet-bulb for every city.** That is the measured limit for humid heat; in dry heat (Kuwait, Riyadh) it is about 25–28 °C, so the flag understates the risk there (section 4.3).
13. **The aged-coating value** assumes reflectance fell by the same share as the solar reflectance index (SRI) in the UAE ageing study (75.8 % kept on the 45° rack, 68.5 % on the 5° rack, after 3 years). It affects only the aged-coating rows; no rating changes \[report/REFERENCES\_CHECKED.md, section 4\].
14. **AI use:** see section 3.9.

## 7. Conclusion

I tested my own SkynovaX claims with the official EnergyPlus program, real Gulf weather and real products. The big energy claims do not hold: the tested savings reach only 6 to 21 % of the low end of what was claimed, so they are about 5 to 17 times too high, and the PCM gives no measurable saving in Gulf summers. The non-thermal layers fail for physical reasons, such as fog that is too rare in Bahrain, dew that a vertical wall cannot collect, and CO2 capture whose release step, run on grid heat, adds more CO2 than the tiles remove. Of 107 checked claims, 21 are RIGHT, 20 PARTLY, 29 WRONG and 37 NOT TESTED.

One layer works. An exterior solar-control film on an existing tower saves about 2.6 to 3.2 % of electricity in the model, but this saving is not robust and depends mostly on how the air-conditioning is run. Its real value is heat safety: it keeps today's air-conditioning working in future heat waves and keeps offices 3 to 5 °C cooler in a power cut. The 15 to 25 year life claimed for the 316L fog mesh depends on where the building stands: measured Gulf data show it fails within about 2 years right on the shore and is unproven inland.

These are model results, not measurements. The next steps are measurements on a real building or test box, Bahrain prices for film and glass, and lab tests of the coating and mesh.
