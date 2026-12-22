# Independent review: fog-mesh exposure check (W13a-c, W15), 15 Dec 2026

Reviewer: separate agent with no memory of how the work was made. I worked only in a copy (/tmp/rv) and did not edit the original files.

## Verdict (first)

- **The analysis reproduces.** I re-ran `mesh_exposure.py` and `v1_timing_diagnosis.py`. Every results file is byte-identical to the committed one except one cell, which is a small rounding bug (F16). The diagnosis numbers match the write-up.
- **The ratings follow the rules fixed before the run.** W13a, W13b and W13c are NOT TESTED (plan s10). W15 is PARTLY under rule B. The claims table csv has 107 rows: RIGHT 21, PARTLY 20, WRONG 29, NOT TESTED 37. Its W13a-c and W15 rows match `mesh_ratings.csv`.
- **My key numbers agree, worked out a separate way:** V1 per-wall differences, 194 UV-days, 369 ug/cm2, 211.7 / 4.2 years, 0 dew hours, and wire 0.04-0.12 C below air at night.
- **No finding changes a rating as the rules and inputs stand. But two input choices could change W15 from PARTLY to RIGHT,** and Pratham should decide them:
  1. doc 02 says "350 um 316L **wire** matrix" (F05). The write-up says doc 02 gives no wire size. Under rule B, any wire of 0.16 mm or more gives RIGHT (F06).
  2. The plateau case uses the worst-case 80 um pit bound for every Bahrain condition. The plan (s8 ii) said to match it to Bahrain's salt and humidity, and this change is not declared (F07).
- **Real errors found:**
  - The weather file's sunlight data are about 30 min off from the time convention that both this check and Part 0 use (F01). The effect on the mesh numbers is under 1 %, but East/West wall results elsewhere in the project may be affected.
  - The UV test is assumed to be G154 cycle 1, but doc 02 says "continuous simulated solar" (F04). Only the context number changes (about 115-291 days instead of 194).
  - `CLAIMS_TABLE.md` is stale (F15).
  - A rounding bug in the air-row time of wetness (F16).
- **Wording:** the write-up never calls the results measured or a lab test. That part is good. But it over-claims in a few places: the "Proof"/"settles" sentences (F02, F03), "published ways of growing pits" and "the bound is reached" (F08), and "measured Gulf ranges 5-60" (F12). It also misses some limits (F10, F11, F14, F17, F19, F20, F21).
- **The two statements I was asked to judge:**
  - The ISO 9223:1992 "t3 / S1" statement is **correct** (tau3 = 250-2,500 h/yr; S1 = 3-60 mg/m2/day). Small notes are in F13.
  - "The plateau-case outcome depends only on wire radius vs 80 um" is **correct inside the model**. It is true by construction, not a finding (F09).

## 1. Re-run (task 1)

| Item | Result |
|---|---|
| Environment here | pvlib 0.16.1, numpy 2.5.3, pandas 3.0.5, scipy 1.18.1 (committed run: numpy 1.26.4, pandas 2.1.4) |
| mesh_exposure.py | 9 of 10 csv/md result files identical. `mesh_wetness.csv` differs in ONE cell: air row `tow_wire_h` 721 here vs 723 committed. The correct value is 702; the cause is rounding at RH exactly 80 % (F16). The versions only matter for this cell. |
| v1_timing_diagnosis.py | Same as the write-up: run-1 Perez E +32.45 %, W -16.96 %; fixed timing with isotropic sky within 0.02 % on every wall. Run-1 four-wall average: Perez +3.68 %, isotropic +0.01 %. The csv is not in the upload; my re-run copy is `rerun_v1_timing_diagnosis.csv`. |
| Run-1 V2 47.0 %, V3 2.45e-11 | Not in any uploaded file; I reproduced both exactly with the run-1 timing. |

## 2. Independent recomputation (task 2): own code in `scripts/`

