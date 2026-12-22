# SkynovaX – Day 1 report: EnergyPlus typical floor, plain wall

**Status:** done, with the open points in section 8.
**Everything here is MODELLED (computer simulation). Nothing in this report is a measurement of a real building.**
Tool: EnergyPlus 26.2.0 (official NREL/DOE release). Weather: Bahrain Intl. Airport TMYx 2011–2025.
Date: 1 Dec 2026.

---

## 1. Headline

| Result (typical middle floor, 20,408 m², plain wall) | Value |
|---|---|
| Electricity use (EUI) – likely | **122 kWh per m² of floor per year** |
| Range: good / likely / bad (see section 6) | **84 / 122 / 168 kWh/m²·yr** |
| Chiller share of electricity | 53 % (all HVAC = chiller + fans + pumps + reheat: 59 %) |
| Peak electricity | 46 W/m² (27 Aug, 14:00) |
| Cooling coil design load / chiller size | 73 W/m² / 87 W/m² (chiller rated at 35 °C, sized to still cover the load at 46 °C) |
| Hours too warm while occupied | 44 h/yr (ASHRAE 90.1 limit: 300 h) |

**Your 164 kWh/m²/yr check number is the wrong benchmark.** It comes from Alsheglawi et al. (Energies 2021):
the electricity bills of **three two-storey houses (209 m²) in Hamad Town**. It is a house number, not an office-tower number,
so neither "our model matches 164" nor "our model misses 164" means anything. Section 5 compares with office data instead.

---

## 2. What was built

* One typical **middle** floor of the tower (floor 25, 87.5 m up): 142.857 m × 142.857 m, 3.5 m high, from doc 00 section 0.1.
  The floor's façade is 2,000 m²; × 50 floors = your 100,000 m². ✓
* 5 zones: 4 perimeter zones 4.57 m deep (ASHRAE 90.1 Appendix G rule) + 1 core. **The core is 87.6 % of the floor** and has no windows.
* Floor and ceiling are "adiabatic" (same conditions above and below), each carrying half of a 200 mm concrete slab.
* Plain wall: render + 200 mm hollow block + 40 mm XPS + gypsum, **U = 0.545 W/m²K** (Bahrain EWA limit 0.57). Outside surface solar absorptance **0.70**.
* Windows: 40 % of the wall, U 2.84, SHGC 0.22, VT 0.35 (ASHRAE 90.1-2019 climate zone 0 values).
* People, lights, plug loads, air leakage, fresh air, setpoints, schedules: **copied by script from the official DOE/PNNL ASHRAE 90.1-2019 Large Office model** that ships with EnergyPlus; work week moved to Sunday–Thursday.
* HVAC: VAV air system with electric reheat, air-cooled screw chiller (COP 2.96 at 35 °C, from ASHRAE 90.1-2019), real manufacturer performance curves valid to 46 °C.

Every input, its value and its source (or the word ASSUMPTION) is in `inputs/inputs_and_sources.csv` (44 rows).

---

## 3. Problems found while building, and how they were fixed

A senior reviewer would catch each of these, so they were fixed before reporting numbers:

| # | Problem | Effect if left | Fix |
|---|---|---|---|
| 1 | EnergyPlus's built-in chiller curves stop at 35 °C outdoor air; Bahrain is above that for most of the summer and EnergyPlus quietly clips the curve. | Chiller looks too efficient on hot days. Together with #2 and #3, the first run had **854 h** too warm. | Replaced by the Carrier 30XA400 curves from EnergyPlus's own dataset (catalogue data, valid to 46.1 °C). |
| 2 | Chiller autosized at its 35 °C rating loses 15 % capacity at 46 °C. | Too warm on hot afternoons. | Chiller selected to meet the load at 46.1 °C (Gulf practice) → sizing factor 1.18. |
| 3 | EnergyPlus sizes the cooling coil on the hottest **dry** day. Bahrain's worst load is the **humid** day (dew point ~30 °C). | Coil ~30 % too small (1.01 MW instead of 1.50 MW). | Coil design point set to the mixed air on the 0.4 % wet-bulb design day (two-pass: sizing run → annual run). |
| 4 | South façade peaks in **November** (low sun), not July. | After #1–3: still 164 h too warm (case `no_monthly_dd`). After #4: **44 h**. | Added the 12 monthly design days from the Bahrain design-day file. |
| 5 | US prototype schedules use a Mon–Fri week. | Wrong days off. | Moved to Sun–Thu work, Fri off, Sat reduced (script, not hand edit). |
| 6 | I also tried to run the official US prototype tower with Bahrain weather as a second check. | Its equipment is fixed-sized for Denver: 3,258 h too warm. | **Dropped** as a benchmark. Not used anywhere. |

---

## 4. Numerical checks (quality bar #3)

