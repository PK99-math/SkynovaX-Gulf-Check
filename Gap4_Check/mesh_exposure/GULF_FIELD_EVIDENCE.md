# Gulf field evidence for the 316L mesh (claim W15)

**What this is:** measured results from a 4-year outdoor exposure program for stainless steel in Dubai (UAE) and
Riyadh (Saudi Arabia), compared with the pit-growth cases used in the mesh check (`MESH_EXPOSURE.md`, section 6).
All numbers, each with its paper and table, are in `inputs/gulf_field_data.csv`.

**Status:** used as a check only. The W15 rating stays **PARTLY** (option A in section 6): the rule fixed before the
results (rule B) is unchanged, and these measured data are added to the reason and the limits. The data do not feed the model.

## 1. Sources

All four come from one field program (Outokumpu with the Royal Institute of Technology, Stockholm). The papers
were read in full from copies sent by the first author. The copies are not part of this repository.

| Short name | Citation | Checked |
|---|---|---|
| BHM 2016 | Mameng S.H., Pettersson R., Leygraf C., Wegrelius L. (2016). Atmospheric corrosion resistance of stainless steel: results of a field exposure program in the Middle-East. *BHM Berg- und Hüttenmännische Monatshefte* 161(1):33-43. doi:10.1007/s00501-016-0447-9 | Crossref: matches; no correction or retraction listed |
| Corrosion 2017 | Mameng S.H., Pettersson R., Leygraf C. (2017). Effect of stainless steel composition on atmospheric corrosion resistance at a marine site in Dubai. *Corrosion* 73(7):880-891. doi:10.5006/2372 | Crossref: matches; no correction or retraction listed |
| NACE 7231 | Mameng S.H., Pettersson R., Wegrelius L., Leygraf C. (2016). Effect of surface finishes on the atmospheric corrosion of duplex grade UNS S32205; results of a field exposure program in Dubai. NACE CORROSION 2016, paper 7231 | conference paper, no DOI |
| NACE 8964 | Mameng S.H., Wegrelius L. (2017). Atmospheric corrosion resistance of stainless steel in the Middle East: result of a field exposure program in various environments. NACE CORROSION 2017, paper 8964 | conference paper, no DOI |

## 2. The three sites

| Site | Distance from the sea | ISO 9223 class (1-yr coupons) | Notes |
|---|---|---|---|
| Dubai, DEWA (marine) | 0 km (racks on the shore) | **CX** (highest; carbon steel 4,010 g/m²/yr) | carbon-steel fence a few metres away; steel particles found on the samples, which makes the site worse |
| Dubai Investment Park 2 (semi-marine) | 14 km | C1 (lowest) | |
| Riyadh (rural) | 400 km | C1 (lowest) | |

Samples: sheets 150 × 100 mm, tilted 45° and facing the sea, in open and sheltered racks. Pits shallower than
25 µm were not counted. No chloride deposition rate was measured at the three sites. The nearest one reported
(Jebel Ali, 2 km from the sea, 13 km from the marine site) is printed as "33 g/m²/day" in NACE 7231. That is
almost certainly mg/m²/day, so it is not used here without that warning.

## 3. What 316L did (deepest pit, µm, two samples each)

| Site | Finish | 2 years open | 2 years sheltered | 4 years open | 4 years sheltered |
|---|---|---|---|---|---|
| Marine, 0 km | 1D (5 mm) | 100, 120 | 0, 120 | 170, 185 | 145, 180 |
| Marine, 0 km | 2B (2 mm) | 80, 110 | 85, 110 | 110, 125 | 98, 130 |
| Marine, 0 km | 2R (0.8 mm, bright annealed; BHM 2016) | - | - | 130, 215 | - |
| Semi-marine, 14 km | 1D | - | - | etching only (< 25 µm) | none |
| Rural, 400 km | 1D | - | - | none | none |

Sources: Corrosion 2017 Tables 2-3; NACE 8964 Tables 4-6; BHM 2016 Table 6. Every pitted marine sample had more
than 20 pits. The authors conclude that 316/316L is not always suitable at Middle-East marine sites, and that
grades with more chromium and molybdenum are needed on the Dubai shore. At 14 km they call 316L "pitting
possible": the etching could grow into pits with longer exposure.

## 4. Comparison with the mesh check

The likely wire is 0.15 mm thick, so a wire fails when a pit is 75 µm deep (half the thickness; an ASSUMPTION
fixed before the run). For the thin wire (0.10 mm) the failure depth is 50 µm; for the thick wire (0.25 mm) it is
125 µm.

