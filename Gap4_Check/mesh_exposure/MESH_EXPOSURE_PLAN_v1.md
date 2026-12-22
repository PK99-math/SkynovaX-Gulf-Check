# Fog-mesh exposure check - PLAN (written 15 Dec 2026 19:42, BEFORE any calculation; needs Pratham's yes)

## 1. Question and honest scope
Doc 02 claims the 316L stainless-steel mesh with a TiO2 coating (a) "passed" > 1,000 h UV and (b) >= 1,000 h salt spray
without damage, (c) keeps > 80 % self-cleaning after 1 year outdoors (claims table row W13), and (d) lasts 15-25 years
outdoors (row W15). No mesh was made and no test was run.
This check recreates the CONDITIONS the mesh would face in Bahrain (from our weather file and standards) and compares them
with what is known about the MATERIALS (established science + published lab and field results on the same materials).
It is a first-principles + standards + published-evidence assessment. It is NOT a lab test and will never be called one.
It CANNOT say whether this particular coating would crack, peel or have pinholes (that depends on how it is made).

## 2. Inputs (all already in the folder or published)
- Weather: EnergyPlus_Day1/weather/BHR_MU_Bahrain.Intl.AP.411500_TMYx.2011-2025.epw (8,760 h; sun, temperature, humidity,
  aerosol depth, precipitable water). Its rain total is only 16.9 mm/yr (typical-year files are known to be poor for
  rain), so rain comes from a published long-term Bahrain record instead (source to be named; if none is found, the
  file value is used and labelled as a likely underestimate).
- Mesh geometry (doc 02): 35-45 deg tilt; facade orientations N/E/S/W. Wire diameter is NOT given in doc 02:
  ASSUMPTION 0.10 / 0.15 / 0.25 mm (bad / likely / good for the claim), typical of fine woven mesh with ~350 um openings.
- Standards / published (to be read in full where the result depends on them; each cited with a checked DOI or the
  standard's number): ASTM G154 Cycle 1 (UVA-340 lamps, 0.89 W/m2/nm at 340 nm, 8 h UV + 4 h condensation) and the lamp
  spectrum table (Q-Lab LU-8052); ASTM G173 reference sun spectrum; ISO 9223:2012 corrosivity categories (time of
  wetness = hours with RH > 80 % and T > 0 C); salt deliquescence humidities (NaCl ~75 %, MgCl2 ~33 %; Greenspan 1977);
  316L composition limits (EN 10088 / ASTM A240) for its PREN; the Outokumpu 4-year marine field exposure in Dubai
  (Berg Huettenmaenn Monatsh 2016, doi 10.1007/s00501-016-0447-9; site classed CX, most severe ISO class) for 316L
  pitting in the Gulf; published Gulf dust deposition rates; published work on TiO2 photostability and on what
  TiO2 self-cleaning can remove (organic dirt by light; mineral dust only with water).

## 3. Method (5 steps; one script, Gap4_Check/mesh_exposure/mesh_exposure.py, standard library + pvlib)
A1 UV dose: hourly UV (295-400 nm) on the tilted mesh for a Bahrain year: sun position and tilted-plane sun with pvlib,
   UV share of each hour's sun from pvlib's SPECTRL2 spectral model (inputs from the weather file). Compare with the
   UV dose of 1,000 h of ASTM G154 Cycle 1 (UV-on hours only, integrated lamp spectrum). Output: "1,000 h of the test =
   about N weeks of Bahrain sun on the mesh". Caveat written with it: there is no accepted conversion between chamber
   hours and outdoor years (heat, moisture and spectrum differ), so this compares dose only.
A2 Wetness and salt: hours/year with RH > 80 % (ISO 9223 time of wetness) and hours above the NaCl and MgCl2
   deliquescence humidities (when sea-salt deposits turn into a liquid film on the metal), with the air temperature in
   those hours (pitting gets worse with heat).
A3 Corrosivity class: Bahrain's ISO 9223 class is NOT computed (no measured chloride deposition for Bahrain was found);
   it is taken from the nearest published Gulf coastal field sites (e.g. Dubai CX), labelled as such.
A4 Rain vs dust: rain days and mm per year (published record) and published Gulf dust deposition (g/m2 per month) ->
   how much dust lands between rains, and how much water the mesh itself collects (dew + fog, Finding 01 / Part 0:
   ~0.1-3 L/m2/yr) to wash it.
B  Materials: (1) PREN of 316L from its composition limits; Dubai field results for 316L (pitting, maximum pit depth
   after 4 years) compared with the wire radius from section 2 -> could pits go through a wire within 15-25 years?
   (2) TiO2: whether TiO2 itself is broken down by UV (published); what its self-cleaning removes.

## 4. How the claims will be rated (FIXED NOW, before any number; rule detail 6, Gap4_Check/CLAIMS_RULE.md)
W13 is split into W13a (UV), W13b (salt spray), W13c (self-cleaning); W15 stays one row.
- RIGHT: physics + published evidence for these materials in Gulf-like conditions support the claim.
- PARTLY: supported only under some conditions (e.g. only with regular washing, only for organic dirt, only for the TiO2
  but not the steel under it).
- WRONG: physics or published Gulf field evidence contradict it (e.g. 316L pitting found at a Gulf marine site within a
  few years and pit depth >= wire radius well before 15 years; or > 80 % self-cleaning impossible without water).
- NOT TESTED: the evidence does not reach the claim (always true for "passed" as a statement about tests done).
Evidence type for every rating: "FIRST-PRINCIPLES + STANDARDS + PUBLISHED EVIDENCE (not a lab test)". Every change in the
claims table is logged in NOTES_LOG with why (rule detail 8). Whatever the result, the main verdicts do not change
(the fog/dew water claims are already WRONG by about 700x).

## 5. Software
pvlib (free solar library, Sandia National Laboratories) installed into ~/skynovax-venv. Version: the newest that installs
WITHOUT changing numpy 1.26.4 / pandas 2.1.4 / scipy 1.11.4 (checked first with a dry run); the exact version is written to
ENVIRONMENT_2026-12-15_mesh.txt. Pratham runs the install (2 commands) and the script (about 1 minute).

## 6. Outputs
Gap4_Check/mesh_exposure/: mesh_exposure_results.csv (every number with its source), MESH_EXPOSURE.md (plain-language
result with limits), sources list with checked DOIs. Then the claims table is re-run and committed.

## 7. Time
Claude about 2-3 h (sources read in full + script + write-up); Pratham: yes to this plan, 2 install commands, 1 run,
about 15 min reading.
