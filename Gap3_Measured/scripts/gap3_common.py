"""
Gap 3 - shared parts. The model, run engine and window products are exactly those of Day 4A
(Day4_Windows/scripts/run_day4a_main.params); gap 3 changes only the plug-load density and, for route H, the
air-conditioning hours (build_tower_model.py switch 'hvac_always_on', default OFF). Plan: GAP3_PLAN.md (decisions 12 Dec 21:27).
"""
import os, sys, csv
HERE = os.path.dirname(os.path.abspath(__file__))
GAP3 = os.path.dirname(HERE)
SKY = os.path.dirname(GAP3)
sys.path.insert(0, os.path.join(SKY, 'Day4_Windows', 'scripts'))
import day4_common as c
import day4_runner as R
import run_day4a_main as M4

RES = os.path.join(GAP3, 'results'); os.makedirs(RES, exist_ok=True)
INPUTS = os.path.join(GAP3, 'inputs')
TOWERS = ('skynovax', 'slender_glass')
ROUTES = ('L', 'H')                          # L = more equipment only; H = AC 24/7 (+ equipment if needed)
BASE = 'dual_tint__none'
PRODUCTS = ('dual_tint__PR70X', 'dual_tint__PR40X', 'new_glass__SN4023')
HEADLINE_FILMS = ('dual_tint__PR70X', 'dual_tint__PR40X')


def par():
    P = {r['name']: r['value'] for r in csv.DictReader(open(os.path.join(INPUTS, 'gap3_parameters.csv')))}
    return dict(targets=(float(P['target_low']), float(P['target_high'])), tol=float(P['tolerance']),
                lo=float(P['plug_lo']), cap=float(P['plug_cap']), max_tries=int(P['max_tries']))


def params(tower, city, climate, pid, route, plugs):
    """Day 4A inputs for this tower / city / climate / window, then the two gap 3 changes."""
    p = M4.params(tower, city, climate, pid)
    p['plugs_W_m2'] = float(plugs)
    p['hvac_always_on'] = (route == 'H')
    return p


def eui(row):
    return float(row['elec_kWh_total']) / float(row['floor_m2'])


def short(pid):
    return pid.split('__')[1]
