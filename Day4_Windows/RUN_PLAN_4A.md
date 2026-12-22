# Day 4A main run - plan for approval (written 11 Dec 2026, before any main-run result exists)

Product data: `inputs/window_products.csv` (every value with its data-sheet source).

## Building used for the window products
An EXISTING office tower (Days 2-3 "existing" settings: older insulation, lights and plugs, leakier facade,
22.5 C setpoint, older chiller, no daylight dimming) with **double tinted glass** (3M data sheet base:
SHGC 0.51, VT 0.47, U 2.67 W/m2K). Window films are sold for existing buildings, so this is the real market.
The AC is the one the building already has: every film / new-glass run keeps the base run's air flows and chiller
(retrofit sizing, Day 3 method). Daylight sensors record light and glare but do not dim the lights.

## Runs
| Part | What | Runs |
|---|---|---|
| a | Climate stress test: SkynovaX + slender glass tower x 6 cities x 10 climates (TMYx, FWG present-day, 4 scenarios x 2050s/2080s), base glass vs base + **3M Prestige 70 Exterior** (chosen in advance: best light-to-heat ratio on tinted glass, LSG 1.31). AC sized for today. | 240 |
| b | Real products, today's weather, 2 towers x 6 cities: double tinted glass + 8 films, 2 new-glass units, double CLEAR glass + the same 8 films (clear glass in all 6 cities: Pratham's decision) | 240 (24 shared with a) |
| c | Power cut on the hottest workday (8 h, as Day 2), SkynovaX tower, 6 cities x (today, 2080s SSP2-4.5, 2080s SSP5-8.5), with / without film, each with default AND 10x room-moisture buffering | 72 (short) |
| d | Chiller check above 46.1 C: chiller curves extended to 55 C, Kuwait, Riyadh, Doha x 2 towers x (today, 2080s SSP2-4.5, SSP5-8.5), with / without film | 36 |
| | **Total** | **564 (about 2 h on 12 cores)** |

## Decided in advance (pre-registered)
- Main result = saving in % of the building's electricity, with its range across cities and climates.
- Future results reported raw and rebased (see results/weather_summary.md); climate effect = FWG future - FWG present-day.
- Daylight: DA300 and glare at 1.5 m AND 3 m from the window; a product that drops DA300 at 3 m below 50 % is flagged "too dark".
- Unmet cooling hours > 300 in any run are flagged (today-sized AC in the future is allowed to fail - that is a result).
- Kuwait/Riyadh/Doha hours above 46.1 C: results reported as a range (clamped curves = optimistic, extended curves = closer to real).

## Decisions (11 Dec 2026, Pratham)
1. Base building: existing tower with double tinted glass; clear glass tested in ALL 6 cities ("make it global").
2. Stress-test film: 3M Prestige 70 Exterior - approved.
3. Chiller curves extended to 55 C as a sensitivity (part d) - approved.

## Found while testing the script (before the main run)
- Daylight sensors without dimming: both sensors control 0 % of the lights. Check: electricity identical to the same
  building with no daylight objects at all (191,777,925 kWh both).
- Glare: with no blinds, hours with the sun in view give a glare index of about 35-41 whatever the glass (even 9 %
  light transmission), so "% of hours above 22" hardly changes with films. The median glare index is reported too.
- Power cut: the heat index formula is far outside its valid range at these conditions; indoor WET-BULB (Stull 2011)
  is reported instead and compared with the measured human limit of about 31 C (Vecellio et al. 2022, J Appl Physiol).
  Indoor humidity during a cut depends strongly on moisture buffering (Bahrain test: max wet-bulb 35.4 C at x1 vs
  27.6 C at x10), so both are run and the operative temperature stays the main result (as Day 2).