| Check | Result | Pass? |
|---|---|---|
| Timestep 4 / 6 / 12 / 20 per hour | 122.00 / 122.30 / 123.02 / 123.26 kWh/m² → **0.8 %** from 6 to 20 | ✓ (< 1 %) |
| Warm-up 6 days vs 20 days | 122.30 vs 122.30 (EnergyPlus converged after 6) | ✓ |
| Wall solver: CTF vs finite-difference (the solver PCM needs) at 20/h | 123.26 vs 123.25 | ✓ (0.01 %) |
| Finite-difference nodes: normal vs ~1.7× finer | 123.25 vs 123.25 | ✓ |
| Same inputs run twice | Identical to every digit | ✓ reproducible |

**Decision for Day 2:** PCM needs the finite-difference solver at 20 timesteps per hour. So **all Day 2 comparisons
(with and without coating/PCM) will be run at 20/h**, so that the 0.8 % timestep effect cancels out.

---

## 5. Sanity check against real buildings (quality bar #4)

![benchmarks](results/figures/fig2_benchmarks.png)

| Benchmark | Value | Like-for-like? |
|---|---|---|
| "164" in doc 00 | Bills of 3 houses, Hamad Town (Alsheglawi et al., Energies 2021) | **No – houses** |
| Kuwait City offices (Al-Anzi 2007, in UN-ESCWA Kuwait case study) | 9 buildings, **measured**: 234–632, median 404 kWh/m²·yr | Partly – older offices |
| Almoayyed Tower, Manama (172 m) | ~48,000 kWh/day over 48,419 m² ≈ **~360 kWh/m²·yr** (Sabri, Univ. of Bahrain student paper; source of the figure not stated) | Weak – unclear source |
| Bahrain EWA: AC ≈ 60 % of building electricity | Model: HVAC = 59 % | ✓ matches |

**Why the model is 2–3× lower than the measured Gulf offices – and why that is expected, not an error:**

1. The model is a **new building built to today's code** (LED lighting 6.9 W/m², good glass, efficient fans). The measured offices are older buildings (Kuwait data is from 2007; even Kuwait's 2010 code still allowed 20 W/m² for lighting).
2. It is **one middle floor only**: no lifts, lobby, car park, plant rooms, data/server rooms, kitchens, hot water or outside lights. These are added on Day 2 at tower level.
3. Real buildings are usually run worse than models (over-cooling, equipment left on, poor maintenance). The "bad" bundle (168) shows that just a few of these push the number up by 38 %.

**Bottom line:** the model sits where a new, well-run, code-compliant office floor should sit; it is **not** a picture of today's average Gulf tower. This matters for Day 2: savings in **%** carry over reasonably; savings in **kWh** depend on which baseline you choose. I recommend keeping the code-compliant baseline (this is what ASHRAE 90.1 Appendix G and LEED use) and stating it clearly.

I did not find any published measured data set for **Bahrain** office towers. This is a real gap in the validation (see section 8).

---

## 6. Uncertainty (quality bar #5) – preliminary, full version on Day 3

![sensitivity](results/figures/fig3_sensitivity.png)

* **good / likely / bad = 84 / 122 / 168 kWh/m²·yr**
  * *good* = low plug loads, water-cooled chillers (COP 6.28), economizer, tighter and lighter walls
  * *bad* = high plug loads, older lighting, SHGC 0.40 glass, over-cooling to 22.5 °C, leaky façade, darker wall, no daylight dimming
* Biggest drivers: **chiller type** (−22), **plug loads** (±17), **lighting** (+15). All are inside the building, not in the façade.
* **Wall colour barely matters: absorptance 0.5 → 0.9 changes the EUI by only 0.5 kWh/m² (0.4 %).**

---

## 7. Early warnings for Day 2 (not conclusions yet – Day 2 tests them properly)

**7a. The 20–30 % cooling cut from the coating is very unlikely to survive on this tower.**
On the typical floor, opaque walls bring in only **1.6 %** of the heat the AC removes from the rooms, windows 11.9 %,
and lights + plugs + people **85 %** (figure 5). Reason: the floor plate is 142.9 m deep, so 87.6 % of it never sees the façade.
Even a perfect coating on the walls cannot remove 20 % of the cooling if the walls only cause ~2 %.
Doc 00 (B3) also compared the coating to a **black** wall (absorptance 0.95). Real plain walls are ~0.5–0.8.

![heat sources](results/figures/fig5_heat_sources.png)

**7b. The window part of the coating.** Doc 01 says the window version keeps "SRI 80+" while staying "perfectly clear".
A clear window cannot reflect ~65 % of sunlight; at best a coating can block the invisible infrared part. Today's code glass
already has SHGC 0.22, so the window coating must be compared with that glass, not with plain glass.

