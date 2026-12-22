# Day 3 – Part 0: carbon capture, CO2 storage, graphene control, fog

Method: mass and energy balances with published measured data and life-cycle carbon. Not measured on a SkynovaX tile.
Inputs and sources: `inputs/part0_inputs_and_sources.csv` (bad / likely / good for the claim).

## Claims vs evidence

| layer | claim | claimed | evidence | verdict |
|---|---|---|---|---|
| Carbon capture | Tiles capture 79.5 t CO2/yr (0.09 mmol/g, 2 cycles/day) | 79.5 t/yr | 79.5 t/yr with the doc's own numbers (range 13-1325) | ARITHMETIC HOLDS; capacity never measured |
| Carbon capture | Capture is a meaningful climate benefit for the tower | - | 0.06 % of the tower's own electricity CO2 (125,286 t/yr); range 0.011-1.06 % | FAILS (tiny) |
| Carbon capture | Regeneration energy is reasonable for DAC | 50-101 MJ/kg CO2 | at the doc's 0.09 mmol/g: 50-101 GJ/t = 7-14x commercial DAC (~7 GJ/t); only a much better sorbent (0.5 mmol/g) would bring it near commercial (9 GJ/t) | FAILS (7-14x worse than commercial DAC) |
| Carbon capture | Fans use under 0.20 W per tile (stays carbon-negative) | < 0.20 W/tile | if a fan drives the doc 04 design flow (0.15-0.25 m/s at 45-90 Pa) it needs 11-75 W per m2 of sorbent face, so the face must be under 27-178 cm2 per tile; with wind-only (passive) flow it holds | PARTLY (holds only with passive flow or a very small sorbent face; docs 00 and 04 disagree) |
| Carbon capture | Tiles stay carbon-negative | net CO2 removal | net removal if regeneration heat comes from the grid: -1,516 t/yr, i.e. it ADDS CO2 (the heat emits ~19x what is captured); with free solar heat: about zero (-7 t/yr after sorbent manufacture; range -546 to +1,312) | FAILS unless heat is truly free AND sorbent footprint is low; PARTLY in the good case |
| Carbon capture | Regeneration can be fully solar-powered with ~0.05-0.10 m2 collector per tile | 0.05-0.10 m2 | 0.09-0.14 m2 per tile on a vertical facade (doc assumes 50 % collector efficiency at 85-95 C); one of the two daily cycles is at night, so heat storage is also needed | PARTLY (area OK, needs 85-95 C heat + storage) |
| Carbon capture | Regeneration temperature | one value | 40-80 C (section 4) vs 85-95 C (sections 5, 11) | INCONSISTENT DOCUMENT |
| CO2 storage | 1 t Ca(OH)2 locks up CO2 | 0.59 t (05) / 0.44 t (05b) | 0.594 t (0.44 is the CO2 share of CaCO3, not of Ca(OH)2) | doc 05 HOLDS, doc 05b WRONG |
| CO2 storage | Mineral storage locks CO2 away (net storage) | permanent storage | making the lime releases 189 t to lock up 80 t -> net +110 t/yr (range +47 to +239); MgO from magnesite: process CO2 alone equals the CO2 stored | FAILS with freshly made lime/MgO (works only with alkaline WASTES, e.g. steel slag, concrete fines) |
| CO2 storage | Microcapsules made by bubbling CO2 into Ca(OH)2 slurry | - | this step converts the capsules to CaCO3 in the factory, so they arrive already full | DESIGN ERROR |
| CO2 storage | "On-demand extraction" by calcining at 900-1000 C | closed loop | releases the stored CO2 again and needs kiln heat: this is utilisation, not storage | NOT STORAGE |
| CO2 storage | Foam panel (0.2 m3) holds 40 kg CO2 | 40 kg (200 kg/m3) | best amine sorbents (pure CO2) hold 0.10-0.265 kg/kg -> panel must weigh 151-400 kg (755-2000 kg/m3, not a foam); a real foam panel holds 3.6 kg (9 % of claim) | FAILS (about 10x) |
| CO2 storage | Microcapsule density 250 kg CO2/m3 | 250 kg/m3 | CaCO3 is 44 % CO2 by mass; a packed capsule bed (solid fraction 0.35-0.55) holds 417-655 kg CO2/m3 when fully carbonated | HOLDS (250 is achievable) |
| Graphene control | Each sensor node is powered by ~94 cm2 of thin-film PV | 94 cm2 per 0.1 W node | north wall, worst month: 406 cm2; south: 197 cm2 (range over cases 91-592 cm2); plus ~1.4 Wh night storage per node | HOLDS (north walls need ~4x the claimed PV, still <= 6 % of the wall patch) |
| Graphene control | Whole layer is self-powered | self-sustained | sensor network 44 MWh/yr; edge AI computers (Jetson Nano 5-10 W, not in doc 00 budget) ~9-18 MWh/yr for 200 units; actuators/electrochromic film not budgeted | PARTLY (sensors yes; computers, actuators not counted; doc 06 itself says "at a small prototype scale") |
| Graphene control | GO/MXene sensors last on a facade | 15-25 yr facade | Ti3C2Tx MXene oxidises to TiO2 in humid air; conductivity drops over weeks-months, faster under UV (npj 2D Mater. 2019; Gogotsi group 2024) | UNPROVEN (needs encapsulation + field test; commercial NDIR CO2 sensors are the proven option) |
| Fog | Fog yield per 2 m2 panel | 2.4-2.8 L/h | doc formula uses mesh efficiency 0.80; measured meshes are ~0.05-0.25 -> 0.04-0.72 L/h at 2 m/s | FAILS (3-78x too high per fog hour) |
| Fog | Harvested water cuts HVAC cooling energy 15-20 % via evaporative loops | 15-20 % | needs 44,928-59,905 m3 of water per year for the reference tower (Day 2 cooling electricity x COP / latent heat); dew gives ~7 m3/yr (Finding 01) | FAILS (~6,418-8,558x more water than dew gives) |
| Fog | 100-150 kg CO2 per m2 facade per year | 100-150 kg/m2 | even the FULL modelled SkynovaX stack saves 19-35 kg/m2 (Day 2 Part B) | FAILS (3-8x) |
| Fog | Fog adds ~63 h/yr on top of dew to reach 500 L/m2/yr | 500-2000 L/m2/yr | Bahrain airport, 14 well-covered years (2012-2025): 8 fog hours/yr (range 0-27), 3.2 fog days/yr; Bahrain government records 0-6 fog days/yr (2018-2025); median wind in fog 1.5 m/s -> 0.64 L/m2/yr likely (0.134-2.68); even with the doc's own mesh numbers: 10 L/m2/yr. Real dew adds only 0.1-5.7 L/m2/yr (Finding 01) | FAILS (best case 2.7 L/m2/yr vs 500) |
| Fog | Peak-day target 35 L/m2/day on a full fog day | 35 L/m2/day | longest fog spell 2011-2025: 16 h in a row, never a full day (max 27 fog hours in a whole year); best realistic rate 0.36 L/m2 per fog hour | FAILS (no full fog days occur) |

