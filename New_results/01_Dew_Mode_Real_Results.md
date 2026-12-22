# Finding 01 · How much water can SkynovaX's dew mode really collect?

**Notebook:** [`notebooks/SkynovaX_Digital_Twin_01_Dew_Physics.ipynb`](../../notebooks/SkynovaX_Digital_Twin_01_Dew_Physics.ipynb) (open it in Colab and choose **Run all** to reproduce every number here)
**Date:** 30 November 2026 · **Status:** modeled and cross-checked; not yet tested with a physical dew panel

---

## Short answer

| Design | Collected water, Bahrain | Range (bad year / pessimistic → good year / optimistic) |
|---|---|---|
| **Vertical façade mesh** | **0.1 L/m² per year** (most likely) | 0.0 – 0.4 L/m² |
| **Roof dew panel, 30° tilt** | **5.7 L/m² per year** (most likely) | 1.5 – 20.9 L/m² |
| Original assumption (Document 2) | 412 L/m² per year | — |

For the 100,000 m² façade, this means about **7 m³ of water per year** (1–43 m³), not 41,201 m³.

**What we learned:** a vertical façade is a poor place for passive dew collection in the Gulf. That holds under every combination we tested. Dew collection belongs on **roofs at low tilt**, and even there it gives a few to a few tens of litres per m² per year, not hundreds.

---

## Why the original number was too high

Document 2 assumed 98 W/m² of night-sky cooling and that **all of it** turns into water, for every humid night hour (2,639 h). The physics shows:

1. **The 98 W/m² was about the right size.** The weather file gives a median of about 100 W/m² for a flat surface in the humid season. A standard sky formula gives about 62 W/m², so the real value is somewhere in that range.
2. **Most of that cooling never makes water.** It is used up fighting heat from the warm air and wind, and in cooling the surface down to the dew point first. Water only forms in the hours when the surface actually gets below the dew point.
3. **A vertical surface sees only half the sky,** and mostly the warm sky near the horizon. That leaves very little cooling to work with.

---

## How the result was produced

| Step | What we did |
|---|---|
| Physics | Heat balance on the collector for every hour: radiation to the sky = heat from the air + heat released by condensing water. Sky brightness varies by direction (Martin & Berdahl, 1984). Three published heat-transfer formulas. |
| Weather | Bahrain International Airport typical year (TMYx 2011–2025, Climate.OneBuilding.org) and 15 real years 2011–2025 (ERA5 via Open-Meteo). |
| Uncertainty | 1,000 simulated years per design. Each draws: coating emissivity (0.85–0.97), wind at the collector (30–120 % of airport wind), heat-transfer formula, open mesh or backed panel, share of water actually collected (50–90 %), weather year, and sky brightness (weather-file vs standard formula). |
| Cities | Bahrain, Dubai, Doha, Kuwait, Riyadh, Muscat, 2016–2025, all tilts from 0° to 90°. |

### What drives the uncertainty (façade mesh), largest first
1. Night sky brightness
2. Open mesh vs backed panel
3. Weather year
4. Heat-transfer formula
5. Wind at the mesh
6. Share of water collected
7. Coating emissivity

---

## Validation: 4 of 5 checks passed

| Check | Result | Pass? |
|---|---|---|
| Energy balance closes every hour | largest error 2.8 × 10⁻¹² W/m² | ✅ |
| Agrees with the field-validated Beysens (2016) formula, ±30 % | physics 8–26 L/m²/yr vs formula 2.9 L/m²/yr (standard 30° foil) | ❌ |
| Never beats the physical ceiling (~0.8 L/m² per night) | best night 0.59 L/m² | ✅ |
| Dew frequency and nightly yield like field studies (41 ± 14 % of nights, 0.13 ± 0.10 L/m²) | 51 % of nights, 0.14 L/m² | ✅ |
| Within the published range for Arabian coasts (up to ~100 L/m²/yr, plain foil) | 8–26 L/m²/yr | ✅ |

**About the failed check.** The Beysens formula switches dew off whenever the 10 m wind is above 4.4 m/s, and it is very sensitive to large gaps between air temperature and dew point. Both are common on Bahrain nights, so the formula gives less than our physics. We did **not** change the model to make it pass. We read the physics as an **upper estimate** and the formula as a **lower estimate**. Two pieces of evidence point to the truth lying between them:

- The roof-panel result after uncertainty (most likely **5.7 L/m²/yr**) is close to the only Gulf field measurement we found: a 1 m² aluminium collector at 30° in Abu Dhabi, about **0.016 mm per day ≈ 6 L/m² per year** (Sizirici 2019; the paper's units are not fully consistent).
- A University of Bahrain study (Alnaser & Barakat 2000) reports dew rates in kg/m² **per hour** that are about 25× above the physical limit, so we believe its units are mislabelled and did not use it.

---

## Gulf cities (best tilt, 70 % collection, 10-year average)

In this model **Dubai** had the highest dew potential: up to about **52 L/m² per year at 0° (flat)**, with a lower physics estimate of about 31. The best tilt, the vertical-façade value and the field-formula value for every city are in the table in section 6 of the notebook.

---

## Limits

- **Fog is not modeled.** Fog capture (Document 2, step C4) is a separate process and needs its own study.
- **Steady state each hour.** Fine for a thin mesh, not for thick panels.
- **Wind at the collector is a range,** not a CFD airflow model of the tower.
- **Dust and ageing** of the coating over time are not included.
- **No physical test yet.** The decisive next step is a small dew panel on a Bahrain roof, weighed every morning, with sky-radiation and weather logging, compared night by night with this model. Sky brightness, the largest uncertainty, should be measured directly in that test.

---

## What this changes for SkynovaX

- The **façade dew-mesh water figure (41,201 m³/yr) should not be used.** Replace it with this finding or remove it.
- If water harvesting stays in the design, move it to **low-tilt roof panels** and present it as a small extra, a few m³ per year for this tower, not a main benefit.
- **Fog harvesting** may be worth a separate study, since it does not rely on night-sky cooling.

---

## Sources

- Beysens, D. (2016). Estimating dew yield worldwide from a few meteo data. *Atmospheric Research* 167, 146–155.
- Vuollekoski, H. et al. (2015). Estimates of global dew collection potential on artificial surfaces. *Hydrology and Earth System Sciences* 19, 601–613.
- Martin, M. & Berdahl, P. (1984). Characteristics of infrared sky radiation in the United States. *Solar Energy* 33, 321–336.
- Ritter, F., Berkelhammer, M. & Beysens, D. (2019). Dew frequency across the US from a network of in situ radiometers. *HESS* 23, 1179–1197 (field ranges from a review of 25 condenser studies).
- Haechler, I. et al. (2021). Exploiting radiative cooling for uninterrupted 24-hour water harvesting from the atmosphere. *Science Advances* 7, eabf3978.
- Sizirici, B. (2019). Dew, fog and rain collector in a hyper-arid climate: case study in Abu Dhabi. *E3S Web of Conferences* 122, 01006.
- Alnaser, W. E. & Barakat, A. (2000). Use of condensed water vapour from the atmosphere for irrigation in Bahrain. *Applied Energy* 65, 3–18.
- Lawrie, L. K. & Crawley, D. B. (2026). Development of Global Typical Meteorological Years (TMYx). climate.onebuilding.org.
- Weather reanalysis: ERA5 (ECMWF), accessed through the Open-Meteo historical weather API.
