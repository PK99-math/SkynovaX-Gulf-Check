# Fog-mesh exposure check - results in plain language (15 Dec 2026, updated after the independent review)

**What this is:** a check of the 316L + TiO2 fog mesh claims (rows W13 and W15) using physics, standards and published
evidence, with the Bahrain weather file. **What this is NOT:** a lab test. No mesh was made and nothing was exposed to
UV, salt spray or weather. It cannot say whether a real coating would crack, peel or have pinholes.

Plan (rules fixed before any number): `MESH_EXPOSURE_PLAN.md` (sections 4, 8, 9, 10). Inputs and sources:
`inputs/mesh_inputs_and_sources.csv`, `SOURCES_STATUS.md`. Script: `scripts/mesh_exposure.py`. Every number below is in a
file in `results/`, `diagnostics/` or `review/`. Software: `ENVIRONMENT_2026-12-15_mesh.txt` (pvlib 0.16.1, numpy 1.26.4,
pandas 2.1.4). Independent review (separate agent): `review/`; what was changed because of it: `REVIEW_RESPONSE.md`.

## 1. Ratings (rules fixed before the run)

| Row | Claim (doc 02 section 4.2 wording) | Rating | Why (short) |
|---|---|---|---|
| W13a | "passed" > 1,000 h of continuous simulated solar irradiance | **NOT TESTED** | no test was done. For scale only: 1,000 h of lamp light gives the same 340-nm UV dose as about 115-291 days of Bahrain sun on a south-facing mesh (depends on the lamp, which doc 02 does not name) |
| W13b | "passed" >= 1,000 h ASTM B117 salt spray without micro-pitting | **NOT TESTED** | no test was done; salt-spray hours have no accepted conversion to outdoor years |
| W13c | > 80 % organic particle clearing after 1 year of field operation | **NOT TESTED** | no field use happened. TiO2 can remove organic dirt with light, but there are no field data for this coating |
| W15 | 316L mesh lasts 15-25 years outdoors | **PARTLY** | the two pit-growth cases used here disagree: in one the likely wire survives (median 212 yr), in the other it fails in about 4 years. Measured Gulf data agree that it depends on the site: on the Dubai shore, 316L pits passed the likely wire's failure depth within 2 years; 14 km inland there were no counted pits after 4 years (`GULF_FIELD_EVIDENCE.md`) |

The word "passed" in doc 02 stays unsupported (README: no layer was built or tested). Claims table re-run: 107 rows,
RIGHT 21 / PARTLY 20 / WRONG 29 / NOT TESTED 37 (was 105: 21 / 19 / 29 / 36 before the W13 split). The main verdicts do not change.

**How rule B was chosen (stated openly):** rule B for W15 was chosen and committed (e64b236) before the real run. The
pit-growth part uses only committed inputs and does not depend on the weather, so at that point the PARTLY result could
already be foreseen (the test run on scrambled weather showed it); this was stated before the choice (plan section 10). The
other option on the table, a salt-dose threshold not taken from any source, would have given RIGHT.

## 2. Validation (checked BEFORE using any result)

| Check | Pass limit (fixed before the run) | Run 1 | Run used |
|---|---|---|---|
| V1 pvlib sun on the 4 walls vs our Part 0 code | all four within 5 %, each wall within 10 % | **FAIL** (E +32.45 %, W -16.96 %) | **PASS** (all four +4.19 %; N -7.95, E +4.46, S +5.37, W +8.07 %) |
| V2 flat dew condenser, share of nights with dew | 27-55 % | 47.0 % (reproduced by the reviewer) | **PASS** 44.8 % |
| V3 wire heat balance closes every hour | residual < 1e-6 W/m2 | 2.45e-11 | **PASS** 2.45e-11 |
| V4 chloride model vs measured Gulf values | - | n/a | n/a (no chloride model built - section 7) |

