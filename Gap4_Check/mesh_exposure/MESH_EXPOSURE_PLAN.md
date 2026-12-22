# Fog-mesh exposure check - PLAN v2 (15 Dec 2026 19:45, BEFORE any calculation; needs Pratham's yes)
v1 (19:42, MESH_EXPOSURE_PLAN_v1.md) was replaced at Pratham's request ("much more advanced, better for the research")
before any number was calculated. v2 keeps v1's scope and honesty rules and adds physics at the metal surface,
uncertainty, sensitivity, validation and an independent check.

## 1. Question and honest scope (unchanged)
Claims: doc 02 says the 316L + TiO2 mesh (a) "passed" > 1,000 h UV, (b) >= 1,000 h salt spray, (c) keeps > 80 % self-
cleaning after 1 year outdoors (row W13), and (d) lasts 15-25 years outdoors (row W15). No mesh was made, no test was run.
This is a FIRST-PRINCIPLES + STANDARDS + PUBLISHED-EVIDENCE assessment, NOT a lab test, and is never called one. It
cannot say whether this coating would crack, peel or have pinholes (that depends on how it is made).

## 2. What makes v2 stronger
1. Wetness at the METAL, not in the air: an hourly heat balance of a thin wire (sun absorbed, long-wave exchange with
   sky and ground, convection with published cylinder correlations) gives the wire temperature every hour; from it the
   humidity AT the wire surface, dew on the wire, and the hours when a salt film is liquid. (Night sky cooling makes a
   thin wire wetter than the air humidity suggests; this is why v1's air-humidity count is not enough.)
2. Salt: chloride deposition estimated from a published sea-salt deposition model (vs distance to the sea and wind),
   CALIBRATED against measured Gulf coastal values; Bahrain's ISO 9223 class estimated with a range, and compared with
   the nearest measured Gulf sites (Dubai: CX).
3. Pitting with time and uncertainty: the published power law for pit depth d = A x t^n (the ISO 9224 / long-term
   atmospheric corrosion form) fitted to published 316L field data from Gulf / severe-marine sites; Monte Carlo over
   A, n, wire diameter and site severity -> distribution of the time for a pit to go through a wire, and the
   probability of perforation within 15 and 25 years.
4. UV: hourly spectral UV on the tilted mesh (pvlib SPECTRL2), compared with the ASTM G154 lamp dose; plus a published
   check of whether TiO2 itself degrades under UV.
5. Self-cleaning: a yearly budget of dust landing (published Gulf rates) vs water available to wash it (rain from a
   published long-term record + water the mesh itself collects, Finding 01 / Part 0), plus what TiO2 photocatalysis can
   remove (organic dirt) and cannot (mineral dust).
6. Sensitivity: which input moves each result most (one-at-a-time ranges + rank correlation over the Monte Carlo).
7. Validation before use: (a) pvlib sun on walls vs our own Part 0 sun code (settles the Part 0 file contradiction found
   by the reviewer); (b) the wire-wetness model's dew frequency vs the field range used in Finding 01 (41 +/- 14 % of
   nights); (c) the heat balance closes every hour; (d) the chloride model vs the measured Gulf values it was not fitted to.
8. Independent check: a separate agent (no memory of this work) re-computes the key numbers from the files, as in gap 4.

