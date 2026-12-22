# SkynovaX: an honest check of an adaptive facade's claims in Gulf conditions

**Pratham Khopkar · Manama, Bahrain · December 2026**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25534055.svg)](https://doi.org/10.5281/zenodo.25534055)

**Cite as:** Khopkar, P. S. (2026). *SkynovaX: an honest check of an adaptive facade's claims in Gulf conditions* (v1.0). Zenodo. https://doi.org/10.5281/zenodo.25534055

SkynovaX is an adaptive building facade I designed (2nd place, Junior division, Bahrain Student's Science and Innovation
Congress 2026). This repository tests the energy, water and CO2 claims in its design documents with the official
EnergyPlus building simulation program, real weather for six Gulf cities, future climates and real products. Several of my
own claims turn out to be wrong, and the report says so.

**Start here:** the [1-page summary](report/SUMMARY_1page.md), then the report:
[sections 1-3 (introduction, claims, method)](report/sections_1-3.md) and
[sections 4-7 (results, meaning, limits, conclusion)](report/sections_4-6.md).

## Main results (all modelled, not measured)
- Tested energy savings reach only 6-21 % of the low end of what was claimed; the phase-change material gives no measurable
  saving in Gulf summers.
- 107 claims rated by one rule fixed beforehand: 21 RIGHT, 20 PARTLY, 29 WRONG, 37 NOT TESTED
  ([claims table](Gap4_Check/results/CLAIMS_TABLE.md)).
- Exterior window film saves about 2.6-3.2 % of an existing tower's electricity, but this is not robust; its main value is
  heat safety in future heat waves and power cuts ([decision guide](report/DECISION_GUIDE.md)).
- The 316L fog mesh life depends on the site: measured Gulf data show early failure on the shore
  ([mesh check](Gap4_Check/mesh_exposure/MESH_EXPOSURE.md), [Gulf field evidence](Gap4_Check/mesh_exposure/GULF_FIELD_EVIDENCE.md)).

## What is where
| Folder | Contents |
|---|---|
| `EnergyPlus_Day1/` | one typical office floor; model checks |
| `EnergyPlus_Day2/` | whole towers, every SkynovaX layer, hot-day peak, power cut |
| `Day3_Part0/` | non-thermal layers (carbon capture, CO2 storage, sensing, fog) by mass and energy balances |
| `Day3_Uncertainty/` | 200 sampled buildings: ranges and which inputs matter |
| `Day4_Windows/` | real window products, six cities, future climates, power cuts (4A); 150 sampled towers (4B) |
| `Gap3_Measured/` | towers matched to measured Gulf office energy use |
| `Gap4_Check/` | claims table, its rule and independent review; fog-mesh exposure check |
| `WeatherTiming_Check/` | check of sunlight timing in the weather files |
| `New_results/` | dew physics model |
| `report/` | report, summary, figures, captions, reference check, decision guide |
| `SkynovaX-Adaptive-Facade/` | the original SkynovaX design documents and prototype software |

Each folder has `inputs/` (every value with its source or the label ASSUMPTION), `scripts/` and `results/`.

## Reproducing the results
- EnergyPlus 26.2.0 (official release, Linux build), run on Ubuntu 24.04 under WSL. Python package versions are recorded in
  `ENVIRONMENT_*.txt`. Every tower is built by a script; no result is typed in by hand.
- File fingerprints (SHA-256) of the results are in `MANIFEST_*.sha256`.
- Weather files come from climate.onebuilding.org (TMYx 2011-2025) and the Future Weather Generator.

## Reproducibility and audit trail
The working record is kept as it was, so every step can be checked:
- **Plans and rules, saved before the results they judge:** `DAY4_PLAN.md`, `Day4_Windows/RUN_PLAN_4A.md`,
  `Day4_Windows/RUN_PLAN_4B.md`, `GAP3_PLAN.md`, `Gap4_Check/CLAIMS_RULE.md`, `Gap4_Check/mesh_exposure/MESH_EXPOSURE_PLAN.md`,
  `WeatherTiming_Check/PLAN.md` and `RUN_PLAN.md`. Each carries its date and was saved in git before its results.
- **Full working history:** this public repository starts from a clean copy of the finished project. The full working
  history (every commit with its date, including private planning notes) is kept privately and can be shown on request;
  commit IDs quoted in the write-ups refer to that history.
- **Day-by-day log of decisions and changes, including changes made after results and why:** `NOTES_LOG.md`.
- **Reviews and responses:** `Day4_Windows/DAY4A_REVIEW.md`, `Day4_Windows/DAY4B_SITTING*_REVIEW.md`,
  `Gap3_Measured/GAP3_REVIEW.md`, `Gap4_Check/review/` with `Gap4_Check/REVIEW_RESPONSE.md`, and
  `Gap4_Check/mesh_exposure/review/` with its `REVIEW_RESPONSE.md`.
- **Sources:** `report/REFERENCES_CHECKED.md` and `Gap4_Check/mesh_exposure/SOURCES_STATUS.md`.

## Credits
The idea, the theory and this study are by Pratham Khopkar, who also wrote the design documents with help from AI tools. The tabletop model shown at the
competition was built by Akshat Suresh Kumar.

**Use of AI:** Claude, an AI assistant made by Anthropic, helped write the simulation and analysis code, carried out checks,
and wrote first drafts of the report text, which I checked and edited. AI tools also helped draft parts of the original
SkynovaX design documents. The independent re-checks were done by a separate AI
reviewer. No AI produced any result number: every number comes from EnergyPlus or a script in this repository.

## Licence
Code: MIT ([LICENSE](LICENSE)). Report, figures, tables and results: CC BY 4.0 ([LICENSE-TEXT.md](LICENSE-TEXT.md)).
Third-party data and tools keep their own terms. Papers received privately from their authors are not included.
