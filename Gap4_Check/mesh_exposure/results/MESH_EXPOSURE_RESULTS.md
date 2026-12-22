# Mesh exposure check - raw results (written by mesh_exposure.py; FIRST-PRINCIPLES + STANDARDS + PUBLISHED EVIDENCE, NOT a lab test)

## Validation
- V1 pvlib vs Part 0 sun on walls (all four within 5 %, each within 10 %): 4.19 % (all four) -> PASS
- V2 flat dew condenser: share of nights with dew in the field range 27-55 %: 44.8 % -> PASS
- V3 wire heat balance closes every hour (max residual < 1e-6 W/m2): 2.45e-11 -> PASS
- V4 chloride model vs measured Gulf values: not applicable: no chloride model was built (measured Gulf ranges used directly) -> n/a

## Ratings (rules fixed in MESH_EXPOSURE_PLAN.md section 4 and in this script before the run)
- W13a NOT TESTED: no test was done; for scale (doc 02 names no lamp or level), 1,000 h of light gives the 340-nm UV dose of about 114.6-291.4 days of Bahrain sun on a south-facing mesh (continuous xenon at 0.35 W/m2/nm to continuous UVA-340 at 0.89; ASTM G154 cycle 1 with 8 h light per 12 h: 194.3 days; dusty air: up to 332.3 days), vs the 15-25 yr life claimed; dose only - heat, moisture and spectrum differences mean there is no accepted conversion
- W13b NOT TESTED: no test was done; salt-spray hours have no accepted conversion to outdoor years
- W13c NOT TESTED: no field operation happened; TiO2 light-driven oxidation can remove organic dirt (the claim is about organic particles only), but no field data exist for this coating; note: Gulf dust is mostly mineral, which the claim does not cover and which needs washing water - there is no washing rain June-September (see mesh_salt_dust.csv)
- W15 PARTLY: rule B (both cases must agree); likely wire 0.15 mm, failure depth 75 um: anchored power law: survives (median 211.7 yr, P(fail <= 25 yr) 0.0); severe-site plateau: fails (median 4.2 yr, P(fail <= 25 yr) 1.0); likely salt dose before washing 369.0 ug/cm2 (bound case used 600.0)

Details: mesh_uv340.csv, mesh_wetness.csv, mesh_sensitivity_wetness.csv, mesh_salt_dust.csv, mesh_pitting_grid.csv, mesh_pitting_mc.csv, mesh_v1_pvlib_vs_part0.csv, mesh_validation.csv, mesh_run_info.json.
