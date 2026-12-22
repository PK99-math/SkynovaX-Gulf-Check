# Gap 4 - response to the independent review (14 Dec 2026, 17:19)
Reviewer: a separate Claude agent with no memory of this work, given only the files and CLAIMS_RULE.md
(its report and code: Gap4_Check/review/). It recomputed every number with its own code.

## What it confirmed
- All 14 headline numbers of the study MATCH their source files (incl. all 38 rows of day4a_headlines.csv).
- All main energy / water / PCM / storage ratings hold (WRONG); 0 of 120 sampled towers reach any doc 00 claim.
- No modelled or calculated value is labelled as measured.

## Changed in the claims table (rule detail 8: every change logged, with why)
| Row | Finding | Action |
|---|---|---|
| S08 | number claim was rated by judgement (RIGHT) | rated by the rule: PARTLY (our 536 kg/m3 is HIGHER than 250; 1.95x) |
| K06 | likely 0.115 was the middle of a mixed range; the file's own likely is 0.098 | likely = 0.098 -> RIGHT; night heat storage noted |
| C06 | rated against a 0.70 wall, but the claim is vs a black wall | rated as stated: RIGHT (620 kWh/m2), note that black walls are not the real baseline (~375 vs a real wall) |
| W01, W02 | likely 100 W/m2 was the TOP of Finding 01's 62-100 range | likely = 81 (middle): W02 RIGHT -> PARTLY (1.09x); W01 stays PARTLY |
| C05 | is just C02 per m2 of facade | follows C02 (detail 9): still WRONG, x off 8.65 (was 17.9) |
| I02 | pooled median of two different towers | SkynovaX tower only (the doc 00 building): RIGHT -> PARTLY (1.01x) |
| I06 | NOT TESTED but pure arithmetic | recomputed: 230 nights, 2,639.3 h -> RIGHT |
| K02 | "capture is meaningful" is not said in any document | row removed; the 0.063 % figure kept as a note under K01 |
| G04, P05, C01, C05 | claim wording not as in the documents | wording corrected (ratings unchanged except as above) |
| W17, I04 | reason text wrong (W17 is a calculation; I04's pvlib remark) | corrected; Part 0 files disagree on the pvlib check - noted, not resolved |
| P01 | 20 mm = 0.85, not 0.84 kWh/m2 | corrected |
| H01 | working ignored the doc 00 D5 sky panels | added: even counting them in full, 6.6x off - still WRONG |
| W13, P05, K03, G04 | judgement rows | listed for Pratham to decide (CLAIMS_TABLE.md) |

## Missing claims added (review part B)
W03b dew per night (WRONG, 12x); P11 sky panels "complete" refreeze (WRONG, contradicted by doc 00 D5); G06 PV under 1 % of the wall
patch (RIGHT, median 0.94 %; north 2 %); I07a-d per-facade sun (3 RIGHT, north PARTLY 1.16x); I08 roof sun (NOT TESTED); E05 README sensor
details (RIGHT, all recomputed); A06 filler shares 92.3-98.5 % (PARTLY); A07 doc 02's own fog arithmetic 2.76 not 2.4 L/h (PARTLY); A08 DAC
"about 0.4 %" = 0.27-0.42 % (PARTLY); W18 published fog benchmarks (NOT TESTED); C22, K10, S10 untested statements; conversions added to
C04, W05, H02, H03; doc 00 E5's 50-80 C added to K07; doc 02's 10-15 vs 15-25 yr life added to W15.
Not added: very small items already covered by other rows (e.g. doc 00 B4 "the fog claim holds" = W11 / C03).

## Changed in other files
- Gap 3 "more equipment" range: GAP3_REVIEW.md and PROJECT_STATUS now say 1.2-3.4 % where equipment was added (3.2-3.6 % for the
  slender tower, already at 250 with no change). The 13 Dec "1.2-3.6" wording mixed the two.
- Headline H05 (4B savings 0.01-11.5 %) is right for the 150 original towers (300 pairs); day4b_pairs.csv now also holds the 72
  active-learning pairs (all 372: P5 0.56, median 3.77) - the report must say "150 sampled towers".
- Older Day 2 / Day 3 files label the doc 00 total "E2"; it is section H1 (label only; fixed in the report, old files left as they are).

## Not checked by the reviewer
Files not uploaded (partC_*.csv, day4a_chiller55.csv - it recomputed that row from the runs: 2.087 %), the Finding 01 notebook, weather
files, model refits for 4B (H06, H07 checked against the files only), and no web check of published sources.