| Item in the mesh check | What it assumes | Shore, measured | 14 km, measured |
|---|---|---|---|
| Anchored power law | deepest pit 13.6-20 µm at 5 years | 80-120 µm at **2** years: 4-9 times deeper, in less than half the time | below 25 µm at 4 years: **fits** |
| Severe-site plateau | deepest pit stops at 80 µm (the published 316 bound) | 98-185 µm at 4 years: **above** the bound in every 4-year sample | not reached |
| Likely wire (fails at 75 µm) | - | every pitted 2-year sample is deeper than 75 µm | no failure in 4 years |
| Thick wire (fails at 125 µm) | survives both cases (only because pits stop at 80 µm) | 2 years: not yet (max 120); 4 years: 6 of 8 samples at or above 125 µm | no failure in 4 years |
| Salt kept on the surface | likely 369 µg/cm² built up before a washing rain | 12.6 µg/cm² (open) and 24.8 (sheltered) found on the samples at 4 years | lower than at the shore (shown only as a chart) |

What this shows:

1. **At the shore, measured pits are deeper than both model cases.** The plateau case was described as the
   pessimistic one, but the 80 µm bound it uses is beaten by the Gulf field data. For a mesh right on the shore,
   the measured data say a 0.15 mm wire would be pierced within about 2 years.
2. **At 14 km, the field data agree with the anchored case.** After 4 years there are no counted pits, only shallow
   etching. Four years is not 15-25 years, so this does not prove the claim either.
3. **Between 0 and 14 km there is no Gulf data.** A coastal Bahrain tower that is not right on the shore would sit in this gap. Where a given tower
   sits in it decides which answer applies. The SkynovaX documents do not say where the tower stands or how far it is
   from the sea, so the claim cannot be tied to one of the two measured cases.
4. **The salt model and the measurement are different things.** The model counts all salt that lands between
   washing rains, with none blown or dripped off; the papers measured what was left on the sample at one moment.
   The 15- to 30-fold gap suggests the model's salt build-up is too high, but the two cannot be compared directly.

## 5. Limits of using this data for the mesh

- **Worst-case shore site.** CX class plus a rusting steel fence nearby. A normal seafront tower may be milder, but
  no measurement says by how much.
- **Sheet, not wire.** 0.8-5 mm sheets with mill finishes. Drawn wire has a different surface, and no data exist for
  a TiO₂-coated wire. A mesh has far more surface area than one 150 × 100 mm sample, and more area usually means a
  deeper deepest pit. That makes the sheet data, if anything, optimistic for a mesh.
- **Two samples per case, one field program.** No other Gulf program for 316L was found.
- **Four years only.** No data cover 15-25 years at any site.
- **Dubai, not Bahrain.** Same Gulf coast, heat and low rain, but no Bahrain measurement exists.

## 6. Options for W15 (claim: "316L mesh lasts 15-25 years outdoors"; now PARTLY)

**Chosen: option A.** The options as they were set out before the choice:

| Option | What changes | W15 after | Claims table totals after |
|---|---|---|---|
| **A. Keep the rating, add the evidence** | Rating stays from rule B. The reason, section 6 of `MESH_EXPOSURE.md` and the limits are rewritten: measured failure at the shore, no pits in 4 years at 14 km, and the 80 µm bound beaten by Gulf data | **PARTLY** (now backed by measured data, not only by two model cases) | unchanged: RIGHT 21, PARTLY 20, WRONG 29, NOT TESTED 37 |
| **B. Re-rate from the field data, split by site** | W15 becomes two rows: W15a seafront and W15b 14 km or more inland. A change made after the results, logged | W15a **WRONG** (measured pits reach the likely wire's failure depth within 2 years); W15b **NOT TESTED** (no pits in 4 years, but no data near 15-25 years) | RIGHT 21, PARTLY 19, WRONG 30, NOT TESTED 38 (108 rows) |
| **C. Add a third, Gulf-measured pit case and re-run** | New case anchored to the shore data, with its rule written down and committed before the run | at the shore the answer is already clear from section 3 (failure in about 2 years); the run cannot say anything about 0-14 km, because no data exist there | depends on the rule chosen |

Three fixes followed (done), because these statements were no longer true: `MESH_EXPOSURE.md` says that none of the
pit data come from the Gulf; the input row `gulf_field_evidence_316` says "abstract only"; and the severe-site
plateau is called the pessimistic case.
