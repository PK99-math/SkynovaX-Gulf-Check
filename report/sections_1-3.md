# Do the SkynovaX facade claims hold up in Gulf conditions? An honest check with EnergyPlus

Pratham Khopkar · December 2026

Every number in this report comes from a file in the project folder, named in \[square brackets\] so it can be checked.

## 1. Introduction

### 1.1 The question

Do the energy and climate claims made for the SkynovaX adaptive facade hold up in real Gulf conditions? If they do not, which part of the idea is still worth doing?

### 1.2 Why it matters

In the Gulf, most of a tower's electricity goes to cooling. In our model of a typical office floor in Bahrain, the chiller alone uses 53 % of the electricity, and all air-conditioning parts together use 59 % \[EnergyPlus\_Day1/Day1\_Report.md, section 1\]. A facade that really cut this load would matter for bills, for the power grid on hot afternoons, and for CO2. But green-building ideas are often judged on simple hand calculations. If those calculations are too optimistic, money goes to the wrong measure. So a claim should be tested with a validated building model before anyone builds it.

### 1.3 Who did this, and an honest note

I (Pratham Khopkar) came up with SkynovaX and wrote its design documents, with help from AI tools for parts of the drafting (section 3.9), including the calculations whose claims are tested here. The concept was presented at the Bahrain Student's Science and Innovation Congress (BSIC) 2026, where it won 2nd place in the Junior division, with a tabletop model built by Akshat Suresh Kumar. In this report I am testing claims from documents I wrote myself. I report what the model shows, including where my own claims are wrong.

### 1.4 What this report does

1. It lists every SkynovaX claim that can be checked with numbers (section 2).
2. It tests each one with the official EnergyPlus building simulation program, real weather for six Gulf cities, and real products from manufacturer data sheets (section 3).
3. It gives ranges (bad / likely / good) instead of single numbers, and shows which inputs matter most.
4. It tests the one layer that works, the window layer, in future climates and in a power cut.
5. It checks whether the result holds for many different towers (150 sampled towers). Learning models trained on these runs were also tried, but none passed the accuracy rules set beforehand, so every number comes from EnergyPlus directly.
6. It checks its own weak points: towers matched to measured Gulf energy use, the timing of sunlight in the weather files, and the durability of the fog mesh.
7. Every input has a named source or is labelled ASSUMPTION, and every result can be re-made from the scripts.

### 1.5 The answer, in short

The big claims do not hold. Every energy claim that was tested reaches only 6 to 21 % of the low end of what was claimed, so it is about 5 to 17 times too high, and the phase-change material (PCM) gives no measurable saving at all \[EnergyPlus\_Day2/results/partD\_verdict.md\], and none of 120 sampled versions of the reference tower meets any of them \[Day3\_Uncertainty/results/day3\_summary.md, section 2\]. The window layer is the part that works. With a real exterior solar-control film, a typical existing tower uses about 2.6 to 3.2 % less electricity \[Day4\_Windows/results/day4a\_headlines.csv\]. This saving is not robust: when the towers are matched to measured Gulf energy use it is about 1.2 to 3.4 %, and close to zero with 24-hour air-conditioning and electric reheat \[Gap3\_Measured/GAP3\_REVIEW.md\]. Its main value is heat safety, not bill savings: with the air-conditioning sized for today, 40 of 96 future-climate cases run short of cooling for more than 300 hours a year without film, and none do with film \[same file\]. All of these numbers come from a computer model, not from measurements of a real building.

## 2. The SkynovaX concept and the claims tested

### 2.1 The concept

SkynovaX is a facade made of several layers, each meant to do one job \[SkynovaX design documents, docs 00–06\]:

- a nano-ceramic cool coating that reflects sunlight (solar reflectance index 80–90);
- a solar-control layer on the windows;
- a phase-change material (Rubitherm RT25HC) that should soak up heat by day and release it at night;
- a fog and dew mesh that collects water;
- metal-organic-framework (MOF) tiles that capture CO2 from the air, with a CO2 storage layer;
- a graphene-based sensor and control layer.

The design documents apply these to one reference building: a 50-floor, 175 m office tower in Bahrain with a 142.9 m × 142.9 m floor plate and 100,000 m² of facade \[doc 00\].

### 2.2 The claims

The table lists every claim that can be checked with numbers, in the words of the design documents. Section 4 gives the verdict on each one.

