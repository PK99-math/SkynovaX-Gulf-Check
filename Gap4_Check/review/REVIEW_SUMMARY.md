# Gap 4 independent review - summary (14 Dec 2026)

Reviewer: a separate Claude agent. It had only the files and CLAIMS_RULE.md. Every number was recomputed with my own code (scripts in /tmp/review/scripts/). The full line-by-line list is in review_findings.csv.

## Counts (399 lines)

| check | OK | MISMATCH | DISAGREE | UNCLEAR | MISSING |
|---|---|---|---|---|---|
| A1 recompute our values (90 rows) | 84 | 4 | - | 2 | - |
| A2 claim quoted right (90 rows) | 85 | 3 | - | 2 | - |
| A3 rating re-applied (90 rows) | 78 | - | 11 | 1 | - |
| A4 measured vs modelled label (90 rows) | 90 | - | - | - | - |
| B claims not in the table | - | - | - | - | 24 |
| C headlines (14 + 1 note) | 14 | 0 | - | 1 | - |

Main result: every headline number (H01-H14) and every main energy rating (C01-C07, H01-H04, W03-W11, P02-P06, S07) holds up. 0 of 120 sampled towers reach any doc 00 energy claim. No modelled value is labelled as measured. The problems are in a few ratings, some quotes, and claims that are missing from the table.

## Ratings I would change (most important first)