**7c. The PCM cannot refreeze at night in summer.** The PCM melts at 24–26 °C (doc 03). In the Bahrain weather file,
**no night from May to October drops below 24 °C** (the average night minimum is 28–33 °C). Night purge (doc 03's main
recharge method) cannot work in those 6 months, so the PCM will stay liquid unless the AC refreezes it. Day 2 will model this
with EnergyPlus's validated PCM model, but I need a **real product data sheet** (melting curve) – see section 9.

**7d. A simple scale-up gives ~125 GWh/yr for 50 typical floors.** Doc 00 assumed 167 GWh/yr (houses' 164 kWh/m² × 1.02 million m²).
Day 2 will build the real tower total (top/bottom floors, roof, lifts, etc.) before any savings are computed.

---

## 8. Self-review (as a senior building-energy engineer would review it)

**Would pass:**
* Official, validated EnergyPlus release; standard validated models only (CTF/CondFD, simple glazing, VAV, EIR chiller).
* Every input traceable to a named source or labelled ASSUMPTION; schedules and loads copied by script from the DOE/PNNL prototype.
* Timestep, warm-up and solver checks done; results reproducible to every digit; unmet hours 44 < 300.
* Humid-climate sizing and hot-weather chiller curves handled (most student models miss this).

**Would NOT pass yet / limits I must state:**
1. **No measured data for this building** (it does not exist), and **no Bahrain office benchmark set found**. Validation rests on (a) validated tool + standard inputs and (b) indirect Gulf benchmarks. This is the honest ceiling – it cannot be fixed in 6 days.
2. **Geometry is unrealistic for an office**: 142.9 m deep floors, 88 % with no window. Real towers keep desks within ~12–15 m of a window. This makes the façade matter much less. Suggest Day 2 also runs a "realistic slender tower" variant with the same 100,000 m² of façade, so the result does not depend only on this geometry.
3. Only a middle floor so far: no roof, ground floor, lifts, lobby, car park, plant rooms (Day 2).
4. Simplifications: no ceiling plenum, no furniture mass, no window frames, no blinds, no neighbouring buildings, one air handler per floor.
5. HVAC uncertainty is the biggest single factor (air- vs water-cooled vs district cooling). Air-cooled is my assumption for Bahrain; Day 3 must keep this as a range.
6. Typical weather year only (no extreme year, no future climate).
7. The benchmark numbers are weak: Kuwait data is 2007; the Almoayyed figure comes from a student paper with no stated source.
8. Unmet-hours figure includes a few hours on Fridays where the US prototype counts 5 % occupancy while HVAC is off – a known prototype artefact.
9. Results come from Linux; your Windows rerun should match but has not been checked yet (README step 5).

**Can it be done to the standard in the time?** Day 1: yes, with limits 1 and 2 stated openly. For Day 2 the
coating and PCM tests can be done properly **only with real material data** (section 9). Without it I would have to invent
properties, which would break quality bar #1 – I will not do that and call it industry grade.

---

## 9. What I need from you for Day 2

1. **PCM product:** pick a real one with a published enthalpy (melting) curve, e.g. Rubitherm RT25HC, Croda CrodaTherm 24W, or Microtek MPCM-24D. If you are not sure, I can choose the closest match to doc 03 and label it.
2. **Coating:** do you have any measured solar reflectance / emittance for your formulation? If not, Day 2 will use published values for commercial cool wall coatings as a range (labelled), not the SRI numbers from doc 01.
3. Confirm the baseline: **new code-compliant tower** (my recommendation) or "typical existing Gulf tower".

---

## Sources

* EnergyPlus 26.2.0 release: github.com/NREL/EnergyPlus/releases/tag/v26.2.0
* Weather: climate.onebuilding.org, BHR_MU_Bahrain.Intl.AP.411500_TMYx.2011-2025 (incl. ASHRAE 2025 design conditions)
* DOE/PNNL ASHRAE 90.1-2019 Large Office prototype (ExampleFiles/ASHRAE901_OfficeLarge_STD2019_Denver.idf in EnergyPlus)
* ASHRAE 90.1-2019 Table 5.5-0 (via PNNL 90.1-2019 envelope training, energycodes.gov) and Table 6.8.1-3 (replicated in Washington State WAC 51-11C-403323)
* Bahrain EWA revised thermal insulation values (walls 0.57, roofs 0.3 W/m²K): News of Bahrain, 16 May 2018; World Bank Building Green – Bahrain
* Alsheglawi et al., Energies 2021, 14(23), 8088 (the "164" source – residential)
* UN-ESCWA, Kuwait case study on energy efficiency in buildings (Al-Anzi 2007 office survey; Krarti & Hajiah 2011)
* Sabri R., "Reducing Energy Demand in High-Rise Buildings: Almoayyed Tower, Bahrain", University of Bahrain
* EnergyPlus DataSets/AirCooledChiller.idf (Carrier 30XA400 catalogue curves)
