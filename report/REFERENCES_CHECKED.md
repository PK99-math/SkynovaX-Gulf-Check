# Reference check (draft, 16 Dec 2026) - for the Mon 21 reference check

Method: every DOI was resolved at Crossref (helper `verify_dois` where Crossref answered; otherwise the Crossref API record
read one at a time), and its title, first author and year were compared with the citation. References with no DOI were
found by a Crossref bibliographic search or a web search. Retractions and corrections were read from Crossref's
`updated-by` field only (no other registry). **This check confirms that each citation is the paper named. It does not read
the papers, so it does not confirm that a paper says what the report uses it for** - those claim checks are listed at the end.

## 1. Full citations for the five "[full citation to add]" items in sections 1-3

| # in 1-3 | Full citation (verified) | Verdict |
|---|---|---|
| 4 | Rodrigues, E., Fernandes, M. S., Carvalho, D. (2023). Future weather generator for building performance research: An open-source morphing tool and an application. *Building and Environment* 233, 110104. https://doi.org/10.1016/j.buildenv.2023.110104 | matches (Crossref) |
| 8 | Vecellio, D. J., et al. (2022). Evaluating the 35 °C wet-bulb temperature adaptability threshold for young, healthy subjects (PSU HEAT Project). *Journal of Applied Physiology* 132, 340-345. https://doi.org/10.1152/japplphysiol.00738.2021 | matches (Crossref) |
| 10 | Nutakki, T. U. K., Kazim, W. U. (2022). Effects of natural weathering on the performance of high solar reflective index paint surfaces exposed in harsh climatic conditions of United Arab Emirates. *Buildings* 12(7), 1002. https://doi.org/10.3390/buildings12071002 | matches (Crossref); this is the "UAE 3-year ageing study" in the inputs table |
| 12 | Kingdom of Bahrain (2025). First Biennial Transparency Report (BTR1, 2024) to the UNFCCC. Submitted 30 Nov 2025, published 2 Dec 2025. https://unfccc.int/documents/655129 | found (UNFCCC document page; no DOI) |
| 13 | Ember (2024), Bahrain carbon intensity of electricity, via Our World in Data | **not checked**: web data with no DOI; exact page, date and whether the 0.902 value is "lifecycle" still to confirm on Mon 21 |

## 2. Other sources the report relies on

| Citation | DOI | Verdict (registry title, first author, year) |
|---|---|---|
| Stull 2011, *J. Appl. Meteor. Climatol.* 50 | 10.1175/JAMC-D-11-0143.1 | matches: "Wet-Bulb Temperature from Relative Humidity and Air Temperature", Stull, 2011 |
| Al-Tamimi 2022, *Buildings* 12(11), 1900 (measured Saudi office) | 10.3390/buildings12111900 | matches: "Building Envelope Retrofitting Strategies for Energy-Efficient Office Buildings in Saudi Arabia", 2022 |
| Al-Mohammed & Ouahrani 2024, *Sustainability* 16, 9569 (Qatar villas) | 10.3390/su16219569 | matches |
| Beysens 2016, *Atmospheric Research* 167, 146-155 | **10.1016/j.atmosres.2015.07.018** | matches. **A corrigendum exists** (Beysens 2022, *Atmos. Res.* 267, 105911, 10.1016/j.atmosres.2021.105911); not yet read. Finding 01 used this formula as a cross-check (the one check it failed) - open the corrigendum before release and say whether it changes that check. |
| Vuollekoski 2015, *HESS* 19, 601-613 | 10.5194/hess-19-601-2015 | matches |
| Ritter 2019, *HESS* 23, 1179-1197 | 10.5194/hess-23-1179-2019 | matches |
| Sizirici 2019, *E3S Web of Conf.* 122, 01006 (Abu Dhabi dew) | 10.1051/e3sconf/201912201006 | matches |
| Park 2013, *Langmuir* 29, 13269-13277 (fog mesh design) | 10.1021/la402409f | matches (the inputs table cites it by name only) |
| Habib et al. 2019, *npj 2D Materials and Applications* 3, 8 (MXene oxidation) | 10.1038/s41699-019-0089-3 | matches: "Oxidation stability of Ti3C2Tx MXene nanosheets in solvents and composite films" - this is the "npj 2D Mater. 2019" in Part 0 |
| Chen & Kelly 2010, *J. Electrochem. Soc.* 157 C69 | 10.1149/1.3261803 | matches; free to read at the publisher (bronze open access). Checked 17 Dec: 80 µm bound for 316 at 98 % RH and 600 µg/cm² NaCl (25 °C); 96 years to reach it with the Muto exponent 0.6; field 316 data near the sea 16-80 µm over 1-26 years |
| Mameng, Pettersson, Leygraf & Wegrelius 2016, *BHM* 161(1), 33-43 | 10.1007/s00501-016-0447-9 | matches: "Atmospheric Corrosion Resistance of Stainless Steel: Results of a Field Exposure Program in the Middle-East"; read in full (copy from the author, not in the repository) |
| Mameng, Pettersson & Leygraf 2017, *Corrosion* 73(7), 880-891 | 10.5006/2372 | matches: "Effect of Stainless Steel Composition on Atmospheric Corrosion Resistance at a Marine Site in Dubai"; read in full (copy from the author) |
| Mameng, Pettersson, Wegrelius & Leygraf 2016, NACE CORROSION 2016, paper 7231 (duplex S32205 surface finishes, Dubai) | - (conference paper) | read in full (copy from the author); used only for the Jebel Ali climate note |
| Mameng & Wegrelius 2017, NACE CORROSION 2017, paper 8964 (marine, semi-marine and rural sites) | - (conference paper) | read in full (copy from the author) |
| Ishii et al. 2014, *Tetsu-to-Hagane* 100(8), 984-991 | 10.2355/tetsutohagane.100.984 | matches: "Pit Growth Behavior of SUS443J1 in Atmospheric Environment" |
| Muto et al. 1993, *Zairyo-to-Kankyo* 42(11), 714-720 | **10.3323/jcorr1991.42.714** | matches: "Pitting Corrosion Behavior of Stainless Steels in a Marine Environment and Its Estimation Method" (the project files gave no DOI) |
| Greenspan 1977, *J. Res. NBS* 81A | 10.6028/jres.081A.011 | matches |
| Churchill & Bernstein 1977, *J. Heat Transfer* | 10.1115/1.3450685 | matches |
| 3M Window Film Technical Data Sheets Summary, Rev A, Jan 2021 (PDF) | - | found; lists Prestige 70 Ext., Prestige 40 Ext., Prestige 70, Ceramic 40, Night Vision 25, Silver P18 (= SP18), Thinsulate CC75. **"Silver 15 External" (= S15X) not confirmed** by this check - look it up in the PDF on Mon 21. |
| BD+C, "Spectrally selective glazing: More daylight, less heat gain" (Barista, 2009/2010; quoting J. Finley, PPG) | - | found; it gives the light-to-solar-gain limit of about 2.5 |
| Guardian SunGuard SNX 62/27 and SuperNeutral SN 40/23 data | - | found in Guardian / fabricator data sheets |