| Number | Write-up | Mine (separate route) | Script |
|---|---|---|---|
| V1 isotropic, run-2 timing, N/E/S/W | within 0.02 % | -0.02 / -0.01 / +0.02 / 0.00 % | r1 (own EPW reader, own NOAA sun) |
| V1 Perez, N/E/S/W/all | -7.95 / +4.46 / +5.37 / +8.07 / +4.19 | -7.77 / +4.82 / +5.67 / +7.96 / +4.37 (small gap = my simpler sun-distance factor, no refraction) | r1 |
| ASTM G154 cycle 1 dose | 593.3 Wh/m2/nm | 0.89 x 1000 x 8/12 = 593.3 | r2 |
| UV-days, S 40 deg | 194.3 (dusty 221.5) | 194.4 (dusty 221.6); other scaling method 199.0 | r2 |
| Likely salt dose | 369 ug/cm2 | 369.0 (median longest dry spell 205 d; a different rain model gives 204 d = 367) | r4 |
| Median years to failure, likely wire | 211.7 / 4.2 | exact grid 213.8 / 4.2; Monte Carlo 212.6 / 4.2 (211.7 vs 213.8 is Monte Carlo noise in a long tail) | r4 |
| Dew on wire | 0 h | 0 h in all cases, also with calm-air convection and with the wire seeing the whole sky | r3 |
| Wire minus air, night mean | -0.12 / -0.07 / -0.04 C | -0.115 / -0.067 / -0.036 C | r3 |

Physics and code checked with no error found:
- POA (Perez, albedo 0.2) and SPECTRL2 use. pvlib clips cos(aoi) at 0 and returns wavelength in nm, so taking the value at 340 nm is right.
- G154 dose arithmetic; Churchill-Bernstein formula and units (h = Nu k / D); the long-wave terms; the Newton solver.
- ISO time-of-wetness rule; Greenspan deliquescence tables; the mg/m2 to ug/cm2 conversion (1 mg/m2 = 0.1 ug/cm2).
- Rain Monte Carlo (wrap-around year).
- Anchoring A = d5/5^n (5.2 x 5^0.6 = 13.66 um; 80/96^0.6 = 5.17 um); the 80 um cap; the plateau formula; rule B logic.

**Sun timing (F01).** The pvlib source confirms that `read_epw` labels file hour N as N-1 (the start of the hour). So "label + 30 min" is the EPW-standard mid-hour, and the code does what it says. But I also checked when the sunlight in THIS file actually happens, using my own sun code:
- It best fits the sun at the label itself (file hour - 1.0), not at mid-hour.
- With the run-2 timing, 410 hours show more sunlight on the ground than arrives at the top of the atmosphere, which is impossible. With the sun at the label there are 18.
- Morning and afternoon clearness are 0.56 vs 0.73 with run-2 timing, and 0.645 vs 0.650 with the sun at the label.

V1 cannot see this, because Part 0 uses the same convention. When I re-ran with the sun at the label, the mesh numbers barely moved (UV-days 193.1, NaCl hours within 7, dew still 0) and no rating changed. V1 against Part 0 would then fail (E +18.9 %), which means Part 0's East/West wall sun is probably off by roughly 10-14 %. Worth checking for Part 0 and the EnergyPlus runs.

## 3. Rules and claims table (task 3)
- Rule B is coded exactly as written in plan s10. The likely wire gives: power law "survives" (median 211.7 > 25, P = 0.0 < 0.10) and plateau "fails" (4.2 < 15), so the result is PARTLY. This is correct.
- W13a-c are NOT TESTED, as plan s4 and s10 require. All four claims-table rows match `mesh_ratings.csv`.
- Totals are correct: 107 rows, 21 / 20 / 29 / 37, with no duplicate IDs. But `CLAIMS_TABLE.md` is the old 105-row version (F15).
- Process note: rule B was chosen when its result could already be foreseen. The plan says so; the write-up should too (F20).

## 4. Write-up line check (task 4)
Every number in MESH_EXPOSURE.md is in a results, diagnostics or inputs file, or follows from one by arithmetic, with these exceptions:
- Run-1 V2 47.0 % and V3 2.45e-11 (F22). Not in any file, but I reproduced them.
- "lowest humidity 35 %". From the weather file; correct.
- "was 105: 21/19/29/36". In no uploaded file (F15).
- Commit hashes. Cannot be checked (F22).

## 5. Findings

Full detail is in `review_findings.csv` (id, severity, file, finding, evidence, suggested fix).

