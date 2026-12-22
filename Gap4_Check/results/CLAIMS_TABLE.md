# SkynovaX original claims - right / partly / wrong / not tested

Rule: Gap4_Check/CLAIMS_RULE.md (committed 04e4ef0 before any rating). Data: results/claims_table.csv. Built by
scripts/build_claims_table.py. "x off" = how many times our LIKELY value is away from the claim (1 = inside). MODELLED is
never MEASURED; only the prototype rows (E) are measured data.

**Totals (107 rows):** RIGHT 21, PARTLY 20, WRONG 29, NOT TESTED 37

| Layer | RIGHT | PARTLY | WRONG | NOT TESTED |
|---|---|---|---|---|
| Coating | 1 | 0 | 6 | 15 |
| Water | 0 | 4 | 9 | 8 |
| PCM | 0 | 2 | 5 | 4 |
| Carbon capture | 1 | 2 | 1 | 5 |
| CO2 storage | 2 | 2 | 4 | 2 |
| Sensing layer | 2 | 3 | 0 | 1 |
| Whole building | 0 | 0 | 4 | 0 |
| Inputs | 5 | 4 | 0 | 2 |
| Arithmetic | 5 | 3 | 0 | 0 |
| Prototype | 5 | 0 | 0 | 0 |

## Judgement rows decided by Pratham (the rule alone does not settle them)
- **W13** mesh coating "passed" UV / salt-spray tests: **NOT TESTED + note** that "passed" is unsupported (decided by Pratham 14 Dec); split 15 Dec into W13a (UV), W13b (salt spray), W13c (self-cleaning), all NOT TESTED, with exposure context from the mesh check.
- **W15** 316L mesh life 15-25 yr: was NOT TESTED; **PARTLY** by rule B from the mesh exposure check (15 Dec; two pit-growth cases disagree; model + published evidence, not a lab test). 17 Dec: measured Gulf field data added as a check (fails at the Dubai shore within ~2 yr, no pits 14 km inland after 4 yr); rating unchanged (option A).
- **P05** night purge: **PARTLY** (decided by Pratham).
- **K03** regeneration energy: **PARTLY** (decided by Pratham).
- **G04** GO/MXene sensors outdoors: **PARTLY** (decided by Pratham).

Close to a boundary but settled by the rule (for information): I02 1.01x, W02 1.09x, A07 1.05x, A08 1.04x (all PARTLY); S08 is PARTLY because our value is HIGHER than claimed (250 is achievable).

NOT TESTED = this study has no evidence either way (mostly lab material properties of layers that were never made). It is not a
verdict that the claim is false. Not listed as claims: definitions such as tower size and model scale.
Independent review: Gap4_Check/review/ (separate agent, 14 Dec); what was changed in response: Gap4_Check/REVIEW_RESPONSE.md.