| Layer | Claim | Where it is claimed | Tested in |
| --- | --- | --- | --- |
| Cool coating | Cuts cooling electricity by 20–30 % | doc 00, B4 | Day 2, Day 3 |
| Cool coating | Saves 20.1–30.1 GWh/yr on the reference tower | doc 00, B4 | Day 2, Day 3 |
| Cool coating | Saves 201–301 kWh per m² of facade, compared with a black wall | doc 00, B3/B4 | Day 2 |
| PCM | Takes 3.33–5.56 MW off the afternoon peak | doc 00, D3 | Day 2 |
| PCM | 10–20 mm stores 0.6–1.0 kWh per m² | doc 00, D2; doc 03 | Day 2 |
| PCM | Melts by day and refreezes at night (12–24 h recharge); night air cooling refreezes it | doc 03 | Day 2 |
| PCM | Delays heat by 6–12 h | doc 03 | Day 2 (power cut) |
| Whole facade | Total saving 21.1–32.0 GWh/yr | doc 00, E2 | Day 2, Day 3 |
| Carbon capture | Tiles capture 79.5 t CO2 per year (0.09 mmol/g, 2 cycles a day) | doc 00 / doc 04 | Day 3 Part 0 |
| Carbon capture | Regeneration needs 50–101 MJ per kg CO2; fans use under 0.20 W per tile; the tiles stay carbon-negative | doc 00 / doc 04 | Day 3 Part 0 |
| CO2 storage | 1 t of Ca(OH)2 locks up 0.59 t CO2 (doc 05) or 0.44 t (doc 05b); a 0.2 m³ foam panel holds 40 kg CO2 | docs 05, 05b | Day 3 Part 0 |
| Graphene control | Each sensor node runs on about 94 cm² of thin-film solar; the layer powers itself | doc 06 | Day 3 Part 0 |
| Fog and dew | 2.4–2.8 L/h per 2 m² panel; 500–2,000 L per m² per year; 35 L per m² on a peak day | doc 02 | Day 3 Part 0 |
| Fog and dew | Harvested water cuts air-conditioning energy by 15–20 % through evaporative cooling | doc 02 | Day 3 Part 0 |

Claim wording and numbers are taken from the verdict tables \[EnergyPlus\_Day2/results/partD\_verdict.md; Day3\_Part0/results/part0\_summary.md\]. The full list of 107 checked claims, each rated RIGHT, PARTLY, WRONG or NOT TESTED by a rule fixed beforehand, is in the claims table \[Gap4\_Check/results/CLAIMS\_TABLE.md\]: 21 RIGHT, 20 PARTLY, 29 WRONG and 37 NOT TESTED.

## 3. Method

The work was done in ten steps between 1 and 17 December 2026. Each step started only after the step before it passed a written self-review.

1. **Day 1:** one typical floor, model checks \[EnergyPlus\_Day1/Day1\_Report.md\].
2. **Day 2:** whole towers; every SkynovaX layer, a hot-day peak and a power cut \[EnergyPlus\_Day2/PROGRESS\_Day2.md\].
3. **Day 3 Part 0:** the layers that are not about heat (carbon capture, CO2 storage, graphene control, fog), checked with mass and energy balances \[Day3\_Part0/results/part0\_summary.md\].
4. **Day 3 uncertainty:** 200 sampled buildings, to get ranges and find which inputs matter \[Day3\_Uncertainty/results/day3\_summary.md\].
5. **Day 4A:** real window products, six cities, future climates, power cuts, money \[Day4\_Windows/results/DAY4A\_RESULTS.md\].
6. **Day 4B:** does the window result hold for any tower and city? \[Day4\_Windows/RUN\_PLAN\_4B.md; Day4\_Windows/DAY4B\_SITTING2\_REVIEW.md\]
7. **Gap 3:** towers matched to measured Gulf office energy use \[Gap3\_Measured/GAP3\_REVIEW.md\].
8. **Claims table:** every claim rated by one rule, then re-checked by an independent reviewer \[Gap4\_Check/results/CLAIMS\_TABLE.md; Gap4\_Check/REVIEW\_RESPONSE.md\].
9. **Fog-mesh exposure check:** sun, UV, wetness, salt and pitting on the 316L mesh, compared with measured Gulf field data (not a lab test) \[Gap4\_Check/mesh\_exposure/MESH\_EXPOSURE.md\].
10. **Weather-file timing check:** whether the sunlight in the weather files is timed correctly \[WeatherTiming\_Check/WEATHER\_TIMING.md\].

### 3.1 Simulation tool

All building results come from EnergyPlus 26.2.0, the official building energy simulation program of the US Department of Energy, run on Linux (Ubuntu 24.04 under Windows WSL) \[ENVIRONMENT\_2026-12-11.txt\]. Each tower is built from a script; no result is typed in by hand.

