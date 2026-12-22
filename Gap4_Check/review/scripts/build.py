import pandas as pd, csv
d=pd.read_csv('/mnt/user-data/uploads/SkynovaX/Gap4_Check/results/claims_table.csv',dtype=str).fillna('')
rows=[]
def add(item,check,verdict,ours,yours,details): rows.append(dict(item=item,check=check,verdict=verdict,our_value_in_file=ours,your_value=yours,details=details))

# ---------- my recomputed values (A1) ----------
A1={
'C01':('2.593 / 4.552 % of cooling (P50 / max of 120 SkynovaX-tower samples, day3_pairs.csv)','OK',''),
'C02':('2.324 / 4.331 GWh/yr (P50 / max, day3_pairs.csv)','OK',''),
'C03':('follows C02: 2.324 / 4.331 GWh','OK',''),
'C04':('follows C02','OK',''),
'C05':('partD_verdict row 3 text: black->coated walls 1.12 GWh = 11.2 kWh/m2 (text matches). Day 3 per-m2 saving of the SkynovaX stack: P50 23.24 / max 43.31 kWh/m2','OK','Number matches its evidence text; see A2/A3 for why this is the wrong evidence for this claim.'),
'C06':('(0.70-0.317) x 979.2 = 375.0; (0.70-0.2797) x 979.2 = 411.6','OK','979.2 = 2.68275 kWh/m2/day x 365 from part0_vertical_sun.csv'),
'C07':('likely 66.7 months (US$11 / (23.24 kWh/m2 x 0.0851)); best 32.6 months (US$10 / (43.31 x 0.0851))','OK',''),
'W01':('Finding 01 text: weather-file median ~100 W/m2 (flat), standard sky formula ~62 W/m2, "real value somewhere in that range"; doc 02 formula reproduces 97.8 W/m2','UNCLEAR','100 is the TOP of the 62-100 range the evidence gives, not a central (likely) value; mid-range ~81. W01 rating stays PARTLY either way (135/81 = 1.67x).'),
'W02':('same as W01: 62-100 W/m2 flat surface; vertical facade gets roughly half','UNCLEAR','100 used as "likely" is the upper end of the evidence range; see A3.'),
'W03':('Finding 01: facade 0.1 L/m2/yr likely (0.0-0.4), roof 30 deg 5.7 (1.5-20.9); tower ~7 m3/yr (1-43)','OK','0.1 is rounded (7 m3 / 100,000 m2 = 0.07); x-off would be larger, rating unchanged.'),
'W04':('Finding 01: facade 0.1, roof 5.7 L/m2/yr; doc 00 A2 night gaps reproduce 1.26-3.11 C','OK',''),
'W05':('follows W03','OK',''),'W06':('follows W03','OK',''),
'W07':('0.12 x 0.1 g/m3 x 2 m/s x 2 m2 = 0.1728 L/h likely; 0.25 x 0.2 x 2 x 2 = 0.72 L/h best (part0_inputs_and_sources.csv)','OK',''),
'W08':('0.0864 L/m2/h x 16 h = 1.38; 0.36 x 16 = 5.76 L/m2/day','OK',''),
'W09':('0.64 + 0.1 = 0.74; 2.68 + 0.4 = 3.08 L/m2/yr (part0_claims_vs_evidence row 20; Finding 01)','OK',''),
'W10':('15 % x 7/44,928 = 0.00234 %; 15 % x 43/44,928 = 0.0144 %','OK',''),
'W11':('follows W10; whole-stack check 2.324e6 kWh x 0.902 / 1e5 m2 = 20.96 kg/m2','OK',''),
'P01':('10 mm: 0.425; 20 mm: 0.850 kWh/m2 (850 kg/m3, 180 kJ/kg); 14.1-23.5 mm needed for 0.6-1.0','MISMATCH','Trivial: table says 20 mm = 0.84; same inputs give 0.85. Rating unaffected.'),
'P02':('partD row 6 text: full cycle on 1 % of wall-days, stuck liquid 96 %','OK','Text only; underlying model output not in upload.'),
'P03':('partD rows 4/9 text: summer 12-18 h 0.01-0.04 MW; hottest day PCM alone -0.057 to +0.015 MW','OK','Text only; partC_peak_hottest_day.csv (named in partD row 9) is NOT in the upload, so the raw number could not be recomputed.'),
'P04':('partD row 6 text','OK','Text only.'),
'P05':('partD row 7 text: 0 of 184 May-Oct nights reach 22 C','OK','Text only; weather file not in upload, not recomputed.'),
'P06':('partD row 10 text: -0.1 to +0.1 C','OK','Text only; partC_powercut_effect.csv is NOT in the upload.'),
'K01':('part0_carbon_capture.csv likely 79.515 t/yr (bad 13.25, good 1325.3); doc 00 E1 arithmetic reproduces 79.52','OK',''),
'K02':('part0_carbon_capture.csv likely share_of_tower_emissions 0.063 %','OK',''),
'K03':('regen_heat_GJ_per_t likely 75.74; x_times_commercial_DAC 10.82','OK',''),
'K04':('part0_claims_vs_evidence row 4 text: 11-75 W per m2 sorbent face; my check 0.15x45/0.6 = 11.3, 0.25x90/0.3 = 75 W/m2','OK',''),
'K05':('net_removal_if_heat_from_grid -1516.2 t; free solar -6.8 t (range -546 to +1312)','OK',''),
'K06':('part0_carbon_capture.csv LIKELY row: solar_collector_m2_per_tile = 0.098 (bad 0.091, good 0.137)','MISMATCH','Table uses 0.115 = midpoint of the 0.09-0.14 text range, which mixes the bad case (1 cycle/day) and good case (6 cycles/day). The likely case (doc design, 2 cycles/day) is 0.098 m2 (I reproduce 0.33 MJ/day / (0.35 x 9.658 MJ/m2/day) = 0.0976).'),
'S01':('44.01/74.092 = 0.594','OK',''),'S02':('0.594','OK',''),'S03':('44.01/40.304 = 1.092; 133.87 t Ca(OH)2; 72.82 t MgO; ratio 1.84','OK',''),
'S04':('part0 likely: process 113.7 + kiln fuel 75.7 = 189.5 t; net +110.0 t','MISMATCH','Trivial rounding: 189.5 rounds to 190, table says 189. Net +110 correct.'),
'S05':('text row 10','OK',''),'S06':('text row 11','OK',''),
'S07':('part0_storage_foam_panels.csv likely 3.6 kg, good 10.6 kg','OK',''),
'S08':('2710 x 0.44 x 0.35-0.55 = 417-655 kg/m3 (mid 536)','OK',''),
'G01':('part0_graphene_power.csv likely S197/E178/W157/N406 -> median 187.5 cm2; best 91.45','OK','Likely uses worst-month sun and 7 % net PV efficiency; with the doc 00 annual-mean basis it would be ~90 cm2. Defensible choice, but it decides the rating.'),
'G02':('50,000 nodes x 0.1 W x 8760 h = 43.8 MWh/yr (part0 text: 44)','OK',''),
'G03':('text row 15','OK',''),'G04':('text row 16','OK',''),
'H01':('2.324 / 4.331 GWh (day3_pairs.csv)','OK',''),'H02':('follows H01','OK',''),'H03':('follows H01','OK',''),'H04':('follows H01','OK',''),
'I01':('median of the 10 measured=yes EUIs in gap3_benchmarks.csv = 387.5; lowest (closest to claim) 232.4','OK',''),
'I02':('(cooling+fans+pumps+heating)/total over the 12 dual_tint base runs: median 59.29 %, range 48.7-66.4 %','OK','The 12 runs are two very different towers: SkynovaX 48.7-55.4 %, slender glass 63.2-66.3 %; the pooled median sits between the two groups. See A3.'),
'I03':('economics_and_grid.csv grid_factor_bahrain likely 0.568, high 0.902','OK',''),
'I04':('2.68275 x 365 = 979.2 kWh/m2/yr','MISMATCH','Value is right, but the working says "checked against pvlib (part0_check_vertical_sun_vs_pvlib.csv)". That file is not in the upload and part0_summary.md says "pvlib not installed (check skipped)". The pvlib cross-check claim is unsupported.'),
'A01':('22.915 / 33.402 C','OK',''),'A02':('19.394 / 35.378 g/m3','OK',''),'A03':('0.7108 g/m3','OK',''),'A04':('18.31 C (a=17.62, b=243.12)','OK',''),'A05':('1,440 / 2,304 / 72 kg','OK',''),
'E01':('2,592 rows','OK',''),'E02':('min gap 3.448 C at 2026-11-12 19:21:45 (Magnus 17.62/243.12)','OK',''),'E03':('48 readings with |dT| > 2 C (19:24:31-19:27:57), max 2.20 C','OK',''),'E04':('max outside RH 78.4 % at 19:21:45','OK',''),
}
A2={
'C01':('MISMATCH','doc 00 B4 and README say 20-30 % of cooling (matches). doc 01 8.4 says "20-30 % reduction in annual building ENERGY loads", not cooling electricity. Rating unaffected (doc 01 version vs 1.59 % of electricity is ~12.6x off), but the quote for doc 01 is not exact.'),
'C05':('MISMATCH','doc 00 B4 gives 200.8-301.2 kWh/m2 as the 20-30 % cooling saving divided by 100,000 m2 facade. B4 does NOT compare with a black wall (that is B3, and B3 is heat, not electricity). "(compared with a black wall)" is added by the table.'),
'G04':('MISMATCH','doc 06 section 1 names GO/MXene sensors but gives no lifetime; "15-25 yr facade" does not appear in doc 06 (15-25 yr is the doc 02 mesh life). The claimed value is misattributed.'),
'K02':('UNCLEAR','No sentence in doc 00 E or H1 says capture is "meaningful"; doc 00 only adds 79.52 t into H1. The README itself says DAC is about 0.4 % of the total. The claim is inferred, not quoted.'),
'P05':('UNCLEAR','doc 03 6 only states the trigger rule (T_ext <= T_int - 2 C); "works most nights" is the table\'s paraphrase.'),
'W13':('OK','Quoted correctly, but note doc 02 4.2 says the coating "Passed" these tests and kept >80 % "after 1 full year of field operation" - a statement that tests were done (see A3).'),
}
A3={
'S08':('DISAGREE','PARTLY','A number claim (250 kg/m3) must be rated by the rule, not by judgement. Our value is higher: 417/275 = 1.52x, mid 536/275 = 1.95x -> PARTLY (detail 1: "or the other way round if likely is higher"). Also S05 (rated WRONG) says the capsules arrive already carbonated, i.e. ~0 usable capacity for the building\'s CO2 - rating S08 RIGHT contradicts S05.'),
'K06':('DISAGREE','RIGHT (by rule)','Evidence file likely = 0.098 m2/tile, inside 0.05-0.10 -> RIGHT. If the team wants PARTLY because of night-cycle heat storage and 85-95 C heat, that is a judgement (detail 6) and how_rated must say so.'),
'W02':('DISAGREE','PARTLY (borderline)','"Likely" 100 W/m2 is the top of the evidence range (62-100, Finding 01). Mid-range ~81 -> 88.2/81 = 1.09x -> PARTLY. Also doc 00 C1 applies the 98 W/m2 to the vertical facade, which Finding 01 says sees about half the sky. Finding 01 does say "98 W/m2 was about the right size", so RIGHT is defensible only for a flat roof surface.'),
'C06':('DISAGREE','RIGHT as worded, or reword the claim','The row quotes the claim as "vs a black wall (absorptance 0.95)". With that same baseline and our own wall sun: (0.95-0.317) x 979.2 = 620 kWh/m2/yr, inside 553-622 -> RIGHT. The PARTLY rates a different claim (vs a 0.70 real wall). Either drop "vs a black wall" from the claim text and keep PARTLY, or rate RIGHT and add a note that black walls are not the real baseline.'),
'C05':('DISAGREE','WRONG (unchanged); x off 8.65 not 17.93','The B4 per-m2 figure is just C02 / 100,000 m2, so by detail 9 it should follow C02 (8.65x; Day 3 per-m2 P50 23.24 kWh/m2 gives the same 8.64x). The 11.2 kWh/m2 black-wall model value tests a different comparison.'),
'H01':('DISAGREE','WRONG (unchanged)','Working says only capture and water must be added (<0.2 GWh), but doc 00 H1 also includes D5 sky-panel free cooling 0.862-1.724 GWh, which was not modelled (P07 NOT TESTED). Even crediting it in full: 21.1/(2.32+0.86) = 6.6x (WRONG); best 21.1/(4.33+1.72) = 3.5x. Rating stands, working is incomplete.'),
'W13':('DISAGREE','WRONG or flag','doc 02 4.2 says the TiO2 mesh coating "Passed >1000 hours" UV, "Passed >=1000 hours" ASTM B117 and kept >80 % "after 1 full year of field operation". The README says "No layer material has been made or tested yet". The statement that tests were passed is contradicted by the project\'s own README; NOT TESTED hides this. At minimum add this to the reason.'),
'I06':('DISAGREE','RIGHT (arithmetic check)','Pure astronomy arithmetic, like A01-A05: I reproduce 230 nights (day 104-333), 2,639.3 h, nights 10.36-13.51 h with doc 00 C2 formula. The physics problem (night hours are not dew hours) belongs to W03, not here.'),
'K03':('DISAGREE','PARTLY (borderline)','Our likely 75.7 GJ/t lies INSIDE the doc\'s own 50-101 MJ/kg; doc 04 calls it "large but not unexpected ... at prototype scale". WRONG (10.8x commercial DAC) is defensible, but the claim is hedged; mark borderline for Pratham.'),
'P05':('DISAGREE','PARTLY (borderline)','Detail 6: PARTLY "if only under some conditions". The rule fails on all May-Oct nights (when the PCM needs it) but works on cool-season nights. WRONG is defensible only if the claim is read as "in summer"; say so in the reason.'),
'I02':('UNCLEAR','RIGHT or PARTLY','Pooled median 59.3 % of two different towers (SkynovaX 48.7-55.4 %, slender 63.2-66.3 %). SkynovaX tower alone: median 53.6 % -> 54/53.6 = 1.01x -> PARTLY by a hair; SkynovaX tower in Bahrain 55.4 % -> RIGHT. Without electric reheat counted as AC the pooled median is 54.5 %. Borderline; state which tower/city is used.'),
'W17':('DISAGREE','NOT TESTED (reason wrong)','Reason says "lab/material property - no sample". It is a calculation: 0.0005 x 2 x 0.01 = 1e-5 kg/s = 0.036 kg/h reproduces, but the units do not work (kg/m2.s x m2 x kg/m3 is not kg/s), so the formula as written is dimensionally wrong.'),
'G01':('OK','PARTLY','Agree by rule; note the rating depends on the worst-month, 7 %-efficiency "likely"; annual-mean sun with the doc\'s 10 % gives ~90 cm2 (RIGHT).'),
'P01':('OK','PARTLY','Agree: 0.425-0.85 kWh/m2 for 10-20 mm; only thicker panels reach 0.6-1.0.'),
'P02':('OK','WRONG','Agree: storage exists on paper but is cycled on ~1 % of summer wall-days.'),
'P04':('OK','WRONG','Agree.'),
'P06':('OK','WRONG','Agree, with the caveat that "delay of 6-12 h" was tested only through a power-cut room-temperature proxy.'),
'W04':('OK','PARTLY','Agree.'),
'K02':('OK','WRONG','Agree on the substance (0.063 %), but see A2: the claim is inferred.'),
'K04':('OK','PARTLY','Agree.'),
'K05':('OK','WRONG','Agree by detail 5 (likely -7 t/yr, zero within uncertainty).'),
'S04':('OK','WRONG','Agree (net +110 t/yr).'),
'S05':('OK','WRONG','Agree.'),'S06':('OK','WRONG','Agree.'),
'G03':('OK','PARTLY','Agree.'),
'G04':('OK','PARTLY (borderline)','Agree it is borderline PARTLY/WRONG; but see A2 (no lifetime number in doc 06).'),
'A01':('OK','RIGHT','Agree.'),'A02':('OK','RIGHT','Agree.'),'A05':('OK','RIGHT','Agree.'),
'K01':('OK','NOT TESTED','Agree.'),'K09':('OK','NOT TESTED','Agree; arithmetic reproduces 0.255-0.511 m3/h, but doc 04 design flow (0.15-0.25 m/s face velocity) is far larger, so "wind alone is enough" is doubtful.'),
'C08':('OK','NOT TESTED','Agree for the SRI itself; the SRI->reflectance arithmetic reproduces (alpha 0.2797/0.3543).'),
'C10':('OK','NOT TESTED','Agree that it was not tested; the doc 00 B2 energy-balance arithmetic reproduces (87.3 / 54.0-57.8 C).'),
'C11':('OK','NOT TESTED','Agree; arithmetic reproduces 57.8 C.'),
}
for _,r in d.iterrows():
    i=r['id']
    ours=f"likely={r.our_likely}; best={r.our_best}; x_off={r.x_off_likely}/{r.x_off_best}; rating={r.rating}"
    yv,v,det=A1.get(i,('no evidence file (NOT TESTED row); nothing to recompute','OK','Checked that the reason is given.'))
    add(i,'A1',v,ours,yv,det)
    v2,det2=A2.get(i,('OK','Number, unit and section found in the cited document(s).'))
    add(i,'A2',v2,r.claimed,'',det2)
    if i in A3:
        v3,yr,det3=A3[i]; add(i,'A3',v3,r.rating,yr,det3)
    else:
        add(i,'A3','OK',r.rating,r.rating,'Rule re-applied: same rating.' if 'rule' in r.how_rated or 'follows' in r.how_rated or 'arith' in r.how_rated else ('Agree.' if 'judgement' in r.how_rated else 'NOT TESTED accepted.'))
    add(i,'A4','OK',r.evidence_type,'','No modelled/calculated value labelled measured.' if i not in ('E01','E02','E03','E04') else 'Own sensor data (software/SkynovaX_Baseline.csv): correctly MEASURED.')