**Run 1 failed V1 because of a bug in the script, found by V1.** pvlib labels each weather-file hour with its START (file
hour 1 -> 00:00); the script treated the label as the END and so put the sun one hour too early all year, giving the East
wall too much sun and the West wall too little. Fixed in one line (commit 8b42215); no rule or limit was changed; run 1's
files are kept as a record (commit 7c65342) and none of its results is used.
What the fix shows (`diagnostics/v1_timing_diagnosis.csv`): with the corrected timing and Part 0's simple (isotropic) sky,
pvlib matches Part 0 within 0.02 % on every wall. This shows the script now uses the SAME time convention as Part 0 (the
standard weather-file convention, also used by EnergyPlus). It does not show that this convention fits this particular file
- see section 7, limit 1. The 4-8 % left in the used run is the Perez sky (here) vs the isotropic sky (Part 0) - expected.
With the wrong timing and the isotropic sky, the four-wall average still agreed within 0.01 % (East and West errors cancel;
with the Perez sky it was +3.68 %), so only the per-wall limit caught the bug.
Side result: of the two Part 0 files that disagreed (pvlib check "0.01 %" vs "skipped"), the 0.01 % file reproduces.
V2 and V3 test the flat-plate dew model and the arithmetic of the heat balance; they do not test the thin-wire physics itself.

## 3. UV (W13a context) - `results/mesh_uv340.csv`
- Bahrain, mesh tilted 40 deg facing south: 1,114.7 Wh/m2/nm per year at 340 nm.
- doc 02 says "continuous simulated solar irradiance" and names no lamp or level, so a range is shown. 1,000 h of light
  at 340 nm equals:
  - xenon lamp at 0.35 W/m2/nm (ASTM G155 cycle 1, light always on): **114.6 days** of Bahrain sun;
  - UVA-340 lamp at 0.89 W/m2/nm, always on: **291.4 days**;
  - ASTM G154 cycle 1 (0.89, 8 h light + 4 h condensation, so 667 h of light): **194.3 days**;
  - with dusty air (aerosol depth 0.5, sensitivity) the UVA-340 continuous case is 332.3 days. Other orientations, tilts and cases: in the same file.
- So 1,000 h is about 4 to 10 months of Bahrain UV against a claimed 15-25 year life. This compares UV DOSE only - heat,
  moisture and spectrum differ, and there is no accepted way to turn test hours into outdoor years.
- Peak outdoor 340-nm level on the mesh: about 0.44-0.55 W/m2/nm.
- Not done (deviation from plan v2 point 4): no published check of whether the TiO2 coating itself degrades under UV.

## 4. Wetness at the wire - `results/mesh_wetness.csv`, `results/mesh_sensitivity_wetness.csv`, `review/r3_wire_heat_balance.csv`
- ISO 9223 time of wetness (RH > 80 %, T > 0 C): **702 h/yr** in the air. At the wire surface 784-806 h/yr - but 120
  hours in the file sit at exactly 80 % (humidity is stored in whole %), so this difference is within the file's resolution.
- **Dew on the wire: 0 hours.** A thin wire exchanges heat with the air very fast (median heat-transfer coefficient about
  434 W/m2.K in the 0.10 mm wire case and 511 in the 0.15 mm case), so at night it stays close to the air: on average
  0.04-0.12 C colder, at most about 0.25 C in single hours. The air in the file almost never reaches 100 % humidity. The
  reviewer found 0 hours also with calm-air convection and with the wire seeing the whole sky. A flat plate cools much more -
  that is why V2 finds dew on 44.8 % of nights. (Consistent with the dew finding W03.)
- **Salt film liquid on the wire:** NaCl 1,758-1,811 h/yr (about 20 % of the year). This is a lower bound: a salt film that is
  already wet stays liquid below this humidity until it dries. MgCl2 (part of sea salt): all 8,760 h - the lowest humidity in
  the weather file is 35 %, above MgCl2's 29-33 %, so a thin salty film on the metal is never fully dry.
- Sensitivity: no input changes these much (NaCl-liquid hours 1,764-1,819 across all one-at-a-time ranges; emissivity moves it most).

## 5. Salt and dust between washing rains - `results/mesh_salt_dust.csv`
- Bahrain has about 12.6 rain days a year (>= 1 mm) and none June-September. Monte Carlo (10,000 years): longest dry spell
  median 205 days, 90th percentile 245 days; average gap between washing rains 32.9 days.
- Chloride on the mesh before it is washed (likely chloride deposition 18 mg/m2/day): **369 ug/cm2** (median dry spell),
  441 (90th percentile). Bad case (60): 1,230-1,470. Good case (5): 102.5-122.5.