### 3.2 Tower model

Each tower has three groups of floors: the ground floor, one typical middle floor repeated with an EnergyPlus zone multiplier, and the top floor with the roof. This is how the US Department of Energy's prototype tower models are built. Each floor has four perimeter zones, 4.57 m deep (the ASHRAE 90.1 Appendix G rule), and a core. Each floor group has its own variable-air-volume (VAV) air system, and one chilled-water plant with an air-cooled chiller serves the tower \[EnergyPlus\_Day2/scripts/build\_tower\_model.py\].

- **People, lights, plug loads, fresh air and schedules** are copied by script from the official ASHRAE 90.1-2019 Large Office model that comes with EnergyPlus, with the work week moved to Sunday–Thursday.
- **Chiller:** manufacturer performance curves from the EnergyPlus data set (valid up to 46.1 °C outdoors). Day 4A checks what happens if the curves are extended to 55 °C.
- **Air-conditioning size:** set by EnergyPlus from design days in the city's weather file. If an office is too warm for more than 300 occupied hours a year, the size is raised step by step (ASHRAE 90.1 Appendix G rule). For a retrofit (film or new glass on an existing tower), the tower keeps its old air-conditioning size.

Three tower types are used \[EnergyPlus\_Day2/inputs/inputs\_and\_sources\_day2.csv\]:

| Tower | Floor plate | Floors | Glass share | Source |
| --- | --- | --- | --- | --- |
| SkynovaX reference tower | 142.9 m × 142.9 m | 50 | 40 % | doc 00 |
| Slender glass office tower | 40 m × 40 m | 50 | 60 % | ASSUMPTION |
| Residential tower | 36 m × 36 m | 40 | 35 % | ASSUMPTION; loads from the US DOE high-rise apartment model |

Each tower is modelled twice: as a **new** building that meets ASHRAE 90.1-2019 and Bahrain's 2019 insulation rules, and as a typical **existing** Gulf tower (1999 insulation limits, tinted glass, older lights and chiller, leakier facade, offices cooled to 22.5 °C). Every value and its source, or the label ASSUMPTION, is in the inputs tables \[EnergyPlus\_Day1/inputs/inputs\_and\_sources.csv; EnergyPlus\_Day2/inputs/inputs\_and\_sources\_day2.csv\].

### 3.3 Weather

- **Today:** typical-year weather files (TMYx 2011–2025, climate.onebuilding.org) for Bahrain, Doha, Dubai, Kuwait, Muscat and Riyadh airports.
- **Future:** 48 files from the Future Weather Generator (CMIP6 climate-model average; emission paths SSP1-2.6, SSP2-4.5, SSP3-7.0 and SSP5-8.5; 2050s and 2080s; 8 per city).
- **Correction:** the future files start from a 1985–2014 climate, so 0.64–0.90 °C of warming that is already in the 2011–2025 files would be counted twice. The tool also re-processes sunlight. So every climate effect is measured against the tool's own present-day file and then added to today's result (rebased) \[Day4\_Windows/results/climate\_rebasing.csv; Day4\_Windows/results/weather\_offset\_fwg\_vs\_tmyx.csv\].
- **Sun timing:** in five of the six files, the sunlight fits the sun's position best about 30 minutes earlier than EnergyPlus assumes, while published Bahrain wall measurements support the files as they are. This is treated as an uncertainty: savings may be 2–5 % of their size lower \[WeatherTiming\_Check/WEATHER\_TIMING.md\].

### 3.4 How each layer was modelled

- **Cool coating:** wall and roof solar absorptance changed from the base value to the coating value. New coating 0.28–0.35 and coating aged three years 0.47 (published UAE ageing study) give the range. That study reports how much of the solar reflectance index (SRI) was kept; taking reflectance to fall by the same share is an ASSUMPTION.
- **Window layer:** in Day 2, a 25 % cut in solar heat gain (SHGC × 0.75) with 15 % less daylight (VT × 0.85) \[EnergyPlus\_Day2/scripts/run\_partB.py\]; in Day 3, an SHGC cut of 15–35 %. In Day 4A, real products from manufacturer data sheets (section 3.6).
- **PCM:** Rubitherm RT25HC, 10 mm, placed outside or inside the wall insulation, with EnergyPlus's heat-conduction method that can model melting (time step 3 minutes).
- **Carbon capture, CO2 storage, graphene control, fog:** these do not change heat flow much, so they were checked with mass and energy balances using published measured data, life-cycle carbon, 14 years of fog reports from Bahrain airport (2012–2025) and Bahrain government fog-day records \[Day3\_Part0/inputs/\].