| ID | Severity | One line |
|---|---|---|
| F01 | ERROR (small, no rating change) | Weather-file sunlight is centred about 1 h before the file hour; run 2 puts the sun about 30 min late for this file; V1 cannot detect it. Mesh numbers change < 1 %. |
| F02 | WORDING | "Proof" and "settles the Part 0 contradiction" go too far: they show agreement with Part 0's convention only, and a four-wall 0.01 % also happens with the wrong timing. |
| F03 | WORDING | "four-wall average still within 0.01 %" applies to the isotropic sky only; run 1 (Perez) was +3.68 %. |
| F04 | ERROR (context number only) | doc 02 says "continuous simulated solar" UV, not G154 cycle 1; 1,000 h is about 115-291 days, not just 194. NOT TESTED unchanged. |
| F05 | ERROR (source statement; could change W15) | doc 02 does mention "350 um 316L wire matrix"; read as a wire size, W15 becomes RIGHT. Pratham must decide. |
| F06 | NOTE | W15 flips to RIGHT for wires of 0.16 mm or more; it hangs on 0.01 mm of an unsourced assumption. |
| F07 | NOTE (can decide PARTLY vs RIGHT) | Plateau case uses the worst-case 80 um bound, not one matched to Bahrain (plan s8 ii); undeclared deviation. |
| F08 | WORDING | "published ways of growing pits", "bound is reached after 4-6 years", "never fails" are over-claims. |
| F09 | NOTE (statement correct) | "Plateau outcome depends only on radius vs 80 um": correct, by construction. |
| F10 | WORDING | 369 is chloride, 600 is "salt"; if 600 is NaCl, the likely dose is AT the bound, not below. |
| F11 | NOTE (missing limit) | A thin wire probably catches more salt than a wet candle, so x1 under-states the dose. |
| F12 | WORDING | "measured Gulf ranges 5-60": 60 is a class limit, not a measurement; the S1 statement is circular. |
| F13 | NOTE (statement correct) | ISO 9223:1992 tau3 / S1 is correct; use 702 h (air) as the ISO figure; cite one edition. |
| F14 | WORDING (source status) | SOURCES_STATUS and inputs disagree on whether Chen & Kelly was read; the W15-deciding 80 um was not checked by a person; pit data are non-Gulf and the 20 um anchor is 304 steel. |
| F15 | ERROR (stale file) | CLAIMS_TABLE.md still shows 105 rows, 21/17/31/36, W15 NOT TESTED. |
| F16 | ERROR (minor code bug) | Air-row tow_wire_h 723 should be 702 (rounding at RH = 80 %). |
| F17 | NOTE | Wire time of wetness 784-806 vs 702: the gap is within the file's 1 % humidity resolution. |
| F18 | WORDING (minor) | 0.04-0.12 C is a night mean (single hours up to about 0.25 C); 430 W/m2.K is for the 0.10 mm wire. |
| F19 | WORDING | The W13c claim is about ORGANIC particles; reword the mineral-dust reason. |
| F20 | NOTE (process) | Rule B was chosen when its result could be foreseen; say so in the write-up. |
| F21 | NOTE | Undeclared deviations: no TiO2 UV-degradation check, no mesh water in the washing budget; V2 and V3 do not validate the wire physics. |
| F22 | NOTE | Cited files missing from the upload (diagnosis csv, ENVIRONMENT file, run-1 files, plan v1, git history). |
| F23 | NOTE | W13a-c evidence_type is "-". |
| F24 | NOTE | NaCl liquid hours are a lower bound (no efflorescence hysteresis). |
| F25 | NOTE | The shortwave-on-cylinder formula is rough; daytime only, no effect on the results. |

## 6. Would anything change a rating? (task 5)
- **As the rules and committed inputs stand: no.** W13a-c stay NOT TESTED and W15 stays PARTLY. F01, F04 and F16 change numbers slightly, not ratings.
- **Could change W15 (PARTLY to RIGHT):**
  - F05: if doc 02's "350 um wire matrix" means a 0.35 mm wire.
  - F06/F07: any wire of 0.16 mm or more, or a plateau bound matched to Bahrain that comes out below 75 um.
  - These are judgement calls for Pratham, not code errors. Nothing found points toward WRONG.
- **Real errors vs wording:**
  - Real: F01 (data timing), F04 (UV test reading), F05 (source statement), F15 (stale table), F16 (code rounding).
  - Wording: F02, F03, F08, F10, F12, F14, F18, F19.
  - The rest are notes.

## Files
- `review_findings.csv`
- `scripts/`:
  - `common_review.py`: own EPW reader and NOAA sun position
  - `r1_sun_timing_and_v1.py`
  - `r1b_irradiance_timing_scan.py`
  - `r2_uv340.py`
  - `r3_wire_heat_balance.py`
  - `r4_salt_and_pitting.py`
  - `r5_claims_and_files.py`

  Run with `SKY=<path to SkynovaX folder>` (default `/tmp/rv`).
- Outputs of the scripts: `r1_sun_timing_and_v1.csv`, `r1b_irradiance_timing_scan.csv`, `r2_uv340.csv`, `r3_wire_heat_balance.csv`, `r4_salt.csv`, `r4_pitting.csv`, `rerun_v1_timing_diagnosis.csv`.