## 3. Inputs
- Weather: EnergyPlus_Day1/weather/BHR_MU_Bahrain.Intl.AP.411500_TMYx.2011-2025.epw (8,760 h). Rain from a published
  long-term Bahrain record (the file's 16.9 mm/yr is a known weakness of typical-year files).
- Mesh: tilt 35-45 deg (doc 02), 4 orientations. Wire diameter ASSUMPTION 0.10 / 0.15 / 0.25 mm (bad/likely/good for the
  claim); absorptance/emissivity of TiO2-coated steel from published values (range).
- Every other input gets a named source or is labelled ASSUMPTION with bad / likely / good values, in
  inputs/mesh_inputs_and_sources.csv, written BEFORE the script runs. Sources that a result hangs on are read in full
  and cited with checked DOIs; standards by number.

## 4. How the claims will be rated (FIXED NOW; rule detail 6 of Gap4_Check/CLAIMS_RULE.md)
W13 split into W13a (UV), W13b (salt spray), W13c (self-cleaning); W15 one row.
- RIGHT: physics + published evidence support the claim in Bahrain conditions.
- PARTLY: only under some conditions (e.g. only with regular washing; only for organic dirt; only the TiO2, not the steel).
- WRONG: physics or Gulf field evidence contradict it. For W15 specifically: WRONG if the likely time for a pit to go
  through a wire is < 15 years; PARTLY if it is 15-25 years or if the probability of perforation within 25 years is
  10-50 %; RIGHT if the likely time is > 25 years and that probability is < 10 %.
- NOT TESTED: the evidence does not reach the claim (always true for "passed" as a statement about tests done).
Evidence type for every rating: "FIRST-PRINCIPLES + STANDARDS + PUBLISHED EVIDENCE (not a lab test)". Every change in the
claims table is logged (rule detail 8). The main verdicts cannot change (the fog/dew water claims are WRONG by ~700x).

## 5. Software and runs
pvlib (Sandia National Laboratories, free) into ~/skynovax-venv, newest version that installs WITHOUT changing numpy 1.26.4 /
pandas 2.1.4 / scipy 1.11.4 (dry run first); versions written to ENVIRONMENT_2026-12-15_mesh.txt. One script,
mesh_exposure.py (Monte Carlo seed fixed and written down), run by Pratham on the laptop (a few minutes).

## 6. Outputs
inputs/mesh_inputs_and_sources.csv; results/*.csv (every number with its source); MESH_EXPOSURE.md (plain-language result,
limits, sensitivity, validation table); independent review folder; claims table re-run and committed.

## 7. Time (honest)
Claude about 4-6 h over today and Wed 16 Dec (sources read in full, inputs file, script, validation, write-up, review).
Pratham about 30-40 min: yes to this plan, 2 install commands, 1-2 runs, reading. Drafting report sections 4-6 moves to
Wed evening / Thu morning; Thu's rewrite of sections 1-3 is not affected.

## 8. Amendment 19:47 (still BEFORE any calculation): pits can stop growing
While finding sources: long-term field data on 304/316 stainless steel show that the deepest pit often stops growing after
a few years (a "maximum pit size" set by how much current the thin salt-water film on the metal can carry; Chen & Kelly,
J. Electrochem. Soc. 2010; Mohammed-Ali et al., J. Electrochem. Soc. 2014), while other data fit a power law with exponents
up to ~0.6 (Muto et al., quoted there). A pure power-law extrapolation to 15-25 years can therefore overstate pit depth.
So step 3 uses BOTH, as two named cases, reported side by side:
 (i) power law d = A x t^n, A and n from published 316 field data (n range from the sources);
 (ii) bounded pit: d = min(A x t^n, d_max), d_max from the published maximum-pit-size model / long-term data for the
     salt load and humidity range of section 2.
Failure criterion (ASSUMPTION, written now): a pit deeper than the wire radius (half the diameter) counts as a wire failure;
sensitivity at 1/4 and 3/4 of the diameter. W15 is rated on case (ii) if the sources show bounding at comparable
severity, otherwise on case (i); the reason is written with the rating. Both cases are always shown.

## 9. Addendum 19:59 (still BEFORE any calculation): three gaps found in Claude's self-review after commit 603b171
1. Rain: the published Bahrain airport normals 1991-2020 were found (85.1 mm/yr; 12.6 days a year with >= 1 mm; none June-Sept).
2. Washing rule was missing: a day with >= 1 mm rain washes the salt off (ASSUMPTION; sensitivity >= 5 mm).
3. The pit-growth Monte Carlo had no defined A for each n: it is now anchored to published 5-year pit depths (13.6-20 um),
   n 0.2-0.6, capped at the 80 um bound. All in inputs/mesh_inputs_and_sources.csv.

## 10. Addendum 20:12 - script written; BEFORE the real run (tested only on scrambled weather, results meaningless)
- W15 rule made precise: RULE B, chosen by Pratham 20:11 with the consequence disclosed beforehand (the pitting part uses
  only committed inputs, so Claude could see: a draft threshold rule on salt dose - 600 ug/cm2, not from a source - would
  give RIGHT; rule B gives PARTLY). Rule B: for the likely wire, a case "survives" if median time to failure > 25 yr and
  P(fail within 25 yr) < 0.10, "fails" if median < 15 yr; RIGHT if both cases survive, WRONG if both fail, else PARTLY.
- W13a-c: per section 4 ("passed" = statement about tests done) they stay NOT TESTED; the computed context goes in the reason.
- Validation pass thresholds fixed now: V1 pvlib vs Part 0 sun on walls - all four within 5 %, each facade within 10 %;
  V2 flat dew condenser - 27-55 % of nights with dew (41 +/- 14 %); V3 heat balance residual < 1e-6 W/m2.
- DEVIATIONS from plan v2, stated openly: (a) no chloride deposition MODEL was built - measured Gulf ranges are used directly,
  so validation V4 is not applicable; (b) the pitting Monte Carlo is run separately for each case and each wire diameter
  (not mixing cases, which would make a probability meaningless).
- Every method constant (sky model, albedo 0.2, mid-hour sun, SPECTRL2 use, Gueymard precipitable water, ozone, dusty-air
  sensitivity AOD 0.5, wire geometry, Churchill-Bernstein constants, 0.2 m/s speed floor, latent heat ignored, washing Monte
  Carlo, salt capture x1) is listed in METHOD at the top of scripts/mesh_exposure.py, which is committed before it is run.
