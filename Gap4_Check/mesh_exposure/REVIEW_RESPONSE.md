# Mesh exposure check - response to the independent review (15 Dec 2026)
Review: review/REVIEW_SUMMARY.md and review/review_findings.csv (separate agent, no memory of the work; it re-ran both
scripts and recomputed the key numbers with its own code). Verdict: work reproduces; ratings follow the rules fixed before
the run; no finding changes a rating as the rules and inputs stand. Claude checked F01, F04, F05 and F19 itself before acting.
Decisions marked (P) were made by Pratham on 15 Dec after Claude showed what each choice would do to the rating.

| Finding | Severity (reviewer) | What was done |
|---|---|---|
| F01 weather-file sunlight centred ~1 h before the file hour (30 min off the standard convention) | ERROR, no rating change | Confirmed by Claude with a separate scan (best fit at the start of the hour; standard timing gives morning/afternoon clearness 0.54/0.75). Standard timing KEPT in the mesh check so it matches Part 0 and EnergyPlus; stated as limit 1 with the reviewer's sensitivity (UV-days 194.4 -> 193.2). (P) Size of the effect on Part 0 and EnergyPlus: separate check, plan first. |
| F02 "proof" / "settles" too strong | WORDING | Reworded: shows the same convention as Part 0, not that it fits the file. |
| F03 four-wall average within 0.01 % only for isotropic sky | WORDING | Fixed (Perez +3.68 % stated). |
| F04 doc 02 says "continuous simulated solar irradiance", not G154 cycle 1 | ERROR, context only | Script: W13a context now a range, 114.6-291.4 days (continuous xenon 0.35 to continuous UVA-340 0.89; G154 cycle 1 194.3 kept). Input row uv_test_continuous added (after the run, logged). W13a stays NOT TESTED. |
| F05 doc 02 para 77 "350 um 316L wire matrix" | ERROR, statement about a source | Checked: paras 36 and 124 give 350 um as pore size. (P) Pratham (author): it means the holes. Wire size stays ASSUMPTION; write-up and inputs corrected; W15 stays PARTLY; the 0.16 mm threshold is stated. |
| F06 rating hangs on 0.01 mm of an assumed wire size | NOTE | Stated in section 6. |
| F07 plateau case not matched to Bahrain conditions (plan section 8) - undeclared | NOTE | (P) Keep the version committed before the run; declared openly in section 6. |
| F08 over-claims ("published ways", "is reached", "never fails") | WORDING | Reworded. |
| F09 plateau statement true by construction | NOTE | Stated. |
| F10 369 is chloride; 600 is "salt" | WORDING | Stated; if 600 is NaCl its chloride part is ~364, about equal to 369. |
| F11 x1 capture likely understates the dose | NOTE | Added. |
| F12 "measured 5-60" wrong; S1 circular | WORDING | Fixed (60 = top of class S1, not a measurement). |
| F13 use 702 h (air); one ISO edition | NOTE | Fixed. |
| F14 source status inconsistent; 80 um not checked by a person; no Gulf pit data | WORDING | SOURCES_STATUS.md updated; stated in section 6. |
| F15 CLAIMS_TABLE.md stale | ERROR | Not an error in the project: the reviewer saw an old 14 Dec copy in the cloud workspace; the file on the laptop was already rebuilt (107 rows). Rebuilt again after the final run. |
| F16 air-row time of wetness 723 instead of 702 (float noise at RH 80 %) | ERROR, minor | Script fixed (round to 1e-6); value not quoted before. |
| F17 wire vs air wet hours within the 1 % RH resolution | NOTE | Stated. |
| F18 0.04-0.12 C is a night mean; 430 belongs to 0.10 mm | WORDING | Fixed. |
| F19 W13c is about organic particles | WORDING | Checked (doc 02 para 74). Claim and reason reworded in the script. |
| F20 rule B chosen when PARTLY was foreseeable | NOTE | Stated in section 1. |
| F21 undeclared deviations (TiO2 UV check; mesh water in washing budget); V2/V3 don't test wire physics | NOTE | Stated (section 7 item 9; section 2). |
| F22 files missing from the upload | NOTE | All exist in the project (only not uploaded to the reviewer). |
| F23 W13a-c evidence_type "-" | NOTE | Claims table now: "none (no test); context: first principles + standards". |
| F24 NaCl liquid hours are a lower bound | NOTE | Stated. |
| F25 round-wire sunlight formula rough | NOTE | Stated (daytime only). |

Script changes after the review (logged in NOTES_LOG): F04, F16, F19 wording. Re-run with the same seed: pitting, salt, sensitivity,
V1-V3 results identical; only mesh_uv340.csv (2 new columns), mesh_wetness.csv (air row 723 -> 702) and mesh_ratings.csv (W13a-c text) change.