# ---------- C: headlines ----------
H=[
('H01','6-21 % (about 5-17x)','17 %, 21 %, 6 %, 19 % (rows 1,2,3,8) -> 6-21 %; 1/0.21-1/0.06 = 4.8-16.7x','MATCH','Wording: "Every doc 00 / doc 03 energy claim" is too strong - partD row 4 (doc 00 D3 PCM peak) reached ~0 %, not 6-21 %. Also partD row 8 cites "doc 00 E2"; the total is doc 00 H1.'),
('H02','0 of 120; 2.59; 2.32; 4.55; 4.33','0 of 120 meet >=20 % / >=20.1 GWh / >=21.1 GWh; P50 2.593 % / 2.324 GWh; max 4.552 % / 4.331 GWh (same sample 45)','MATCH','day3_claims.csv labels the total as "doc 00 E2"; should be H1.'),
('H03','0.92/1.59/2.65; 2.28/4.42/7.36; 2.34/3.63/6.75','SkynovaX 0.920/1.590/2.646; slender 2.276/4.415/7.360; residential 2.337/3.632/6.751 (numpy linear percentiles)','MATCH',''),
('H04','38 rows of day4a_headlines.csv','All 38 rows reproduced. Recomputed from day4a_runs.csv (b_products, today, 2 towers x 6 cities, base = ..._dual_tint__none or ..._dual_clear__none; new_glass compared with dual_tint__none): PR70X 2.569/1.937/3.810; PR40X 3.166/2.238/4.416; SN4023 5.013/3.900/6.528 - all 18 product rows of day4a_product_ranking.csv match to 0.0005 points, too-dark counts match. 696 runs; future 40/96 base >300 h, 0/96 with PR70X; FWG present 2/12; today unmet 131.5/247.5; future rebased saving 1.975/2.788/4.896; SSP5-8.5 2080s rebased 7.53/15.36; FWG-TMYx -0.157/0.913; power cut 2.963/5.089 and 37.19/47.49; noreheat 2.337 vs 2.342 and 3.171 vs 5.744; EUI 168.9/184.9/192.7, 163.6/180.1/187.9, 255.3/267.5/272.6, 228.1/242.7/249.3','MATCH','day4a_chiller55.csv (named as from_file for the 2.09 % row) is NOT in the upload; I recomputed it from the d_chiller55 runs vs matching a_climate/b_products runs: max change 2.087 % (slender_glass Kuwait ssp585_2080 base) - matches. Paybacks checked against day4a_product_ranking.csv only (cost model not recomputed).'),
('H05','0.01-11.5 % (P5 0.81; median 3.84; P95 9.52)','Original 150 LHS samples (sample_id 0-149, 300 pairs): min 0.007, P5 0.806, median 3.836, P95 9.520, max 11.502','MATCH','day4b_pairs.csv now holds 372 LHS pairs: 72 extra active-learning pairs (d4bal1-3, ids 1000-3011). Over all 372: P5 0.559, median 3.774, P95 9.569. The headline is right only if limited to the first 150 samples - say so.'),
('H06','linear 1.011 (0.762); GP 0.409 (0.957, LOCO 0.579); hybrid NN 0.636','day4b_models.csv: linear 1.0105 / 0.7617; gp 0.4088 / 0.9566 / loco 0.5794; nn_hybrid 0.6359','MATCH','Checked against the file only; I did not re-fit the models (cross-validation not re-run).'),
('H07','21 of 30 (70 %) -> FAIL','day4b_confirmation_check.csv: 30 designs, 70.0 %, must reach 85 -> FAIL; 0.70 x 30 = 21','MATCH','Per-design data not in the file, so the 21 is inferred from 70 %, not recounted.'),
('H08','22/96; 10/84','22 of 96 PR70X+PR40X rows with |delta| <= 0.5 (0.229); 10 of 84 without slender_glass L250','MATCH',''),
('H09','1.24-3.61','route L, PR70X+PR40X: 1.243-3.609 (summary medians reproduce from gap3_comparison.csv and from gap3_runs.csv)','MATCH','The 3.61 is slender_glass L250, which needed no added equipment (plugs 10.76 W/m2, identical to Day 4A, delta 0). For towers actually matched by adding equipment the range is 1.24-3.37.'),
('H10','-0.12 to 0.96','route H: -0.116 to 0.962','MATCH',''),
('H11','1.45 / 1.14; 5.34 / 4.28','PR40X cooling-only, median of 6 cities: SkynovaX H250 1.448, H400 1.141; slender H250 5.343, H400 4.276','MATCH',''),
('H12','1749-2891 (0 with reheat)','base-run median unmet heating h: 1748.5, 2642.2, 2890.7, 2199.0; with reheat 0 (max 0)','MATCH','1748.5 shown as 1749 (round half up) - fine.'),
('H13','244-408; 4 of 8','reached EUI 244.1-407.5; 4 of 8 "matched" and 4 of 8 within +/-5 % (slender L400 is -5.4 %)','MATCH',''),
('H14','191777925 and 187220278','g3repro runs 191,777,925.0 and 187,220,277.78 = day4a_runs.csv values exactly','MATCH',''),
]
for h,ours,yours,v,det in H: add(h,'C',v,ours,yours,det)
add('H01-H14','C','UNCLEAR','stated_in documents','','PROJECT_STATUS_READ_FIRST.md, Day4_Windows/DAY4B_SITTING2_REVIEW.md and Gap3_Measured/GAP3_REVIEW.md are NOT in the upload, so I could not check that the headlines are quoted correctly in those documents; I checked the values against the source files only.')

