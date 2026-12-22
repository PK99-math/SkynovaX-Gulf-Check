# Day 3 – Part 0: senior-engineer self-review (3 Dec 2026)

Results: `results/part0_summary.md` and `results/part0_claims_vs_evidence.csv`, made by `scripts/part0_layers.py`
from `inputs/part0_inputs_and_sources.csv` (every value has a source or is labelled ASSUMPTION; bad / likely / good for the claim).
All numbers below are in those files.

## Reproducibility and checks
- The script was run on Pratham's computer and on Claude's machine: all 10 result CSV files are byte-for-byte identical.
- Sun-on-wall code checked against the pvlib library (independent sun-position code): yearly totals differ by 0.01 %.
- Fog: two independent sources agree. The airport reports (METAR, 2011-2025) and the Kingdom of Bahrain Open Data Portal
  both give only a few fog days per year (portal: 0-6 per year, 2018-2025).
- Hand check of the main arithmetic: 0.09 mmol/g x 550 g x 44.01 g/mol x 2 cycles x 365 x 50,000 tiles = 79.5 t/yr;
  lime route 191 t Ca(OH)2 -> 114 t process CO2 + 76 t kiln-fuel CO2 to lock up 79.5 t.

## What is solid (verdict will not change with better inputs)
- Carbon capture is tiny next to the tower's own emissions: 0.06 % likely, about 1 % even with a sorbent five times better
  and three times more cycles.
- Mineral storage with freshly made lime or MgO emits more CO2 than it stores. This is stoichiometry plus IPCC factors.
- Foam panels cannot hold 40 kg CO2: even the best amine sorbents would need a panel denser than water.
- Fog is rare in Bahrain (about 8 fog hours per year, light winds), so fog harvesting cannot give hundreds of litres per m2.
  Even the document's own optimistic mesh numbers give only about 10 L/m2/yr.

## What is uncertain (shown as ranges)
- Sorbent working capacity (never measured for this tile), MOF share of the sorbent, and MOF carbon footprint.
  These decide whether the capture layer is slightly negative or slightly positive with free solar heat.
- Where the regeneration heat comes from. With grid electricity the tiles add about 19 times more CO2 than they capture.
- MXene/GO sensor lifetime outdoors: the literature shows oxidation in humid air; no field data for a facade.

## Where the documents are right
- The 79.5 t/yr arithmetic, the Ca(OH)2 stoichiometry in doc 05 (0.594 t/t), the 250 kg/m3 capsule density, and sensor
  power from small solar films (north walls need about 4x the claimed film area, still a few % of the wall).

## Not covered (limits)
- Costs, fire safety of amine foams, structural weight of stored carbonate (about 10,000-16,000 t over 50 years),
  embodied carbon of tile housings, fans, valves, vacuum pumps and heaters (so the capture net result is optimistic).
- Fog liquid water content and wind at 100+ m height on a tower are not measured; airport wind is used.
- Nothing here was measured on a real SkynovaX tile, panel or sensor.

## What this means for the design
- Carbon capture and CO2 storage do not make the tower climate-positive; the energy savings modelled on Day 2
  (1,854-3,532 t CO2/yr avoided by the full stack) are 23-44x larger than the 79.5 t/yr capture claim.
- Fog harvesting is not viable in Bahrain; any water layer should be judged on dew on roofs only (Finding 01).
- The sensing layer is feasible as a monitoring system with proven sensors (e.g. NDIR CO2), if its computers and
  actuators are given a real power budget.