### 3.5 Ranges and what matters most (Day 3)

Inputs that are not known exactly (setpoint, loads, glass, insulation, wall and roof colour, leakage, chiller efficiency, coating age, film strength) were each given a low–high range from published values or a labelled assumption \[Day3\_Uncertainty/inputs/day3\_parameters.csv\]. 200 buildings were sampled from these ranges (Latin Hypercube sampling, fixed seed): 120 SkynovaX towers, 50 slender glass towers and 30 residential towers. Each was simulated with and without the SkynovaX layers (449 runs in all). Results are given as bad / likely / good (5th / 50th / 95th percentile). Which inputs matter most was measured three ways (squared standardised regression coefficients, Borgonovo delta, Spearman rank).

### 3.6 Real window products, future climate and power cuts (Day 4A)

- **Products:** 8 window films (3M data sheet, typical values on double tinted and double clear glass) and 2 new glass units (Guardian data sheets). Each product's U-value, SHGC and visible light transmittance (VT) are entered as given \[Day4\_Windows/inputs/window\_products.csv\].
- **Climate stress test:** air-conditioning sized for today, then run in every future file. Cooling hours that cannot be met are counted.
- **Power cut:** an 8-hour grid failure (12:00–20:00) on the hottest workday of each weather file. Results are the hottest indoor operative temperature and wet-bulb temperature. Wet-bulb uses the Stull (2011) formula. The measured limit for young, healthy adults at light activity is about 31 °C wet-bulb in humid heat but about 25–28 °C in dry heat (Vecellio et al. 2022); the flag used here is 31 °C for every city, so it understates the risk in the dry cities (Kuwait, Riyadh). Each cut is run with normal and with 10× room moisture buffering, because humidity is the uncertain part.
- **Daylight and glare:** sensors 1.5 m and 3 m from the window record light and glare without dimming the lights. 'Too dark' means less than 300 lux at 3 m for more than half of working hours.
- **Checks:** chiller curves extended to 55 °C; cooling-only air boxes instead of electric reheat; model energy use compared with measured Gulf offices (232–410 kWh/m² per year) \[Day4\_Windows/inputs/benchmarks\_measured.csv\].
- **Money and CO2:** costs and payback come from sourced price tables \[Day4\_Windows/inputs/economics\_and\_grid.csv\]; film and glass prices are US values until Bahrain quotes arrive. CO2 uses three grid factors: 0.475, 0.568 (Bahrain's own UN report) and 0.902 kg CO2 per kWh \[Day4\_Windows/results/grid\_factor\_bahrain\_from\_btr1.csv\].
- 696 runs in total \[Day4\_Windows/results/day4a\_headlines.csv\].

### 3.7 Does the result hold for any tower? (Day 4B)

- **Training runs:** 150 sampled office towers, each with its own floor plate (30–145 m), glass share (30–75 %), old glass, new glass or film, loads, setpoint, chiller efficiency, leakage, insulation, colours, city and air system \[Day4\_Windows/inputs/day4b\_parameters.csv\]. New glass is kept physically possible: VT is never more than 2.5 times the SHGC, the practical limit of coated glass, and never above 0.80.
- **Runs per building:** each building is run four times (old and new glass, today and one future climate), 600 runs in all, plus the Day 4A runs.
- **Learning model:** trained only on these EnergyPlus results. No AI language model makes any number. Several model types are compared with simple baselines (average, straight line).
- **Tests:**
  - Accuracy on buildings the model never saw: 5-way cross-validation repeated 3 times.
  - A whole city left out.
  - Physics rules: for example, a lower SHGC must never lower the saving.
  - 90 % prediction intervals.
  - A detector for buildings unlike the training data.
- **Search and confirmation:** the plan was to re-run the model's best window choices for 12 decision-guide cases in EnergyPlus.
- **Pre-registration:** every pass/fail rule and the train/test split were written down before any Day 4B result existed \[DAY4\_PLAN.md, section 8.4; Day4\_Windows/RUN\_PLAN\_4B.md\].

**Result:** no learning model passed the accuracy rules, so no model number is used. The decision guide comes from EnergyPlus runs directly. Across the 150 sampled towers, the film saved 0.01–11.5 % of electricity (median 3.84 %) \[Day4\_Windows/DAY4B\_SITTING2\_REVIEW.md\].

### 3.8 Quality checks

- **Inputs:** every input has a named source or the label ASSUMPTION, in an inputs table.
- **Numerical checks:** time step, warm-up length, solver, and the PCM grid. For example, 6 versus 20 warm-up days gave the same result to two decimals \[EnergyPlus\_Day1/Day1\_Report.md\].
- **Reproducibility:** re-running the scripts on a second computer gave identical results: Day 2, 152 numbers with 0 differences \[EnergyPlus\_Day2/PROGRESS\_Day2.md\]; Day 3, every result file byte-for-byte identical \[Day3\_Part0/PART0\_REVIEW.md; Day3\_Uncertainty/DAY3\_REVIEW.md\]. Day 1 results repeat to every digit \[EnergyPlus\_Day1/Day1\_Report.md\]. Since Day 4A, every change is recorded in git, and file fingerprints (SHA-256) are kept \[MANIFEST\_2026-12-11\_day4a.sha256\].
- **Rules fixed before results:** every pass/fail rule and plan was saved in git before the results it judges, so it could not be changed to fit them; any later change is logged with its reason \[NOTES\_LOG.md\].
- **Control runs:** each new check first re-ran earlier cases unchanged and reproduced their results exactly \[WeatherTiming\_Check/WEATHER\_TIMING.md\].
- **Independent re-check:** a separate reviewer recomputed the headline numbers from the raw results; 14 of 14 matched \[Gap4\_Check/REVIEW\_RESPONSE.md\].
- **Honest limits:** all energy numbers are modelled, not measured. The full list of limits is in section 6.

### 3.9 Use of AI

Claude, an AI assistant made by Anthropic, helped write the simulation and analysis code, carried out checks, and wrote the first drafts of this report's text. AI tools also helped draft parts of the original SkynovaX design documents. I checked and edited every section, and the research question, the SkynovaX design, the decisions and the final wording are mine. The independent re-checks were done by a separate AI reviewer. No AI produced any result number: every number comes from EnergyPlus or from a calculation in a script in the project folder.

## References for sections 1–3

Each was looked up and checked against what the report says \[report/REFERENCES\_CHECKED.md\].

1. US Department of Energy. EnergyPlus 26.2.0 (official release, Linux build EnergyPlus-26.2.0-4bd7a1f26f-Linux-Ubuntu24.04).
2. ASHRAE. Standard 90.1-2019, including Appendix G, and the DOE/PNNL 90.1-2019 Large Office and High-rise Apartment prototype models shipped with EnergyPlus.
3. climate.onebuilding.org. TMYx 2011–2025 weather files for Bahrain, Doha, Dubai, Kuwait, Muscat and Riyadh airports.
4. Rodrigues, E., Fernandes, M. S., Carvalho, D. (2023). Future weather generator for building performance research: an open-source morphing tool and an application. Building and Environment 233, 110104. https://doi.org/10.1016/j.buildenv.2023.110104
5. 3M. Window Film Technical Data Sheets Summary, Rev A, January 2021. multimedia.3m.com/mws/media/1989730O/window-film-tds-solar-property-summary.pdf
6. Guardian Glass. SunGuard SNX 62/27 product page; Guardian Coated Glass Digital Selector 2025 (SuperNeutral SN 40/23).
7. Stull, R. (2011). Wet-bulb temperature from relative humidity and air temperature. Journal of Applied Meteorology and Climatology 50, 2267–2269.
8. Vecellio, D. J., et al. (2022). Evaluating the 35 °C wet-bulb temperature adaptability threshold for young, healthy subjects (PSU HEAT Project). Journal of Applied Physiology 132, 340–345. https://doi.org/10.1152/japplphysiol.00738.2021
9. Building Design + Construction. Spectrally selective glazing: more daylight, less heat gain (quoting J. Finley, PPG, on the practical light-to-solar-gain limit of 2.5). bdcnetwork.com
10. Nutakki, T. U. K., Kazim, W. U. (2022). Effects of natural weathering on the performance of high solar reflective index paint surfaces exposed in harsh climatic conditions of United Arab Emirates. Buildings 12(7), 1002. https://doi.org/10.3390/buildings12071002
11. Measured Gulf office energy use: Buildings 2022, 12(11):1900, doi:10.3390/buildings12111900, and the studies listed in Day4\_Windows/inputs/benchmarks\_measured.csv.
12. Kingdom of Bahrain (2025). First Biennial Transparency Report (BTR1) to the UNFCCC (Figure 24, gas use per GWh), used for the 0.568 kg/kWh grid factor. https://unfccc.int/documents/655129
13. Ember (2024). Carbon intensity of electricity, Bahrain, via Our World in Data: 0.902 kg CO2/kWh, the value used in doc 00 (web data; the exact page and whether the value is lifecycle-based were not confirmed).