| ID | Claim | Where | Claimed | Our likely (best) | x off | Rating | How |
|---|---|---|---|---|---|---|---|
| C01 | Coating cuts cooling electricity by 20-30 % | doc 01 8.4; doc 00 B4; README | 20-30 % of cooling | 2.59 (4.55) % of cooling electricity | 7.71 | **WRONG** | rule (number) |
| C02 | Coating saves 20.1-30.1 GWh/yr on the reference tower | doc 00 B4 | 20.1-30.1 GWh/yr | 2.32 (4.33) GWh/yr | 8.65 | **WRONG** | rule (number) |
| C03 | Coating avoids 18,118-27,178 t CO2/yr (181-272 kg per m2 facade) | doc 00 B4 | 18,118-27,178 t/yr | scales with C02 | 8.65 | **WRONG** | follows C02 (detail 9) |
| C04 | Coating saves US$1.71-2.56 million/yr; US$342-641 per m2 over its life | doc 00 B4, B5 | US$1.71-2.56 M/yr | scales with C02 | 8.65 | **WRONG** | follows C02 (detail 9) |
| C05 | Coating saves 201-301 kWh electricity per m2 of facade | doc 00 B4 | 200.8-301.2 kWh/m2 | scales with C02 | 8.65 | **WRONG** | follows C02 (detail 9) |
| C06 | Coating keeps 553-622 kWh/m2/yr of sun heat off the wall (vs a black wall, absorptance 0.95) | doc 00 B3 | 553-622 kWh/m2/yr | 620 kWh/m2/yr | 1.00 | **RIGHT** | rule (number) |
| C07 | Coating pays back in 4.7-8.4 months | doc 00 B5; README | 4.7-8.4 months | 66.7 (32.6) months | 7.95 | **WRONG** | rule (number) |
| C08 | Coating reflects 64.6-72.0 % of sunlight (SRI 80-90); emissivity 0.95 | doc 00 B1; doc 01 8.3; README | 64.6-72.0 % | - |  | **NOT TESTED** | not tested |
| C09 | Window/water zones keep SRI 80+ while staying perfectly clear | doc 01 8.3 | SRI 80+, clear | - |  | **NOT TESTED** | not tested |
| C10 | Peak wall surface 29.5-33.3 C cooler than a dark wall (doc 01: 15-30 C) | doc 00 B2; doc 01 8.4; README | 15-33 C | - |  | **NOT TESTED** | not tested |
| C11 | Coated wall peak <= 58 C, below the coating's 80 C limit | doc 00 B2 | <= 58 C | - |  | **NOT TESTED** | not tested |
| C12 | Pencil hardness 5H-7H | doc 01 3 | - | - |  | **NOT TESTED** | not tested |
| C13 | Water contact angle > 100 deg (> 120 deg with topcoat) | doc 01 3 | - | - |  | **NOT TESTED** | not tested |
| C14 | > 90 % property retention after 1,000 h UV (> 95 % gloss after 4,000 h ASTM G154) | doc 01 3, 8.4 | - | - |  | **NOT TESTED** | not tested |
| C15 | Works from -20 to 80 C without degradation | doc 01 3 | - | - |  | **NOT TESTED** | not tested |
| C16 | Salt spray > 3,000 h (ISO 9227) | doc 01 8.4 | - | - |  | **NOT TESTED** | not tested |
| C17 | Abrasion > 10,000 Taber cycles | doc 01 8.4 | - | - |  | **NOT TESTED** | not tested |
| C18 | Lifespan 5-10 yr (base) / 20-25 yr (enhanced) | doc 01 5, 8.2 | - | - |  | **NOT TESTED** | not tested |
| C19 | Self-healing of micro-cracks (dynamic disulfide bonds) | doc 01 2.3 | - | - |  | **NOT TESTED** | not tested |
| C20 | Cleaning every 6-12 months instead of monthly | doc 01 5, 8.6 | - | - |  | **NOT TESTED** | not tested |
| C22 | Materials are non-toxic and fully recyclable where feasible; low-VOC | doc 01 6 | - | - |  | **NOT TESTED** | not tested |
| C21 | Cost US$9.50-21/m2 prototype; US$10-12/m2 industrial; ~US$0.45/m2/yr amortised | doc 01 7, 8.5 | US$10-12/m2 | - |  | **NOT TESTED** | not tested |
| W01 | Night-sky (radiative) cooling gives 150 W/m2 | doc 02 2.3 | 150 W/m2 | 81 (100) W/m2 | 1.67 | **PARTLY** | rule (number) |
| W02 | Night-sky cooling gives 98 W/m2 (corrected value) | doc 00 C1; README | 98 W/m2 | 81 (100) W/m2 | 1.09 | **PARTLY** | rule (number) |
| W03 | Dew mode collects 412 L per m2 of facade per year (41,201 m3 for the tower) | doc 00 C1-C3; README | 412 L/m2/yr | 0.1 (20.9) L/m2/yr | 3708.00 | **WRONG** | rule (number) |
| W03b | Dew gives 1.87 L/m2 per 12-hour night (0.156 L/m2/h) | doc 00 C1 | 1.87 L/m2/night | 0.14 (0.59) L/m2 per dew night | 12.02 | **WRONG** | rule (number) |
| W04 | Bahrain nights make dew mode realistic (surface only 1.3-3.1 C below the air) | doc 00 A2 | dew mode realistic | dew forms, but 0.1 L/m2/yr on a facade; 5.7 on a tilted roof |  | **PARTLY** | judgement (detail 6) |
| W05 | Dew water saves 144-185 MWh, 130-167 t CO2 and US$82,402 of desalination per year (0.0166 % of Bahrain's municipal water) | doc 00 C6 | 144-185 MWh/yr | scales with W03 | 3708.00 | **WRONG** | follows W03 (detail 9) |
| W06 | Using the dew water in evaporative HVAC saves up to 8.62 GWh/yr more | doc 00 C7 | 8.62 GWh/yr | scales with W03 | 3708.00 | **WRONG** | follows W03 (detail 9) |
| W07 | Fog mesh yields 2.4-2.8 L per hour per 2 m2 panel | doc 02 3.2 (2.4); doc 00 C4 (2.8) | 2.4-2.8 L/h | 0.173 (0.72) L/h per panel | 13.89 | **WRONG** | rule (number) |
| W08 | Peak day of 35 L/m2 on a full fog day (doc 00 gets 37.3) | doc 00 C4; doc 02 6.1 | 35 L/m2/day | 1.38 (5.76) L/m2/day | 22.79 | **WRONG** | rule (number) |
| W09 | Facade gives 500-2,000 L/m2/yr (dew + ~63 fog hours); 2.5-10 million L for 5,000 m2 | doc 00 C5; doc 02 6.2 | 500-2,000 L/m2/yr | 0.74 (3.08) L/m2/yr | 675.68 | **WRONG** | rule (number) |
| W10 | Harvested water in evaporative HVAC loops cuts cooling energy by 15-20 % | doc 02 5.1 | 15-20 % | 0.00234 (0.0144) % of cooling | 6418.29 | **WRONG** | rule (number) |
| W11 | Fog system offsets 100-150 kg CO2 per m2 facade per year | doc 02 6.2 | 100-150 kg/m2/yr | scales with W10 | 6418.29 | **WRONG** | follows W10 (detail 9) |
| W12 | Water costs < US$0.05/L; payback 3-5 yr commercial, 5-7 yr residential | doc 02 6.2 | < US$0.05/L | - |  | **NOT TESTED** | not tested |
| W13a | mesh coating "passed" > 1,000 h of continuous simulated solar irradiance (UV) (part of: 316L + TiO2 mesh "PASSED" > 1,000 h UV and >= 1,000 h salt spray; > 80 % self-cleaning after 1 year of field operation (note: the text says these tests were done, but the README says no layer was built or tested)) | doc 02 4.2 | - | - |  | **NOT TESTED** | not tested |
| W13b | mesh coating "passed" >= 1,000 h ASTM B117 salt spray without micro-pitting (part of: 316L + TiO2 mesh "PASSED" > 1,000 h UV and >= 1,000 h salt spray; > 80 % self-cleaning after 1 year of field operation (note: the text says these tests were done, but the README says no layer was built or tested)) | doc 02 4.2 | - | - |  | **NOT TESTED** | not tested |
| W13c | > 80 % organic particle clearing efficiency after 1 year of field operation (part of: 316L + TiO2 mesh "PASSED" > 1,000 h UV and >= 1,000 h salt spray; > 80 % self-cleaning after 1 year of field operation (note: the text says these tests were done, but the README says no layer was built or tested)) | doc 02 4.2 | - | - |  | **NOT TESTED** | not tested |
| W14 | 350 um pores and 35-45 deg tilt solve clogging, re-evaporation and stagnation | doc 02 3.3, 7 | - | - |  | **NOT TESTED** | not tested |
| W15 | 316L mesh lasts 15-25 years outdoors (doc 02 6.2 uses a 10-15 yr life - the document disagrees with itself) | doc 02 4.1, 6.2 | 15-25 yr | both cases: see working |  | **PARTLY** | rule B (mesh plan section 10) |
| W16 | Dropwise condensation 50-100 W/m2 vs filmwise 5-10 W/m2 | doc 02 3.1 | - | - |  | **NOT TESTED** | not tested |
| W17 | Static vapour condensation gives 0.036 kg/h per panel (mass-transfer coefficient 0.0005 kg/m2.s) | doc 02 3.2 | - | - |  | **NOT TESTED** | not tested |
| W18 | Benchmark yields: CloudFisher 3-30, Chile 1-10, IIT Ropar 10-25, Namibia 12-28 L/m2/day | doc 02 6.1 | - | - |  | **NOT TESTED** | not tested |
| P01 | 10-20 mm facade PCM stores 0.6-1.0 kWh/m2 | doc 03 9; doc 00 D2 | 0.6-1.0 kWh/m2 | 10 mm: 0.42; 20 mm: 0.85 kWh/m2 |  | **PARTLY** | judgement (detail 6) |
| P02 | PCM gives 60-100 MWh of DAILY heat storage for the tower | doc 00 D2; README | 60-100 MWh/day | full melt-refreeze cycle on 1 % of wall-days |  | **WRONG** | judgement (detail 6) |
| P03 | PCM takes 3.33-5.56 MW off the afternoon peak | doc 00 D3; README | 3.33-5.56 MW | 0 (0.04) MW | inf | **WRONG** | rule (number) |
| P04 | PCM melts by day and refreezes at night (12-24 h recharge) | doc 03 6, 10 | daily cycle | full cycle on 1 % of wall-days |  | **WRONG** | judgement (detail 6) |
| P05 | Night purge (vents open when outdoor air <= setpoint - 2 C) is the PRIMARY way to refreeze the PCM | doc 03 6 | primary refreeze method | 0 of 184 May-Oct nights reach 22 C |  | **PARTLY** | judgement (detail 6) - decided by Pratham |
| P06 | PCM delays heat by 6-12 h / keeps rooms cooler | doc 03 2 | noticeable delay | hottest room after 8 h: -0.1 to +0.1 C |  | **WRONG** | judgement (detail 6) |
| P11 | Rooftop sky panels ensure complete re-solidification on warm summer nights | doc 03 6 | complete refreeze | doc 00 D5 (the project's own calculation): 11-37 % of the nightly refreeze |  | **WRONG** | judgement (detail 6) |
| P07 | Rooftop sky panels give 11-37 % of the nightly refreeze (0.86-1.72 GWh/yr) | doc 00 D5 | 0.86-1.72 GWh/yr | - |  | **NOT TESTED** | not tested |
| P08 | With the coating, the PCM holds 67-141 % of the absorbed sun heat | doc 00 D4 | 67-141 % | - |  | **NOT TESTED** | not tested |
| P09 | >= 90 % latent heat kept after 3,000 cycles; 80-90 % after 5-10 yr | doc 03 2, 12 | >= 90 % | - |  | **NOT TESTED** | not tested |
| P10 | Design specs: conductivity >= 0.8 W/m.K, cassette gradient < 2-3 C, roof cassettes 0.8-1.5 kWh/m2, plaster 0.2-0.4 kWh/m2, modules <= 30 kg | doc 03 3-5, 9; doc 00 D2 | - | - |  | **NOT TESTED** | not tested |
| K01 | Tiles capture 79.5 t CO2/yr (0.09 mmol/g x 550 g x 2 cycles/day) | doc 00 E1; doc 04 6; README | 79.5 t/yr | 79.5 t/yr with the doc's own inputs (range 13-1325) |  | **NOT TESTED** | not tested (arithmetic checked) |
| K03 | Regeneration energy 50-101 MJ/kg CO2 is reasonable ("not unexpected") for direct air capture | doc 04 6 | reasonable | 76 GJ/t = 10.8x commercial DAC |  | **PARTLY** | judgement (detail 6) - decided by Pratham |
| K04 | A fan under 0.20 W per tile keeps the tile carbon-negative | doc 00 E3-E4 | < 0.20 W | holds only with wind-driven flow or a tiny sorbent face |  | **PARTLY** | judgement (detail 6) |
| K05 | Tiles stay carbon-negative (net CO2 removal) | doc 00 E4-E5 | net removal | grid heat: -1516 t/yr (adds CO2); free solar heat: about zero (-7 t/yr) |  | **WRONG** | judgement (detail 6) |
| K06 | Regeneration can be fully solar-powered with a 0.05-0.10 m2 collector per tile | doc 00 E5 | 0.05-0.10 m2 | 0.098 (0.091) m2 per tile | 1.00 | **RIGHT** | rule (number) |
| K07 | Regeneration temperature (40-80 C, 85-95 C in doc 04; 50-80 C in doc 00 E5); cycle 120 min vs 2 cycles/day | doc 04 4, 5, 11; doc 00 E5 | - | - |  | **NOT TESTED** | not tested |
| K08 | Material claims: ZIF-8 front layer keeps water out; UiO-66-NH2 + amines water-stable and selective at 400 ppm; pressure drop 45-90 Pa | doc 04 5, 7 | - | - |  | **NOT TESTED** | not tested |
| K10 | Cassette lifetimes and "no toxic amine vapours" | doc 04 | - | - |  | **NOT TESTED** | not tested |
| K09 | Each tile needs only 0.26-0.51 m3/h of air; wind alone is enough on upper floors | doc 00 E3 | 0.26-0.51 m3/h | - |  | **NOT TESTED** | not tested |
| S01 | 1 t Ca(OH)2 binds about 0.59 t CO2 | doc 05 2 | 0.59 t | 0.594 t CO2 per t | 1.00 | **RIGHT** | rule (number) |
| S02 | 1 t Ca(OH)2 binds about 0.44 t CO2 | doc 05b 2 | 0.44 t | 0.594 t CO2 per t | 1.23 | **PARTLY** | rule (number) |
| S03 | MgO binds 1.09 t CO2 per t (about 1.8x more than Ca(OH)2); 133.9 t Ca(OH)2 or 72.8 t MgO a year | doc 00 F1; README | 1.092 t per t | 1.09 t CO2 per t | 1.00 | **RIGHT** | rule (number) |
| S04 | Mineral storage locks the CO2 away (net storage) | doc 05/05b; doc 00 F1 | net storage | making the lime emits 189 t to lock up 80 t: net +110 t/yr |  | **WRONG** | judgement (detail 6) |
| S05 | Microcapsules are made by bubbling CO2 into a Ca(OH)2 slurry | doc 05 / 05b manufacturing | design step | converts the capsules to CaCO3 in the factory |  | **WRONG** | judgement (detail 6) |
| S06 | "On-demand extraction" by heating to 900-1,000 C closes the loop | doc 05 | closed loop | releases the stored CO2 again |  | **WRONG** | judgement (detail 6) |
| S07 | A 0.2 m3 foam panel holds 40 kg CO2 (200 kg/m3) | doc 05, 05b | 40 kg | 3.6 (10.6) kg per panel | 10.00 | **WRONG** | rule (number) |
| S08 | Microcapsules store about 250 kg CO2 per m3 | doc 05 | 250 kg/m3 | 536 (417) kg/m3 | 1.95 | **PARTLY** | rule (number) |
| S10 | Energy needs of the storage methods; basis "100,000 m2 floor area" (doc 05b) vs "100,000 m2 facade" (doc 00) | doc 05 (Low vs High energy), 05b | - | - |  | **NOT TESTED** | not tested |
| S09 | Storage needs only 318 m3/yr; 12.6x margin; zero overpressure or leak risk; foam releases CO2 at 50-80 C | doc 00 F2; doc 05, 05b | - | - |  | **NOT TESTED** | not tested |
| G01 | Each 0.1 W sensor node needs only ~94 cm2 of thin-film PV | doc 00 G1 | 94 cm2 | 188 (91.5) cm2 per node | 1.81 | **PARTLY** | rule (number) |
| G02 | Sensor network uses 29.2-87.6 MWh/yr | doc 00 G1 | 29.2-87.6 MWh/yr | 44 MWh/yr | 1.00 | **RIGHT** | rule (number) |
| G06 | Each node's PV is under 1 % of its patch of wall | doc 00 G1 | < 1 % | 0.935 (0.3) % of wall patch | 1.00 | **RIGHT** | rule (number) |
| G03 | The whole layer is self-powered | doc 06 4; doc 00 G1 | self-sustained | sensors yes; edge computers and actuators not in the budget |  | **PARTLY** | judgement (detail 6) |
| G04 | GO/MXene sensors work on an outdoor facade (doc 06 gives no lifetime) | doc 06 1 | works on a facade | MXene oxidises in humid air within weeks-months |  | **PARTLY** | judgement (detail 6) - decided by Pratham |
| G05 | Electrochromic film, thermoelectric generators, edge AI / digital twin, micro-pumps | doc 06 2-4 | - | - |  | **NOT TESTED** | not tested |
| H01 | Total saving 21.1-32.0 GWh/yr | doc 00 H1; README | 21.1-32.0 GWh/yr | 2.32 (4.33) GWh/yr | 9.08 | **WRONG** | rule (number) |
| H02 | 19,106-28,980 t CO2/yr (191-290 kg/m2); 4,153-6,300 cars; 0.049-0.074 % of Bahrain's CO2 | doc 00 H1; README | 19,106-28,980 t/yr | scales with H01 | 9.08 | **WRONG** | follows H01 (detail 9) |
| H03 | US$1.88-2.81 million/yr (BHD 0.71-1.06 million) | doc 00 H1; README | US$1.88-2.81 M/yr | scales with H01 | 9.08 | **WRONG** | follows H01 (detail 9) |
| H04 | 0.056-0.086 % of Bahrain's electricity; 12-18 towers would cut 1 % | doc 00 H2 | 12-18 towers | scales with H01 | 9.08 | **WRONG** | follows H01 (detail 9) |
| I01 | Office tower uses 164 kWh per m2 of floor per year | doc 00 B4 [S5]; README | 164 kWh/m2/yr | 388 (232) kWh/m2/yr | 2.15 | **PARTLY** | rule (number) |
| I02 | Air-conditioning = 60 % of building electricity | doc 00 B4 [S3]; README | 60 % | 53.4 % | 1.01 | **PARTLY** | rule (number) |
| I03 | Bahrain grid: 0.902 kg CO2 per kWh | doc 00 [S2]; README | 0.902 kg/kWh | 0.568 (0.902) kg CO2/kWh | 1.43 | **PARTLY** | rule (number) |
| I04 | Average wall gets 928 kWh/m2/yr of sun | doc 00 A4 [S6] | 928 kWh/m2/yr | 979 kWh/m2/yr | 1.00 | **RIGHT** | rule (number) |
| I05 | Air-conditioner COP = 3.0; tariff 32 fils/kWh | doc 00 0 | - | - |  | **NOT TESTED** | not tested |
| I06 | Humid season = 230 nights, 2,639 night hours a year | doc 00 C2 | 230 nights, 2,639 h | 230 nights, 2,639.3 h |  | **RIGHT** | arithmetic check |
| I07a | N wall gets 4.0 MJ/m2/day of sun (published Bahrain measurement) | doc 00 A4 [S6] | 4.0 MJ/m2/day | 5.1 MJ/m2/day | 1.16 | **PARTLY** | rule (number) |
| I07b | E wall gets 9.4 MJ/m2/day of sun (published Bahrain measurement) | doc 00 A4 [S6] | 9.4 MJ/m2/day | 9.89 MJ/m2/day | 1.00 | **RIGHT** | rule (number) |
| I07c | S wall gets 11.9 MJ/m2/day of sun (published Bahrain measurement) | doc 00 A4 [S6] | 11.9 MJ/m2/day | 12 MJ/m2/day | 1.00 | **RIGHT** | rule (number) |
| I07d | W wall gets 11.3 MJ/m2/day of sun (published Bahrain measurement) | doc 00 A4 [S6] | 11.3 MJ/m2/day | 11.6 MJ/m2/day | 1.00 | **RIGHT** | rule (number) |
| I08 | Roof gets 2,281 kWh/m2/yr of sun | doc 00 A4 | 2,281 kWh/m2/yr | - |  | **NOT TESTED** | not tested |
| A01 | Daytime dew point 22.9-33.4 C (38.5-41.6 C, 41-64 % RH) | doc 00 A1 | 22.9-33.4 C | 22.91-33.40 C |  | **RIGHT** | arithmetic check |
| A02 | Bahrain summer air holds 19.4-35.4 g water per m3 | doc 00 A3 | 19.4-35.4 g/m3 | 19.39-35.38 g/m3 |  | **RIGHT** | arithmetic check |
| A03 | Air holds 0.711 g CO2 per m3 (415 ppm, 40 C) | doc 00 E2 | 0.711 g/m3 | 0.711 g/m3 | 1.00 | **RIGHT** | rule (number) |
| A04 | Dew point of 20 C, 90 % RH air is about 18 C | doc 02 2.1 | 18 C | 18.3 C | 1.00 | **RIGHT** | rule (number) |
| A05 | PCM sizing examples: 80 kWh -> 1,440 kg (x1.6 = ~2,300 kg); 2 kW x 2 h = 4 kWh -> 72 kg | doc 03 9; doc 00 D1 | 1,440 / 2,300 / 72 kg | 1,440 / 2,304 / 72 kg |  | **RIGHT** | arithmetic check |
| A06 | Filler mix shares add up to the whole filler (100 %) | doc 01 8.1 | 100 % | 92.3-98.5 % |  | **PARTLY** | arithmetic check |
| A07 | Fog formula gives 2.4 L/h per panel (doc 02 own inputs) | doc 02 3.2 | 2.4 L/h | 2.76 L/h | 1.05 | **PARTLY** | rule (number) |
| A08 | Direct air capture is about 0.4 % of the CO2 total | README 2 | 0.4 % | 0.345 (0.416) % | 1.04 | **PARTLY** | rule (number) |
| E01 | Recorded file has 2,592 readings | README 1 | 2,592 | 2,592 rows | 1.00 | **RIGHT** | rule (number) |
| E02 | Lowest surface-minus-dew-point gap +3.4 C at 19:21 on 12 Nov | README 1 | +3.4 C | 3.45 C | 1.00 | **RIGHT** | rule (number) |
| E03 | > 2 C alert fired on 48 readings | README 1 | 48 | 48 readings | 1.00 | **RIGHT** | rule (number) |
| E04 | Outside humidity spiked up to 78.4 % RH | README 1 | 78.4 % | 78.4 % RH | 1.00 | **RIGHT** | rule (number) |
| E05 | Two sessions, a reading every ~2.5 s, the README ranges, gap 7.8 -> 3.4 C in 30 s, STANDBY on every row, Magnus constants differ by < 0.01 C | README 1 | as listed in README | 2 sessions (2026-11-11 22:14-..., 2026-11-12); mean step between consecutive readings 2.51 s (2-3 s, timestamps in whole seconds); outside 26.5-31.3 C, 55.6-78.4 % RH; surface 26.5-30.8 C, 56.1-68.1 % RH; gap 7.8 -> 3.4 C within 30 s; STANDBY (gap > 0) on 2592 of 2592 rows; Magnus-constant difference max 0.005 C |  | **RIGHT** | data check |
