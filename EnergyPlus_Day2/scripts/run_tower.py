"""
Run one tower case: build -> ExpandObjects -> scripted fixes -> sizing pass -> humid coil fix -> annual run.
Same fixes as Day 1 (see EnergyPlus_Day1/scripts/run_model.py), generalised to several air systems.
"""
import os, sys, shutil, subprocess, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'EnergyPlus_Day1', 'scripts'))
import idf_tools as t
import read_results as rr
import build_tower_model as btm
from config import EPLUS_DIR, EPW, RUNS
from run_model import (EXE, EXPAND, IDD, CHILLER_DATASET, CHILLER_REF, CHILLER_DESIGN_OAT,
                       _set_field, _capft_at, _dd_state, check_version)

def patch_expanded(txt, p):
    ds = t.split_objects(open(CHILLER_DATASET).read())
    curves = {o.split(',')[1].strip().rstrip(';'): o for cls, o in ds
              if cls.startswith('curve:') and o.split(',')[1].strip().startswith(CHILLER_REF)}
    sf = 1.0 / _capft_at(curves[CHILLER_REF + ' CAPFT'], 6.67, CHILLER_DESIGN_OAT)
    fixed = read_fixed_sizes(p['hard_size_from']) if p.get('hard_size_from') else None
    out = []
    for cls, o in t.split_objects(txt):
        if fixed and cls == 'sizing:zone':           # retrofit: keep the OLD building's zone design air flows
            zn = o.split(',')[1].strip().upper()
            o = _set_field(_set_field(o, 13, 'Flow/Zone'), 14, f'{fixed["zone_flow"][zn]:.5f}')
        if fixed and cls == 'chiller:electric:eir':  # ... and the OLD chiller capacity
            o = _set_field(o, 2, f'{fixed["chiller_W"]:.1f}')
        if cls == 'sizing:system':
            o = _set_field(o, 2, 'Total')
        if cls == 'availabilitymanager:nightcycle' and p.get('outage'):
            o = _set_field(o, 2, 'Grid_Avail')   # power cut: night-cycle manager must not restart the fans
        if cls == 'sizing:zone':
            f = o.rstrip(';').split(','); f += [''] * (29 - len(f))
            f[24], f[25], f[28] = 'No', 'NeutralSupplyAir', 'Sensible And Latent Load'
            o = ','.join(f) + ';'
        if cls == 'chiller:electric:eir' and p['chiller_cond'] == 'AirCooled':
            for idx, v in [(8, CHILLER_REF + ' CAPFT'), (9, CHILLER_REF + ' EIRFT'), (10, CHILLER_REF + ' EIRFPLR'),
                           (5, '35'), (20, '0'), (27, f'{sf:.4f}')]:
                o = _set_field(o, idx, v)
        out.append(o)
    if p['chiller_cond'] == 'AirCooled':
        cv = list(curves.values())
        if p.get('chiller_curve_max_oat'):
            # Day 4 sensitivity: let the catalogue curves continue (same equation) above 46.11 C outdoor air instead of
            # holding capacity and efficiency at their 46.11 C values; output limits widened so the extension is not cut off
            ext = []
            for o in cv:
                nm = o.split(',')[1].strip()
                if nm.endswith('CAPFT') or nm.endswith('EIRFT'):
                    o = _set_field(o, 11, f'{float(p["chiller_curve_max_oat"]):.2f}')
                    o = _set_field(o, 12, '0.30') if nm.endswith('CAPFT') else _set_field(o, 13, '3.0')
                ext.append(o)
            cv = ext
        out += cv
    return '\n\n'.join(out) + '\n', sf

def read_fixed_sizes(run_dir):
    """Retrofit sizing from a finished baseline run's eio: per-zone cooling design air flow BEFORE the sizing factor
    (EnergyPlus applies the zone sizing factor again to Flow/Zone input) and per single zone (eio values include the
    zone multiplier), plus the chiller reference capacity."""
    zone_flow, mult, chiller = {}, {}, None
    lines = [[x.strip() for x in l.split(',')] for l in open(os.path.join(run_dir, 'out', 'eplusout.eio'))]
    head = next(f for f in lines if f[0] == '! <Zone Information>')
    i_mult = head.index('Zone Multiplier')
    for f in lines:
        if f[0] == 'Zone Information':
            mult[f[1].upper()] = float(f[i_mult])
    for f in lines:
        if f[0] == 'Zone Sizing Information' and 'Cooling' in f[2]:
            z = f[1].upper()
            zone_flow[z] = max(zone_flow.get(z, 0.0), float(f[5]) / mult.get(z, 1.0))
        if f[0] == 'Component Sizing Information' and f[1] == 'Chiller:Electric:EIR' and f[3].startswith('Design Size Reference Capacity'):
            chiller = float(f[4])
    assert zone_flow and chiller, f'no sizing data in {run_dir}'
    return dict(zone_flow=zone_flow, chiller_W=chiller)