Reference: the SkynovaX tower's own electricity emits 125,286 t CO2/yr (Day 2 Part A, new tower, doc 00 grid factor); the full modelled SkynovaX stack avoids 1,854-3,532 t/yr (Day 2 Part B).

## Carbon capture (whole tower, 50,000 tiles)

| case | capacity_mmol_g | cycles_per_day | capture_t_per_yr | capture_kg_per_m2_facade | share_of_tower_emissions_pct | regen_heat_GJ_per_t | x_times_commercial_DAC | regen_heat_MWh_per_yr | emissions_if_heat_from_grid_t | net_removal_if_heat_from_grid_t | sorbent_t | embodied_sorbent_t | embodied_per_yr_t | net_removal_if_free_solar_heat_t | years_to_repay_sorbent | cassette_life_yr | solar_collector_m2_per_tile | collector_share_of_tile_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bad | 0.03 | 1 | 13.3 | 0.133 | 0.011 | 303 | 43.3 | 1,115 | 1,006 | -1,552 | 27.5 | 1,678 | 559 | -546 | 127 | 3 | 0.091 | 4.56 |
| likely | 0.09 | 2 | 79.5 | 0.795 | 0.063 | 75.7 | 10.8 | 1,673 | 1,509 | -1,516 | 27.5 | 432 | 86.3 | -6.83 | 5.43 | 5 | 0.098 | 4.88 |
| good | 0.5 | 6 | 1,325 | 13.3 | 1.06 | 9.09 | 1.3 | 3,346 | 3,019 | -1,707 | 27.5 | 94 | 13.4 | 1,312 | 0.071 | 7 | 0.137 | 6.83 |