- For comparison, the published 316 maximum-pit bound (section 6) assumes 600 ug/cm2 of salt. The paper states the salt
  is assumed to be NaCl (free PDF, read 17 Dec), so its chloride part is about 364 ug/cm2 (600 x 35.45/58.44) - about the
  same as our likely 369, not below it.
- The mesh is assumed to catch chloride at the same rate as the standard wet-candle sampler (x1, ASSUMPTION). A thin wire
  probably catches more, so the salt dose is more likely too low than too high.
- Dust landing during the longest dry spell: likely 107.9 g/m2 (bad 330-395, good 40.5-48.4). Gulf dust is mostly mineral
  (carbonates, quartz). TiO2 light-driven cleaning does not remove mineral dust; it needs washing water. W13c is about organic
  particles only, so this does not rate W13c - but it means that even if W13c were true, the mesh would not stay clean in
  summer. (Water the mesh itself collects was not counted in this budget - deviation from plan v2 point 5.)

## 6. Pits through the wire (W15) - `results/mesh_pitting_grid.csv`, `results/mesh_pitting_mc.csv`
Failure = a pit deeper than the wire radius (ASSUMPTION; 0.25 and 0.75 of the diameter as sensitivity). Two cases, built
from published data (not taken whole from any paper), always shown together:
- **Anchored power law**: pit depth = A x t^n, with the 5-year depth 13.6-20 um and n 0.2-0.6 (published field values),
  capped at 80 um. Likely wire (0.15 mm, fails at 75 um): median **211.7 years** (the reviewer's exact value is 213.8; the
  difference is Monte Carlo noise), P(fail within 25 yr) = 0.0.
- **Severe-site plateau**: ASSUMES the deepest pit reaches the published 80 um maximum for 316 by year 4-6 and then stops.
  Likely wire: median **4.2 years**, P(fail within 25 yr) = 1.0. At 5 years this case is about 4-6 times deeper than the
  measured 5-year pit depths used to anchor the other case - it is a severe-site case.
- Rule B: the two cases disagree -> **PARTLY**.
- **Measured Gulf field data** (added after the run; the rating rule and the rating are unchanged; `GULF_FIELD_EVIDENCE.md`,
  `inputs/gulf_field_data.csv`): in a 4-year exposure program in Dubai and Riyadh (Mameng et al. 2016, 2017), 316L sheets on
  the shore (ISO 9223 class CX) had deepest pits of 80-120 um after 2 years and 98-185 um after 4 years. That is deeper than
  BOTH cases here, including the 80 um bound of the plateau case, so for a mesh right on the shore the plateau case is not
  pessimistic enough: a 0.15 mm wire would be pierced in about 2 years. 14 km inland (class C1) there was only etching under
  25 um after 4 years, which fits the anchored case; Riyadh showed nothing. No data exist between 0 and 14 km, and none past 4
  years. This supports PARTLY: the claim fails at the shore and is unproven inland. The SkynovaX documents
  give no site or distance from the sea for the tower (confirmed by the author), so neither measured case can be picked.

What decides it, honestly:
- By the way the plateau case is built, its answer depends only on whether the wire radius is below 80 um. The likely wire
  (radius 75 um) is just below; a wire thicker than 0.16 mm would survive this case too, and W15 would be RIGHT under rule B.
  So **wire diameter is the single most important unknown**. Doc 02 gives "350 um" as the pore size (one sentence says
  "350 um 316L wire matrix"; Pratham, the author, confirmed it means the holes), so wire size is an ASSUMPTION
  (0.10 / 0.15 / 0.25 mm). Thick wire (0.25 mm): no failure in either case - but only because pits are capped at 80 um and
  crevices are not modelled. Thin wire (0.10 mm): plateau fails in 1.5 yr; power law median 77.6 yr.
- Plan section 8 said the plateau bound would be matched to Bahrain's salt load and humidity. The script instead uses the
  80 um bound (from 98 % humidity and 600 ug/cm2 salt) for all Bahrain conditions. This change was not declared before the
  run; it is declared here (Pratham, 15 Dec: keep the version committed before the run). Bahrain's likely salt load is about
  the same as the bound case or lower; the bad case (1,230+) is higher; the MgCl2 film never dries.