No paper above has a retraction or an expression of concern in Crossref. Only Beysens 2016 has a correction.

## 3. Not identified / not checked in this pass
- "Gogotsi group 2024" (MXene durability, Part 0): no exact paper identified; find it or drop it.
- Sources inside the inputs tables that the report does not cite by name (for example the fog-mesh and fog-water papers:
  Fernandez et al. 2018, Weston et al. 2021, De Villiers 2007; the dust and chloride papers of the mesh check, already
  DOI-checked on 15 Dec in Gap4_Check/mesh_exposure/SOURCES_STATUS.md).

## 4. Claim checks against the papers (done 16 Dec 2026, evening)
1. **Vecellio et al. 2022 (read in full, PubMed Central PMC8799385).** Supports "about 31 °C" only for HUMID heat: critical
   wet-bulb 30.55 ± 0.98 °C in warm-humid conditions; about 25-28 °C in hot-DRY conditions. 24 young, healthy adults
   (18-34 years) at light activity (about 10 W). **Report wording to fix:** "about 31 °C wet-bulb in humid heat and about
   25-28 °C in dry heat, for young, healthy adults at light activity (Vecellio et al. 2022)". **Consequence:** the Day 4A
   power-cut flag (`wetbulb_over_31C_limit` in Day4_Windows/results/day4a_powercut.csv) used 31 °C for every city. In the
   drier cities the hottest office without film reaches wet-bulb 27.5-29.5 °C (Kuwait) and 25.8-27.9 °C (Riyadh) with
   default room moisture (with film 26.4-28.3 and 24.6-26.7 °C) - inside or above the dry-heat range. So the 31 °C flag
   UNDERSTATES the risk in dry cities. No energy number or rating changes; the heat-safety text and the limits should say this.
2. **Nutakki & Kazim 2022 (read via the open MDPI page).** The 75.8 % is real but it is the retention of the solar
   reflective INDEX (SRI) of unwashed samples after 3 years on the 45° rack (68.5 % on the 5° rack), Ras Al Khaimah, UAE,
   March 2017 - February 2020. The paper does not give reflectance before and after per sample; emittance stayed about
   0.87. Our inputs table (EnergyPlus_Day2/inputs/inputs_and_sources_day2.csv) calls it "75.8 % of reflectance kept".
   **Correction:** reflectance retention was taken equal to the paper's SRI retention - an ASSUMPTION (reasonable because
   emittance hardly changed, so the SRI loss comes from reflectance loss, but not exact). It affects only the aged-coating
   rows (wall saving 0.22-0.75 %); no rating changes (coating claims are WRONG by 7.7x or more either way).
3. **3M data sheet: confirmed.** "Silver 15 External" is listed; double pane tinted SHGC 0.11, VLT 9 %; double pane clear
   SHGC 0.14, VLT 15 %; Silver P18 double tinted 0.27 / 9 %, double clear 0.33 / 15 % - all match
   Day4_Windows/inputs/window_products.csv.
4. **Beysens 2016 corrigendum (2022): NOT READ** - paywalled (ScienceDirect shows only title and author; no open copy
   found). Effect on the project is limited: Finding 01's dew numbers come from its own physics model; the Beysens formula
   is only a cross-check, and that check already FAILED and is reported as failed. Still to read (professor emails, Jan).
5. **Chen & Kelly 2010, 80 um bound:** checked 17 Dec in the publisher's free PDF (80 um for 316 at 98 % RH and 600 ug/cm2 NaCl; 96 years at n 0.6); confirmed by eye.

## 5. Small fixes found for the report text
- Section 4.3 table: write the full product names "3M Silver P18" and "3M Silver 15 External" instead of "SP18 / S15X".
- References list: replace "[full citation to add]" with the entries in section 1 above; add Beysens with its correction.
- Sections 3.6 and 4.3 (wet-bulb limit): "about 31 °C in humid heat, about 25-28 °C in dry heat, for young healthy adults at
  light activity"; add to the limits that the power-cut wet-bulb flag used 31 °C everywhere and understates the risk in
  dry cities (Kuwait, Riyadh).
- Section 3.4 / limits: the aged-coating value uses the UAE study's SRI retention as reflectance retention (ASSUMPTION).