## CO2 storage: lime route (per year, storing the likely capture)

| case | CO2_to_store_t | conversion | CaOH2_needed_t | CO2_released_making_lime_process_t | CO2_released_kiln_fuel_t | net_CO2_lime_route_t | MgO_needed_t | CO2_released_making_MgO_process_only_t | net_CO2_MgO_route_process_only_t | CaCO3_formed_t_per_yr | solid_added_over_life_t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bad | 79.5 | 0.5 | 268 | 159 | 159 | 239 | 146 | 159 | 79.5 | 181 | 15,735 |
| likely | 79.5 | 0.7 | 191 | 114 | 75.7 | 110 | 104 | 114 | 34.1 | 181 | 11,910 |
| good | 79.5 | 0.9 | 149 | 88.4 | 37.9 | 46.7 | 80.9 | 88.4 | 8.8 | 181 | 9,785 |

## CO2 storage: amine foam panels

| case | amine_capacity_kg_per_kg | sorbent_needed_per_panel_kg | panel_density_needed_kg_m3 | foam_density_kg_m3 | CO2_a_foam_panel_can_hold_kg | share_of_claim_pct |
|---|---|---|---|---|---|---|
| bad | 0.1 | 400 | 2,000 | 50 | 1 | 2.5 |
| likely | 0.18 | 222 | 1,111 | 100 | 3.6 | 9 |
| good | 0.26 | 151 | 755 | 200 | 10.6 | 26.5 |

## Sun on the walls (Bahrain TMYx, isotropic sky)

| facade | annual_mean_kWh_m2_day | worst_month_kWh_m2_day | worst_month |
|---|---|---|---|
| S | 3.35 | 1.74 | 6 |
| E | 2.75 | 1.93 | 12 |
| W | 3.22 | 2.19 | 12 |
| N | 1.42 | 0.845 | 12 |
| all four (area-weighted) | 2.68 | 2.42 | 12 |

Check vs pvlib (difference in yearly total, %): pvlib not installed (check skipped)

## Graphene control: PV per sensor node (worst month)

| case | facade | worst_month_sun_Wh_m2_day | PV_needed_per_node_cm2 | share_of_node_patch_pct | night_storage_Wh |
|---|---|---|---|---|---|
| bad | S | 1741 | 287 | 2.9 | 1.4 |
| bad | E | 1925 | 260 | 2.6 | 1.4 |
| bad | W | 2187 | 229 | 2.3 | 1.4 |
| bad | N | 845 | 592 | 5.9 | 1.4 |
| likely | S | 1741 | 197 | 1 | 1.4 |
| likely | E | 1925 | 178 | 0.9 | 1.4 |
| likely | W | 2187 | 157 | 0.8 | 1.4 |
| likely | N | 845 | 406 | 2 | 1.4 |
| good | S | 1741 | 115 | 0.4 | 1.4 |
| good | E | 1925 | 104 | 0.3 | 1.4 |
| good | W | 2187 | 91.4 | 0.3 | 1.4 |
| good | N | 845 | 237 | 0.8 | 1.4 |

## Fog at Bahrain International Airport (METAR, Iowa Environmental Mesonet archive)