1. **S08 (microcapsules 250 kg CO2/m3): RIGHT should be PARTLY.** This is a number claim, so the rule applies, not judgement. Our value is higher: 417/275 = 1.5x, middle value 536/275 = 1.95x, so PARTLY. Rating it RIGHT also clashes with S05 (WRONG), which says the capsules arrive already full.
2. **K06 (solar collector 0.05-0.10 m2 per tile): PARTLY should be RIGHT by the rule.** The evidence file's likely case (part0_carbon_capture.csv) gives 0.098 m2, which is inside the claim. The table used 0.115, the middle of a 0.09-0.14 range that mixes the bad and good cases. If PARTLY is kept because of night-time heat storage, it must be marked as a judgement.
3. **W13 (mesh coating "Passed" UV and salt-spray tests and ">80 % after 1 full year of field operation").** The README says no layer material has been made or tested. The document states that tests happened, and the project's own README contradicts that. NOT TESTED hides it. Rate it WRONG, or at least say this in the reason.
4. **C06 (553-622 kWh/m2 "vs a black wall").** The claim as quoted uses a black-wall baseline. With that same baseline and our own wall sun, (0.95-0.317) x 979 = 620, which is inside the range, so RIGHT. The PARTLY rates a different claim (a 0.70 wall). Either reword the claim or rate it RIGHT with a note.
5. **W02 (98 W/m2): RIGHT is borderline.** The "likely" 100 W/m2 is the top of Finding 01's 62-100 range. The middle (~81) gives 1.09x off, so PARTLY. A vertical facade gets about half of this.
6. **C05: rating WRONG stays, but the working is wrong.** Doc 00 B4's 201-301 kWh/m2 is just C02 divided by 100,000 m2, not "compared with a black wall". So by detail 9 it should follow C02 (8.65x off, not 17.9x).
7. **H01: rating WRONG stays, but the working is incomplete.** Doc 00 H1 also counts the D5 sky panels (0.86-1.72 GWh), which were never modelled. Even giving those in full, the claim is 6.6x off.
8. Borderline, for Pratham to decide:
   - **K03** (our 75.7 GJ/t is inside the document's own 50-101 range, and the claim is hedged; PARTLY is possible).
   - **P05** (the rule works on cool-season nights; detail 6 would give PARTLY unless the claim is read as "in summer").
   - **I02** (59.3 % is a pooled median of two very different towers; the SkynovaX tower alone is 53.6 %, 1.01x off, PARTLY by a hair; in Bahrain 55.4 %, RIGHT).
   - **I06** (pure arithmetic that I reproduce, 230 nights and 2,639.3 h, so it could be RIGHT like A01-A05).
   - **W17** (the reason "lab property" is wrong: it is a calculation, and its units do not work).

## Values and quotes that are wrong in the table

- **I04:** the working says the value was "checked against pvlib (part0_check_vertical_sun_vs_pvlib.csv)". That file is not in the upload, and part0_summary.md says "pvlib not installed (check skipped)". The value itself (979 kWh/m2/yr) is right.
- **K06:** likely 0.115 vs 0.098 in the evidence file (see above).
- **G04:** "15-25 yr facade" is not in doc 06. Doc 06 gives no lifetime.
- **C01:** doc 01 8.4 says 20-30 % of "annual building energy loads", not cooling electricity. The rating is not affected.
- **C05:** "(compared with a black wall)" is not in doc 00 B4.
- **K02:** no document says capture is "meaningful". The claim is inferred, and the README itself says it is about 0.4 % of the total.
- **Trivial:** P01 20 mm = 0.85 (table 0.84); S04 189.5 t rounds to 190 (table 189); W01/W02 "likely" 100 is the top of the evidence range.

## Headlines (Task C)

All 14 MATCH my own numbers. Notes:
- **H04:** I recomputed PR70X 2.569/1.937/3.810, PR40X 3.166/2.238/4.416 and SN4023 5.013/3.900/6.528, plus all 18 product rows. All agree to 0.0005 points. day4a_chiller55.csv is missing from the upload; I recomputed its 2.09 % from the runs (2.087 %).
- **H05** is right only for the first 150 LHS samples. day4b_pairs.csv now has 372 LHS pairs (72 active-learning pairs added), and over all of them P5 is 0.56 and the median 3.77.
- **H09:** the top of the range (3.61) is the slender L250 case, which had no equipment added. For towers that really were matched by adding equipment the range is 1.24-3.37.
- **H01:** the word "every" is too strong, because the D3 PCM peak claim reached about 0 %.
- **H06/H07** were checked against the files only. I did not re-fit the models, and per-design data is not in the file.
- The stated_in documents (PROJECT_STATUS_READ_FIRST.md, DAY4B_SITTING2_REVIEW.md, GAP3_REVIEW.md) are not in the upload, so I could not check how they quote the headlines.

## Claims missing from the table (Task B, 24 lines; most important)

- **Doc 03 6:** sky panels "ensure complete re-solidification during warm summer nights". Doc 00 D5's own 11-37 % and the model contradict this, so likely WRONG.
- **Doc 00 C1:** dew of 1.87 L/m2 per night. Finding 01 gives a ceiling of ~0.8 and a typical 0.14, so likely WRONG.
- **Doc 00 G1:** PV "under 1 % of its patch of wall". Part 0 gives 0.78-2.03 %, so PARTLY.
- **Doc 00 A4:** per-facade sun values (north 4.0 vs our 5.1 MJ/m2/day) and roof 2,281 kWh/m2/yr.
- **Doc 02 6.1:** the benchmark table (CloudFisher, Chile, "IIT Ropar", Namibia).
- **README:** sensor-file details. All reproduce: sessions, 2.5 s steps, ranges, the 7.8 to 3.4 C drop in 30 s, STANDBY on every row, and Magnus constants differing by less than 0.01 C.
- **README:** DAC "about 0.4 %" (0.27-0.42 %).
- **Conversions** (BHD, share of Bahrain CO2 and water, lifetime saving, 140 m3 per fog hour); the doc 00 B4 statement that "the fog claim holds".
- **Doc 00 E5:** a third regeneration temperature, 50-80 C.
- **Doc 04:** tile and cassette lifetimes, and "no toxic amine vapors".
- **Doc 05:** energy "Low" vs "High" contradiction.
- **Doc 05b:** a "100,000 m2 floor area" basis that conflicts with doc 00.
- **Doc 01:** filler shares add to 92-98.5 %, not 100 %; "non-toxic"; emissivity 0.95.
- **Doc 02 3.2:** its own arithmetic gives 2.76 L/h, not 2.4.
- **Doc 02:** lifetime conflict (10-15 vs 15-25 years).

## Files I could not open or check

- Not in the upload: part0_check_vertical_sun_vs_pvlib.csv, day4a_chiller55.csv, partC_peak_hottest_day.csv, partC_powercut_effect.csv, the Finding 01 notebook, the weather files, the dashboard and logger .py files, and the three stated_in review .md files.
- For P02-P06 I could only check the text in partD_verdict.csv. I did not search the web for any published source.
