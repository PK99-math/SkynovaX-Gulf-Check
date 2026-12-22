"""
Build -> expand HVAC templates -> apply scripted fixes -> run EnergyPlus -> read results.

Scripted fixes after ExpandObjects (all documented in inputs/inputs_and_sources.csv):
  1. Sizing:System 'Type of Load to Size On' = Total  (Bahrain is humid: the cooling coil must be
     sized for sensible + latent load, otherwise it is too small on humid summer days).
  2. Air-cooled chiller performance curves replaced by the EnergyPlus dataset curves for a
     Carrier 30XA400 air-cooled screw chiller (manufacturer catalogue data, valid up to 46.1 C
     outdoor air). The template's default curves are only valid up to 35 C, which Bahrain
     exceeds for much of the summer (EnergyPlus would silently clip them).
  3. Chiller sizing factor so that the chiller still meets the design load at 46.1 C ambient
     (Gulf design practice: air-cooled chillers are selected at 46 C or more).
  4. Zone sizing includes latent load ('Sensible And Latent Load'), so return-air humidity is realistic.
  5. Cooling coil design inlet air state = mixed air on the 0.4% WET-BULB design day (humid peak).
     EnergyPlus picks the coil design point at the sensible peak (the dry 41.7 C day), which
     under-sizes the coil by ~30% for Bahrain's humid summer (dew points ~30 C). Done in two passes:
     pass 1 = sizing only (gets design air flow + return humidity), pass 2 = annual run.

Usage (from the scripts folder):
  python run_model.py                 -> runs the baseline and prints the key numbers
"""
import os, sys, shutil, subprocess, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idf_tools as t
import build_floor_model as bfm
import read_results as rr
from config import EPLUS_DIR, EPW, ROOT, RUNS, EPLUS_VERSION

EXE = os.path.join(EPLUS_DIR, 'energyplus.exe' if os.name == 'nt' else 'energyplus')
EXPAND = os.path.join(EPLUS_DIR, 'ExpandObjects.exe' if os.name == 'nt' else 'ExpandObjects')
IDD = os.path.join(EPLUS_DIR, 'Energy+.idd')
CHILLER_DATASET = os.path.join(EPLUS_DIR, 'DataSets', 'AirCooledChiller.idf')
CHILLER_REF = 'ElectricEIRChiller Carrier 30XA400 1348kW/3COP'
CHILLER_DESIGN_OAT = 46.11   # C, upper limit of the catalogue curves = selection ambient

def _set_field(obj, idx, value):
    f = obj.rstrip(';').split(',')
    f[idx] = str(value)
    return ','.join(f) + ';'

def _capft_at(curve_obj, t1, t2):
    c = [float(x) for x in curve_obj.rstrip(';').split(',')[2:8]]
    return c[0] + c[1]*t1 + c[2]*t1**2 + c[3]*t2 + c[4]*t2**2 + c[5]*t1*t2

def patch_expanded(txt, p):
    objs = t.split_objects(txt)
    ds = t.split_objects(open(CHILLER_DATASET).read())
    curves = {}
    for cls, o in ds:
        if cls.startswith('curve:') and o.split(',')[1].strip().rstrip(';').startswith(CHILLER_REF):
            curves[o.split(',')[1].strip().rstrip(';')] = (cls, o)
    capft = curves[CHILLER_REF + ' CAPFT'][1]
    sizing_factor = 1.0 / _capft_at(capft, 6.67, CHILLER_DESIGN_OAT)
    out = []
    for cls, o in objs:
        if cls == 'sizing:system':
            o = _set_field(o, 2, 'Total')
        if cls == 'sizing:zone':
            f = o.rstrip(';').split(',')
            f += [''] * (29 - len(f))
            f[24], f[25], f[28] = 'No', 'NeutralSupplyAir', 'Sensible And Latent Load'
            o = ','.join(f) + ';'
        if cls == 'chiller:electric:eir' and p['chiller_cond'] == 'AirCooled':
            o = _set_field(o, 8, CHILLER_REF + ' CAPFT')
            o = _set_field(o, 9, CHILLER_REF + ' EIRFT')
            o = _set_field(o, 10, CHILLER_REF + ' EIRFPLR')
            o = _set_field(o, 5, '35')          # reference entering condenser (outdoor) air temp
            o = _set_field(o, 20, '0')          # condenser fan power ratio: 0, AHRI COP already includes fans
            assert len(o.rstrip(';').split(',')) == 28, o
            o = _set_field(o, 27, f'{sizing_factor:.4f}')   # Sizing Factor field
        out.append(o)
    if p['chiller_cond'] == 'AirCooled':
        out += [o for _, (cls, o) in curves.items()]
    return '\n\n'.join(out) + '\n', sizing_factor