| year | hours_with_reports | coverage_pct | fog_hours | fog_hours_broad | fog_days | low_vis_dust_hours | median_wind_in_fog_m_s | yield_bad_L_m2 | yield_likely_L_m2 | yield_good_L_m2 | yield_doc_assumptions_L_m2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2011 | 4252 | 48.5 | 2 | 2 | 1 | 2 | 1.41 | 0.03 | 0.12 | 0.51 | 2.3 |
| 2012 | 8768 | 99.8 | 1 | 1 | 1 | 29 | 4.12 | 0.04 | 0.18 | 0.74 | 1.15 |
| 2013 | 8741 | 99.8 | 16 | 16 | 7 | 5 | 1.29 | 0.23 | 1.11 | 4.63 | 18.4 |
| 2014 | 8739 | 99.8 | 4 | 4 | 3 | 12 | 1.03 | 0.07 | 0.33 | 1.39 | 4.61 |
| 2015 | 8748 | 99.9 | 5 | 6 | 4 | 12 | 2.57 | 0.14 | 0.67 | 2.78 | 5.76 |
| 2016 | 8758 | 99.7 | 27 | 30 | 8 | 18 | 1.54 | 0.4 | 1.92 | 8.01 | 31.1 |
| 2017 | 8727 | 99.6 | 23 | 25 | 4 | 4 | 1.54 | 0.42 | 2.02 | 8.41 | 26.5 |
| 2018 | 8757 | 100 | 20 | 21 | 4 | 10 | 1.41 | 0.24 | 1.16 | 4.81 | 23 |
| 2019 | 8751 | 99.9 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| 2020 | 8778 | 99.9 | 4 | 4 | 2 | 1 | 1.03 | 0.04 | 0.21 | 0.88 | 4.61 |
| 2021 | 8757 | 100 | 3 | 3 | 3 | 9 | 3.34 | 0.07 | 0.32 | 1.34 | 3.46 |
| 2022 | 8760 | 100 | 2 | 2 | 1 | 18 | 2.44 | 0.04 | 0.21 | 0.88 | 2.3 |
| 2023 | 8757 | 100 | 5 | 5 | 3 | 0 | 2.06 | 0.1 | 0.49 | 2.04 | 5.76 |
| 2024 | 8776 | 99.9 | 3 | 3 | 3 | 1 | 1.03 | 0.03 | 0.13 | 0.56 | 3.46 |
| 2025 | 8756 | 100 | 3 | 3 | 2 | 7 | 1.54 | 0.06 | 0.27 | 1.11 | 3.46 |

Fog hour = an hour with a fog code reported at the airport (FG, BCFG, MIFG, PRFG; not VCFG). "fog_hours_broad" also counts
visibility < 1 km with humidity >= 90 % and no dust/haze code. Most low-visibility hours in Bahrain are DUST, not fog
("low_vis_dust_hours"). Averages use only years with >= 80 % of hours reported.

Wind during fog hours (m/s): {'count': 118.0, 'mean': 1.79, 'std': 1.27, 'min': 0.0, '25%': 1.03, '50%': 1.54, '75%': 2.06, 'max': 6.69}

Cross-check with the Kingdom of Bahrain Open Data Portal (fog days by month, summed per year):

| year | gov_fog_days | metar_fog_days | fog_hours | coverage_pct |
|---|---|---|---|---|
| 2018 | 3 | 4 | 20 | 100 |
| 2019 | 0 | 0 | 0 | 99.9 |
| 2020 | 2 | 2 | 4 | 99.9 |
| 2021 | 4 | 3 | 3 | 100 |
| 2022 | 2 | 1 | 2 | 100 |
| 2023 | 6 | 3 | 5 | 100 |
| 2024 | 6 | 3 | 3 | 99.9 |
| 2025 | 2 | 2 | 3 | 100 |

## Limits

- No SkynovaX tile, panel or sensor has been measured; everything here is calculation from published data.
- Sorbent working capacity, MOF share and MOF carbon footprint are uncertain (shown as bad/likely/good).
- Embodied carbon counts only the sorbent (not housings, fans, valves, vacuum pumps, heaters, piping): a lower bound.
- Lime route: IPCC process factors; kiln fuel from the IPCC statement that process CO2 is ~60 % of the total.
- Fog: LWC and wind at height on a tower are not measured; airport wind used.