- Inside the power-law case, the growth exponent n matters most (rank correlation with life -0.97); the 5-year depth less (-0.24).
- Where the pit data come from: Japan (Okinawa, Ishii 2014, on 304 steel - used as an upper value for 316), the US coast (Kure
  Beach, secondary), and the Chen & Kelly 2010 bound - later read from the publisher's free PDF (17 Dec, through a fetch tool's account): 80 um
  for 316 at 98 % RH, 600 ug/cm2 NaCl, 25 C, and 96 years to reach it under the Muto power law (n 0.6) - all confirmed,
  and checked by eye in the PDF by Pratham (SOURCES_STATUS.md, update 17 Dec). None of the model inputs
  is from the Gulf. The Gulf field program (Dubai, Riyadh) was read in full later and is used as a check only (bullet above);
  its numbers do not feed the model.

## 7. Limits and deviations (stated openly)
1. **Weather-file sun timing (review F01).** The sunlight in this weather file (ERA5-based) fits the sun's position best at
   the START of each file hour, about 30 min earlier than the standard convention used here, in Part 0 and in EnergyPlus
   (`review/r1b_irradiance_timing_scan.csv`: with the standard timing, mornings look much hazier than afternoons and 410 hours
   have more sun at the ground than reaches the top of the atmosphere; at the start of the hour this drops to 18 and morning
   and afternoon match). Effect here is small: UV-days 194.4 -> 193.2 in the reviewer's own code (`review/r2_uv340.csv`),
   no rating changes. The standard timing was kept so the mesh check matches Part 0 and EnergyPlus. The effect on Part 0
   and the EnergyPlus results was checked separately and is reported as an uncertainty (WeatherTiming_Check/WEATHER_TIMING.md).
2. Not a lab test; no coating quality (cracks, pinholes, adhesion) can be judged.
3. No chloride deposition MODEL was built (plan v2 point 2). Values used: Abu Dhabi measurements 5-18 mg/m2/day; the bad value
   60 is the top of ISO 9223 class S1 (Kuwait coastal sites were reported as S1), not a measurement. Bahrain's own chloride
   deposition has not been measured in any source found. V4 therefore does not apply.
4. An ISO 9223 corrosivity category was planned but not computed by the script. For classification only: time of wetness
   702 h/yr (air) is class t3 (250-2,500 h) in the ISO 9223:1992 classes; the chloride class depends on the assumed range
   (above), so it is not a separate finding. ISO 9223 rates are for carbon steel, zinc, copper and aluminium, not stainless steel.
5. Pit-growth inputs come from abstracts or tool summaries of papers (section 6). The Gulf field papers were read in full,
   but only as a check, not as model inputs. The pitting Monte Carlo is run separately
   for each case and wire size (mixing cases would make the probability meaningless).
6. Wire size, absorptance, emissivity, the wind factor at the mesh and the salt capture factor are ASSUMPTIONS with ranges.
   The sunlight-on-a-round-wire formula is rough; it affects daytime wire temperature only.
7. Crevices at wire crossings, welds and frames (where stainless steel usually corrodes first) were not modelled.
8. Weather is one typical year from the airport (drier inland afternoons not modelled); rain normals 1991-2020.
9. Not done from plan v2: TiO2 UV-stability check (point 4); mesh-collected water in the washing budget (point 5).
10. The 80 um bound for 316 (Chen & Kelly 2010) is exceeded by measured Gulf shore data (98-185 um at 4 years). The model's
    salt build-up (likely 369 ug/cm2) is 15-30 times more than the salt found on the Gulf samples (12.6-24.8 ug/cm2); the two
    measure different things, but it suggests the build-up is too high (`GULF_FIELD_EVIDENCE.md` section 4).

## 8. Files
results: mesh_validation.csv, mesh_v1_pvlib_vs_part0.csv, mesh_uv340.csv, mesh_wetness.csv, mesh_sensitivity_wetness.csv,
mesh_salt_dust.csv, mesh_pitting_grid.csv, mesh_pitting_mc.csv, mesh_ratings.csv, mesh_run_info.json, MESH_EXPOSURE_RESULTS.md.
Gulf field check: GULF_FIELD_EVIDENCE.md, inputs/gulf_field_data.csv (the papers themselves are not in this repository).
diagnostics: v1_timing_diagnosis.py / .csv. review: REVIEW_SUMMARY.md, review_findings.csv, the reviewer's scripts and csvs.
REVIEW_RESPONSE.md. Claims table: Gap4_Check/results/claims_table.csv, CLAIMS_TABLE.md.