# ---------- B: missing ----------
M=[
('doc 03 6 (item 2)','Rooftop sky panels (10-20 % of facade area) "ensure complete re-solidification during warm summer nights"','Contradicted by doc 00 D5 itself (11-37 % of the refreeze) and by the model (PCM stuck liquid on 96 % of summer wall-days). Likely WRONG. Not in table (P07 only covers the doc 00 GWh number).'),
('doc 00 C1','Dew rate 0.156 L/m2/h; 1.87 L/m2 per 12-h night (3.75 L per panel)','Finding 01: physical ceiling ~0.8 L/m2/night, best modelled night 0.59, typical 0.14 L/m2/night. Checkable now; likely WRONG (>5x vs typical).'),
('doc 00 G1','PV film is "under 1 % of its patch of wall" (0.315-0.944 %)','part0_graphene_power.csv likely shares 0.78-2.03 % (north 2.03 %), bad case up to 5.9 % -> PARTLY. Checkable now.'),
('doc 00 A4','Roof sun 2,281 kWh/m2/yr; per-facade N 4.0 / E 9.4 / S 11.9 / W 11.3 MJ/m2/day; facade total 92.8 GWh/yr','part0_vertical_sun.csv gives S 12.0, E 9.9, W 11.6, N 5.1 MJ/m2/day (north 1.28x higher than the doc); roof not checked. Only the average (I04) is in the table.'),
('doc 02 6.1','Benchmark table: CloudFisher Morocco 3-30 L/m2/day ($25-40/m2); Chile 1-10 L ($10-15); "India (IIT Ropar) 316L SS + Nano-TiO2" 10-25 L ($30-50); Namibia beetle plate 12-28 L (lab)','Published-benchmark claims, not in the table. part0 inputs already cite Klemm et al. 2012: 3-10 L/m2/day yearly averages at the foggiest sites. I did not search for the IIT Ropar source.'),
('README section 1','Sensor-file details: 2 sessions (1,930 + 662 rows, 11 Nov 22:14-23:45, 12 Nov 18:08-19:30), ~1 reading per 2.5 s; outside 26.5-31.3 C / 55.6-78.4 % RH; surface 26.5-30.8 C / 56.1-68.1 % RH; gap fell from 7.8 to 3.4 C within 30 s; alerts 19:24-19:28; STANDBY on every row; Magnus constants differ by < 0.01 C','All checkable and I reproduce every one (mean step 2.51 s; 7.82 -> 3.45 C between 19:21:15 and 19:21:45; 0 ACTIVE rows; max dew-point difference 0.0053 C). Not in table (only E01-E04).'),
('README section 2','DAC adds 79.5 t, "about 0.4 % of the total"; ">99 %" of CO2 is avoided power-plant CO2','79.5/19,106 = 0.42 %, 79.5/28,980 = 0.27 %: holds at the low end only. Not in table.'),
('README section 2; doc 00 H2; doc 00 C6; doc 00 B5','Money ~BHD 0.71-1.06 M; CO2 share of Bahrain 0.049-0.074 %; 0.0166 % of municipal water; coating lifetime saving US$342-641 per m2; 140 m3 per fog hour (C4); 55.3-62.2 GWh/yr kept off the building (B3)','Conversions - by detail 9 they would follow H01 / W03 / C02 / W07 / C06. Arithmetic reproduces (0.706-1.056 M BHD; 0.0490-0.0743 %; 0.0166 %). Not listed.'),
('doc 00 B4 (last line)','"This alone gives 181-272 kg CO2 per m2 ... more than the 100-150 kg/m2 claimed in your Fog document, so that claim holds"','Yes/no claim; would follow C03/W11 -> WRONG. Not listed.'),
('doc 00 E5','Regeneration uses only 1.2-2.4 % of the sun on each tile; 3.06-6.11 MWh/day for the building; and states the CCL regenerates at 50-80 C','Arithmetic reproduces (collector 0.048-0.096 m2). Note: 50-80 C is a THIRD regeneration temperature (doc 04 says 40-80 and 85-95 C); K07 only lists doc 04.'),
('doc 00 D2','PCM mass 1,080-2,000 t net, 1,728-3,200 t installed; 21.6-40 kg net per panel; 2-3 modules of <= 30 kg per panel','Arithmetic reproduces (34.56-64 kg installed -> 2-3 modules). Not in table (A05 covers doc 03 9 and D1 only).'),
('doc 00 B2','Dark wall peak 87.3 C (exceeds the 80 C coating limit); 596-670 W/m2 kept off the skin','Arithmetic reproduces (87.34 C). Not listed separately.'),
('doc 00 E2','Water outnumbers CO2 by mass about 46 to 1 (32.66 vs 0.711 g/m3)','Reproduces 45.95. Not listed.'),
('doc 04 Eco-friendly section','Tiles last 10-15 years, sorbent cassettes 3-7 years; "no toxic amine vapors, no flammable solvents"; "works in dry solid form (no liquid amines)"; passive airflow minimises fan electricity','Not in table. The amine claim sits uneasily with the EDA/PEI design (doc 04 9 itself plans amine-leaching tests). Would be NOT TESTED.'),
('doc 05 (sections 4, 5 vs extraction table); 05b section 4','Microcapsules: "Energy Requirement: Low" vs doc 05 extraction table "Energy Requirement: High"; 05b "Parasitic energy load: Low" although gas is moved by vacuum pumps','Internal contradiction; not in table.'),
('doc 05b section 2','Sizing basis "100,000 m2 floor area producing 1,000,000 kg CO2 per year"','Conflicts with doc 00 (100,000 m2 is the FACADE; floor area 1,020,408 m2). Not noted anywhere.'),
('doc 05 / 05b','Carbonate "chemically stable for thousands of years"; foam panels "double as structural thermal and acoustic insulation"; panels reusable for "hundreds of cycles"','Not in table (would be NOT TESTED; the carbonate stability is plausible from chemistry).'),
('doc 01 sections 3, 6, 8.1, 8.4','Mechanical flexibility "without micro-cracking"; high chemical resistance; "all component materials non-toxic and fully recyclable"; aerogel lowers film conductivity; thermal emissivity 0.95 (used as an input in doc 00 B1-B2); filler budget 55+20+15+2-3+0.3-0.5+<=5 %','Not in table. Note the filler shares add to only 92.3-98.5 %, not 100 %; "non-toxic" is questionable for fluoroalkylsilanes. Would be NOT TESTED.'),
('doc 01 section 5','Substrate life 10-20 years; topcoat re-application every 3-5 years','Not in table (C18 covers coating life only).'),
('doc 02 3.2','Formula 0.8 x 0.2 g/m3 x 2 m/s x 2 m2 "+20 %" gives 2.4 L/h','Doc arithmetic is itself wrong: 2.30 L/h x 1.2 = 2.76 L/h, not 2.4. Covered in spirit by W07 but not noted.'),
('doc 02 4.1 / 6.2','Material table (k 16 vs 167 W/m.K; 8.0 vs 2.7 g/cm3; 304L 10-15 yr, Al 5-10 yr); amortisation over 10-15 yr (6.2) vs 15-25 yr life (4.1)','Not in table; the two lifetimes conflict. I did not check the property values against a handbook.'),
('doc 03 sections 2, 4, 12','"Zero uncontrolled leakage, fire-safe facades"; paraffin 180-200 kJ/kg, salt hydrate 220-280 kJ/kg; Knauf SmartBoard field trials show measurable peak-temperature dampening','Not in table (P09 covers the 80-90 % retention only).'),
('doc 04 9','400 ppm = 0.41 mbar at 1 atm','Reproduces 0.405 mbar. Not listed (trivial).'),
('README section 1','DHT22 accuracy about +/-0.5 C and +/-2-5 % RH','Published spec; not in table; not checked by me.'),
]
for where,claim,det in M: add('missing','B','MISSING',where,claim,det)
pd.DataFrame(rows).to_csv('/tmp/review/review_findings.csv',index=False,quoting=csv.QUOTE_MINIMAL)
df=pd.DataFrame(rows); print(df.groupby(['check','verdict']).size())
print(len(df))
