"""
Bahrain grid emission factor from Bahrain's OWN official data (Day 4A, criticism R8).

Input: Figure 24 of Bahrain's First Biennial Transparency Report to the UNFCCC (submitted 30 Nov 2025),
"Energy intensity of main electricity production in Bahrain", million Nm3 of natural gas per GWh produced, 2012-2022.
Values read by eye from the chart by Pratham (screenshot, 11 Dec 2026): inputs/btr1_figure24_gas_per_GWh.csv
(reading uncertainty about +-0.002).

Conversion:  kg CO2 per kWh = (Nm3 gas per kWh) x (MJ per Nm3) x (g CO2 per MJ) / 1000
  - g CO2 per MJ: IPCC 2006 Guidelines Vol 2 Ch 1 Table 1.4, natural gas 56.1 (95 % range 54.3 - 58.3) SOURCE
  - MJ per Nm3 (net calorific value): ASSUMPTION 35.5 (33 - 38). IPCC default 48.0 MJ/kg (Table 1.2) x gas density
    0.69-0.79 kg/Nm3 for lean to typical pipeline gas; Bahrain's own gas value is not published in the report
    (Pratham searched the BTR1 PDF for 'calorific', 'NCV' and 'TJ/' on 11 Dec 2026: not found).
Notes: this is at the power plant (not per kWh delivered: transmission losses would add a few %), CO2 from burning
only (no upstream methane), and 'main electricity production' includes plants that also make desalinated water, so
part of the gas is really for water (makes the factor slightly HIGH for electricity alone).
Usage: python3 Day4_Windows/scripts/grid_factor_from_btr1.py
"""
import os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); DAY4 = os.path.dirname(HERE)
d = pd.read_csv(os.path.join(DAY4, 'inputs', 'btr1_figure24_gas_per_GWh.csv'))
EF = dict(low=54.3, likely=56.1, high=58.3)        # g CO2/MJ, IPCC 2006
NCV = dict(low=33.0, likely=35.5, high=38.0)       # MJ/Nm3, ASSUMPTION
gas = d.million_Nm3_gas_per_GWh                    # million Nm3/GWh = Nm3/kWh
d['heat_rate_MJ_per_kWh'] = gas * NCV['likely']
d['plant_efficiency_pct'] = 3.6 / d.heat_rate_MJ_per_kWh * 100   # sanity check: 3.6 MJ = 1 kWh
d['kgCO2_per_kWh_likely'] = gas * NCV['likely'] * EF['likely'] / 1000
d['kgCO2_per_kWh_low'] = (gas - d.read_uncertainty) * NCV['low'] * EF['low'] / 1000
d['kgCO2_per_kWh_high'] = (gas + d.read_uncertainty) * NCV['high'] * EF['high'] / 1000
out = os.path.join(DAY4, 'results', 'grid_factor_bahrain_from_btr1.csv')
d.round(4).to_csv(out, index=False)
print(d.round(3).to_string(index=False))
print('\nwritten:', os.path.relpath(out, os.path.dirname(DAY4)))