def humid_coil_patch(final_txt, sizing_tbl):
    """Each cooling coil: design inlet = mix of its own design return air and 0.4% WB design-day outdoor air."""
    T = rr.tables(sizing_tbl)
    rows = rr.get(T, 'Coil Sizing Details', 'Coils'); h = rows[0]
    _, w_wet = _dd_state(final_txt, 'Clg .4% Condns WB=>MDB')
    db_wet, _ = _dd_state(final_txt, 'Clg .4% Condns WB=>MDB')
    info = {}
    for r in rows[1:]:
        if r[h.index('Coil Type')] != 'Coil:Cooling:Water':
            continue
        try:   # only central air-loop coils have these values; zone fan-coil coils are left to EnergyPlus sizing
            f = float(r[h.index('Outdoor Air Flow Percentage at Ideal Loads Peak [%]')]) / 100
            Tr = float(r[h.index('System Return Air Drybulb at Ideal Loads Peak [C]')])
            wr = float(r[h.index('System Return Air Humidity Ratio at Ideal Loads Peak [kgWater/kgDryAir]')])
        except ValueError:
            continue
        info[r[0].upper()] = dict(oa_fraction=f, T_mix=(1-f)*Tr + f*db_wet, w_mix=(1-f)*wr + f*w_wet)
    out = []
    for cls, o in t.split_objects(final_txt):
        if cls == 'coil:cooling:water' and o.split(',')[1].strip().upper() in info:
            nm = o.split(',')[1].strip().upper()
            o = _set_field(o, 6, f'{info[nm]["T_mix"]:.2f}')
            o = _set_field(o, 8, f'{info[nm]["w_mix"]:.5f}')
        out.append(o)
    return '\n\n'.join(out) + '\n', info

def run(name, keep_hourly=True, **over):
    check_version()
    txt, p = btm.build(**over)
    epw = p.get('epw') or EPW          # Day 4: other cities / future climates; default = Bahrain TMYx (Days 1-3)
    d = os.path.join(RUNS, name)
    if os.path.exists(d): shutil.rmtree(d)
    os.makedirs(d)
    open(os.path.join(d, 'in.idf'), 'w').write(txt)
    shutil.copy(IDD, os.path.join(d, 'Energy+.idd'))
    subprocess.run([EXPAND], cwd=d, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    final, sf = patch_expanded(open(os.path.join(d, 'expanded.idf')).read(), p)
    os.remove(os.path.join(d, 'Energy+.idd'))
    sz = '\n\n'.join(_set_field(o, 5, 'No') if c == 'simulationcontrol' else o for c, o in t.split_objects(final)) + '\n'
    open(os.path.join(d, 'sizing_pass.idf'), 'w').write(sz)
    r = subprocess.run([EXE, '-w', epw, '-d', os.path.join(d, 'sizing'), os.path.join(d, 'sizing_pass.idf')], capture_output=True, text=True)
    if r.returncode != 0: raise RuntimeError(f'sizing failed {name}: see {d}/sizing/eplusout.err')
    final, coil = humid_coil_patch(final, os.path.join(d, 'sizing', 'eplustbl.htm'))
    open(os.path.join(d, 'model_final.idf'), 'w').write(final)
    r = subprocess.run([EXE, '-r', '-w', epw, '-d', os.path.join(d, 'out'), os.path.join(d, 'model_final.idf')], capture_output=True, text=True)
    if r.returncode != 0: raise RuntimeError(f'EnergyPlus failed {name}: see {d}/out/eplusout.err')
    s, T = rr.summary_full(os.path.join(d, 'out', 'eplustbl.htm'))
    s['facade_m2'] = 2 * (p['Lx'] + p['Ly']) * p['floor_height'] * p['floors']
    s['roof_m2'] = p['Lx'] * p['Ly']
    s['weather_file'] = os.path.basename(epw)
    s['chiller_sizing_factor'] = sf; s['coil_design'] = coil; s['params'] = p
    json.dump(s, open(os.path.join(d, 'summary.json'), 'w'), indent=1, default=str)
    return s, d

if __name__ == '__main__':
    tower = sys.argv[1] if len(sys.argv) > 1 else 'skynovax'
    era = sys.argv[2] if len(sys.argv) > 2 else 'new'
    s, d = run(f'tower_{tower}_{era}', **btm.variant(tower, era))
    for k, v in s.items():
        if k not in ('params', 'coil_design'): print(k, v if not isinstance(v, float) else round(v, 2))