def _pws(T):
    return 610.94 * math.exp(17.625 * T / (T + 243.04))          # Pa (Magnus, Alduchov-Eskridge)

def _w_from_wb(db, wb, P):
    ws = 0.621945 * _pws(wb) / (P - _pws(wb))
    return ((2501 - 2.326 * wb) * ws - 1.006 * (db - wb)) / (2501 + 1.86 * db - 4.186 * wb)   # ASHRAE HoF Ch.1 eq.35

def _dd_state(txt, name_part):
    for cls, o in t.split_objects(txt):
        if cls == 'sizingperiod:designday' and name_part.lower() in o.lower():
            f = [x.strip() for x in o.rstrip(';').split(',')]
            assert f[9].lower() == "wetbulb", f; db, wb, P = float(f[5]), float(f[10]), float(f[15])
            return db, _w_from_wb(db, wb, P)
    raise KeyError(name_part)

def humid_coil_patch(final_txt, sizing_tbl, p):
    """Return text with the cooling coil design inlet state set to the humid (0.4% WB) design-day mix."""
    T = rr.tables(sizing_tbl)
    row = rr.get(T, 'Component Sizing Summary', 'Coil:Cooling:Water')
    hdr = row[0]; r = row[1]
    w_in = float(r[hdr.index('Design Size Design Inlet Air Humidity Ratio [kgWater/kgDryAir]')])
    v_air = float(r[hdr.index('Design Size Design Air Flow Rate [m3/s]')])
    v_oa = p['oa_m3s_per_m2'] * p['side'] ** 2
    f = v_oa / v_air
    db_dry, w_dry = _dd_state(final_txt, 'Clg .4% Condns DB=>MWB')
    db_wet, w_wet = _dd_state(final_txt, 'Clg .4% Condns WB=>MDB')
    w_ret = (w_in - f * w_dry) / (1 - f)
    T_mix = (1 - f) * 24.0 + f * db_wet
    w_mix = (1 - f) * w_ret + f * w_wet
    out = []
    for cls, o in t.split_objects(final_txt):
        if cls == 'coil:cooling:water':
            o = _set_field(o, 6, f'{T_mix:.2f}')
            o = _set_field(o, 8, f'{w_mix:.5f}')
        out.append(o)
    return '\n\n'.join(out) + '\n', dict(oa_fraction=f, w_return=w_ret, T_mix=T_mix, w_mix=w_mix)

def check_version():
    out = subprocess.run([EXE, '--version'], capture_output=True, text=True).stdout
    if EPLUS_VERSION not in out:
        raise SystemExit(f'Wrong EnergyPlus version: {out.strip()} (need {EPLUS_VERSION}). See README_Day1.md')

def run(name, **over):
    """Run one case. Returns (summary dict, output dir)."""
    check_version()
    txt, p = bfm.build(**over)
    d = os.path.join(RUNS, name)
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(d)
    open(os.path.join(d, 'in.idf'), 'w').write(txt)
    shutil.copy(IDD, os.path.join(d, 'Energy+.idd'))
    subprocess.run([EXPAND], cwd=d, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    exp = os.path.join(d, 'expanded.idf')
    src = open(exp).read() if os.path.exists(exp) else txt
    final, sf = patch_expanded(src, p) if p['hvac'] == 'VAV' else (src, None)
    os.remove(os.path.join(d, 'Energy+.idd'))
    coil_info = None
    if p['hvac'] == 'VAV':
        # pass 1: sizing only
        sz = '\n\n'.join(_set_field(o, 5, 'No') if c == 'simulationcontrol' else o
                           for c, o in t.split_objects(final)) + '\n'
        assert sz != final
        open(os.path.join(d, 'sizing_pass.idf'), 'w').write(sz)
        subprocess.run([EXE, '-w', EPW, '-d', os.path.join(d, 'sizing'), os.path.join(d, 'sizing_pass.idf')],
                       capture_output=True, text=True, check=True)
        final, coil_info = humid_coil_patch(final, os.path.join(d, 'sizing', 'eplustbl.htm'), p)
    open(os.path.join(d, 'model_final.idf'), 'w').write(final)
    r = subprocess.run([EXE, '-r', '-w', EPW, '-d', os.path.join(d, 'out'), os.path.join(d, 'model_final.idf')],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'EnergyPlus failed for {name}; see {d}/out/eplusout.err')
    s, _ = rr.summary_full(os.path.join(d, 'out', 'eplustbl.htm'))
    s['chiller_sizing_factor'] = sf
    s['coil_design'] = coil_info
    s['params'] = {k: v for k, v in p.items()}
    json.dump(s, open(os.path.join(d, 'summary.json'), 'w'), indent=1)
    return s, d

if __name__ == '__main__':
    s, d = run('baseline')
    for k, v in s.items():
        if k != 'params':
            print(k, v if not isinstance(v, float) else round(v, 2))
