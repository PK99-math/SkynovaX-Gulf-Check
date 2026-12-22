"""
SkynovaX - Day 2: WHOLE-TOWER EnergyPlus model (and other tower types for comparison).

The tower is modelled as 3 floor groups, each with 4 perimeter zones + 1 core:
  G = ground floor (slab on ground)
  M = one typical middle floor, repeated (N-2) times with an EnergyPlus zone multiplier
  T = top floor (with the roof)
This "multiplier" method is the standard way to model tall buildings in EnergyPlus (it is what the
DOE/PNNL prototype tower models do). Each group has its own VAV air system; one chilled-water plant
serves the whole tower.

All inputs are in VARIANTS / BASE below. Sources: ../inputs/inputs_and_sources_day2.csv
"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'EnergyPlus_Day1', 'scripts'))
import idf_tools as t
from config import EPLUS_DIR, DDY

PROTOTYPE = os.path.join(EPLUS_DIR, 'ExampleFiles', 'ASHRAE901_OfficeLarge_STD2019_Denver.idf')
PROTOTYPE_APT = os.path.join(EPLUS_DIR, 'ExampleFiles', 'ASHRAE901_ApartmentHighRise_STD2019_Denver.idf')

def prototype_schedules_from(path, names):
    out, seen, want = [], set(), {n.lower() for n in names}
    for cls, o in t.split_objects(open(path).read()):
        if cls in ('schedule:compact', 'scheduletypelimits'):
            nm = o.split(',')[1].strip().rstrip(';')
            if nm.lower() in want and nm.lower() not in seen:
                seen.add(nm.lower()); out.append(o)
    assert want == seen, want - seen
    return out

# ---------------------------------------------------------------- base = new code-compliant (same as Day 1)
BASE = dict(
    Lx=142.857, Ly=142.857, floors=50, floor_height=3.5, perim_depth=4.572, north_axis=0.0,
    wwr=0.40, sill_height=0.9,
    wall_solar_abs=0.70, wall_thermal_emit=0.90, wall_insul_m=0.040,     # U ~0.545 (Bahrain EWA 2019: <=0.57)
    roof_insul_m=0.100, roof_solar_abs=0.45,     # U ~0.27 (EWA 2019: <=0.3); SR 0.55 = 90.1-2019 high-albedo roof CZ0
    win_U=2.84, win_SHGC=0.22, win_VT=0.35,
    m2_per_person=18.5787942465724, lights_W_m2=6.888902667, plugs_W_m2=8.0699,
    infil_m3s_per_m2_ext=0.00056896, infil_mult=1.0, oa_m3s_per_m2=0.000431773,
    daylighting=True, clg_setpoint_occ=24.0,
    elevator_W_per_m2=244443.956 / 46320.4,      # DOE/PNNL 90.1-2019 large office: elevator design power / floor area
    chiller_cond='AirCooled', chiller_type='ElectricReciprocatingChiller', chiller_COP=2.96,
    fan_eff=0.6084, fan_dp=1314.72, fan_motor_eff=0.936, sat_C=12.8, min_flow_frac=0.30,
    economizer='NoEconomizer', cool_sizing=1.15, heat_sizing=1.25,
    timestep=20, algorithm='ConductionTransferFunction', condfd_space_disc=3.0,   # 20/h for all Day 2 cases (PCM needs it)
    use='office',
    # ---- SkynovaX layers (Part B). None/1.0 = layer not installed ----
    coat_walls_abs=None, coat_walls_emit=0.95, coat_sides=('S', 'E', 'N', 'W'),
    coat_roof_abs=None, coat_roof_emit=0.95,
    win_SHGC_mult=1.0, win_VT_mult=1.0,
    pcm_position=None, pcm_thick=0.010, pcm_shift_C=0.0,      # 'outer' (outside insulation, doc 03 facade panel) or 'inner' (room side)
    pcm_outputs=False,
    humidity_cap_mult=1.0,   # zone-air moisture capacitance multiplier (1 = EnergyPlus default; Part C sensitivity uses 10)
    hard_size_from=None, # Day 3 retrofit: run folder of the baseline whose zone air flows + chiller size are kept
    outage=None,         # Part C power cut: dict(month=7, day=25, start_h=12, hours=8) -> AC, fans, lights, plugs, lifts off
    furniture_m2_per_m2=2.0,     # DOE/PNNL prototypes: InternalMass 'Std Wood 6inch' ~2.0 m2 per m2 floor (office)
    min_warmup=6, max_warmup=25, workweek='Bahrain',
    # ---- Day 4 (defaults reproduce Days 1-3 exactly) ----
    epw=None,            # weather file for the annual run (None = Bahrain TMYx, config.EPW)
    site=None,           # Site:Location from the city's weather file header: (name, lat, lon, time zone, elevation)
    ground_temps=None,   # 12 monthly ground temperatures (2 m depth, weather file header); None = Bahrain values
    daylight_outputs=False,   # hourly daylight illuminance + glare index at the middle-floor daylight sensors
    daylight_dimming=True,    # False = daylight sensors only (light and glare recorded, lights NOT dimmed): existing towers
    chiller_curve_max_oat=None,  # None = catalogue curve limit 46.11 C; e.g. 55 = curves extended (Day 4 sensitivity)
    hvac_always_on=False,     # Gap 3: True = office air-conditioning and fans run 24 h x 7 days at the occupied setpoints
                              # (no night / weekend shut-off or setback). False = DOE/PNNL prototype hours (Days 1-4B)
    vav_reheat='Electric',    # office VAV boxes: 'Electric' reheat (ASHRAE 90.1 App. G / PNNL prototype, Days 1-4A)
                              # or 'None' = cooling-only VAV boxes (Day 4A sensitivity, see DAY4A_REVIEW.md)
)

# typical EXISTING Gulf office tower (built before the 2019 Bahrain insulation update, older equipment)
EXISTING = dict(
    wall_insul_m=0.025,          # U ~0.74: Bahrain Thermal Insulation Order 8/1999 limit for walls (0.75)
    roof_insul_m=0.030,          # U ~0.54: 1999 limit for roofs (0.6)
    roof_solar_abs=0.70,         # no cool roof
    win_U=2.84, win_SHGC=0.40, win_VT=0.30,   # ASSUMPTION: tinted/reflective double glazing
    lights_W_m2=10.76, plugs_W_m2=10.76,      # DOE 2004 reference large office (1.0 W/ft2 each)
    infil_mult=2.0,              # ASSUMPTION: older, leakier facade
    clg_setpoint_occ=22.5,       # ASSUMPTION: Gulf over-cooling (Qatar field studies)
    daylighting=False,
    chiller_COP=2.80,            # ASHRAE 90.1-2004 air-cooled chiller minimum (EER 9.562)
)

# residential loads: DOE/PNNL ASHRAE 90.1-2019 High-rise Apartment prototype (typical apartment M S1)
RESIDENTIAL = dict(
    use='residential',
    m2_per_person=107.66 / 2.5,          # 2.5 people per 107.7 m2 apartment
    lights_W_m2=6.45834625 + 2.906255813, # hard-wired + plug-in lighting
    plugs_W_m2=6.67,
    oa_m3s_per_m2=0.000294083,
    corridor_lights_W_m2=5.295843925,
    elevator_W_per_m2=20370.0 / 7835.5,   # prototype: one 20.37 kW elevator for 7,836 m2
    furniture_m2_per_m2=176.4981 / 107.66,
    res_clg_C=24.4, res_htg_C=21.7,       # prototype apartment setpoints, constant 24/7
    fcu_fan_eff=0.5, fcu_fan_dp=318.0,    # 0.3 W/cfm (0.635 W per L/s): ASHRAE 90.1-2019 App. G fan power for zone units
    perim_depth=9.0,                      # ASSUMPTION: apartments 9 m deep around a central core
)

TOWERS = {
    # the SkynovaX tower from doc 00: 142.9 m square, 50 floors x 3.5 m, 100,000 m2 facade
    'skynovax':      dict(Lx=142.857, Ly=142.857, floors=50, wwr=0.40),
    # ASSUMPTION: typical slender Gulf office tower: 40 m x 40 m plate, 50 floors, glass curtain wall
    'slender_glass': dict(Lx=40.0, Ly=40.0, floors=50, wwr=0.60),
    # ASSUMPTION: typical Gulf residential tower: 36 m x 36 m, 40 floors x 3.2 m, 35% glass
    'residential':   dict(Lx=36.0, Ly=36.0, floors=40, floor_height=3.2, wwr=0.35, **RESIDENTIAL),
}

def variant(tower, era):
    p = dict(BASE); p.update(TOWERS[tower])
    if era == 'existing':
        ex = dict(EXISTING)
        if p['use'] == 'residential':   # keep residential loads/setpoints; older envelope, glass, leakage, chiller only
            for k in ('lights_W_m2', 'plugs_W_m2', 'clg_setpoint_occ', 'daylighting'):
                ex.pop(k)
        p.update(ex)
    if p['use'] == 'residential':
        p['daylighting'] = False      # no automatic dimming in apartments
    return p

# ---------------------------------------------------------------- helpers
def _pts(pts):
    return ',\n    '.join(f'{x:.4f},{y:.4f},{z:.4f}' for x, y, z in pts)

def surface(name, typ, cons, zone, bc, bc_obj, sun, wind, pts):
    return (f'BuildingSurface:Detailed,\n    {name},{typ},{cons},{zone},,{bc},{bc_obj},{sun},{wind},autocalculate,{len(pts)},\n'
            f'    {_pts(pts)};\n')

def window(name, host, pts):
    return (f'FenestrationSurface:Detailed,\n    {name},Window,Glazing,{host},,autocalculate,,1,4,\n    {_pts(pts)};\n')

def bahrain_week(sched_text):
    def fix(m):
        line = m.group(0)
        line = re.sub(r'\bWeekdays\b', 'Sunday Monday Tuesday Wednesday Thursday', line)
        line = re.sub(r'\bSunday Holidays\b', 'Friday Holidays', line)
        line = re.sub(r'\bSunday\b(?! Monday)', 'Friday', line)
        return line
    return re.sub(r'For:?[^,;]*', fix, sched_text)

def prototype_schedules(names, workweek, clg_sp):
    txt = open(PROTOTYPE).read()
    out, seen = [], set()
    want = {n.lower() for n in names}
    for cls, o in t.split_objects(txt):
        if cls in ('schedule:compact', 'scheduletypelimits'):
            nm = o.split(',')[1].strip().rstrip(';')
            if nm.lower() in want and nm.lower() not in seen:
                seen.add(nm.lower())
                if cls == 'schedule:compact' and workweek == 'Bahrain':
                    o = bahrain_week(o)
                if 'CLGSETP_SCH_YES_OPTIMUM' in o and clg_sp != 24.0:
                    o = re.sub(r'(Until:\s*\d+:\d+,\s*)24\.0\b', lambda m: m.group(1) + f'{clg_sp:.1f}', o)
                out.append(o)
    assert want == seen, want - seen
    return out

GROUPS = ['G', 'M', 'T']
HTG_SETPOINT_OCC = 21.0   # occupied heating setpoint of the DOE/PNNL 90.1-2019 large office (HTGSETP_SCH_YES_OPTIMUM)

def build(**p_in):
    p = dict(BASE); p.update(p_in)
    Lx, Ly, H, d, N = p['Lx'], p['Ly'], p['floor_height'], p['perim_depth'], p['floors']
    assert N >= 3 and min(Lx, Ly) > 2 * d + 1
    zfloor = {'G': 0.0, 'M': (N // 2) * H, 'T': (N - 1) * H}
    mult = {'G': 1, 'M': N - 2, 'T': 1}
    o = []
    o.append('Version,26.2;\n')
    o.append(f'Building,SkynovaX_Tower,{p["north_axis"]},City,0.04,0.4,FullInteriorAndExterior,{p["max_warmup"]},{p["min_warmup"]};\n')
    o.append(f'Timestep,{p["timestep"]};\n')
    o.append(f'HeatBalanceAlgorithm,{p["algorithm"]},200;\n')
    if p['algorithm'] == 'ConductionFiniteDifference':
        o.append(f'HeatBalanceSettings:ConductionFiniteDifference,FullyImplicitFirstOrder,{p["condfd_space_disc"]},1.0,0.002;\n')
    o.append('SurfaceConvectionAlgorithm:Inside,TARP;\nSurfaceConvectionAlgorithm:Outside,DOE-2;\n')
    o.append('GlobalGeometryRules,UpperLeftCorner,Counterclockwise,World;\n')
    o.append('SimulationControl,Yes,Yes,Yes,No,Yes,No,1;\n')
    rp = p.get('run_period', (1, 1, 12, 31))   # (start month, day, end month, day); full year unless testing
    import datetime as _dt
    dow = _dt.date(2017, rp[0], rp[1]).strftime('%A')   # 1 Jan 2017 was a Sunday, so the weekdays match the full-year runs
    o.append(f'RunPeriod,FullYear,{rp[0]},{rp[1]},,{rp[2]},{rp[3]},,{dow},No,No,No,Yes,Yes;\n')
    if p['site']:
        nm, lat, lon, tz, el = p['site']
        o.append(f'Site:Location,{nm},{lat},{lon},{tz},{el};\n')
    else:
        o.append('Site:Location,Bahrain.Intl.AP,26.2618,50.6433,3.0,1.8;\n')
    dd = ['Ann Htg 99.6% Condns DB', 'Ann Clg .4% Condns DB=>MWB', 'Ann Clg .4% Condns WB=>MDB'] + \
         [f'{m} .4% Condns DB=>MCWB' for m in ['January', 'February', 'March', 'April', 'May', 'June',
                                                'August', 'September', 'October', 'November', 'December']]
    o += t.ddy_design_days(open(p.get('ddy', DDY)).read(), dd)
    # ground under the slab: EPW 2 m-depth ground temperatures (Bahrain TMYx header), ASSUMPTION
    gt = p['ground_temps'] or (25.93, 23.40, 22.20, 22.15, 24.08, 26.86, 29.86, 32.43, 33.76, 33.51, 31.74, 29.02)
    assert len(gt) == 12
    o.append('Site:GroundTemperature:BuildingSurface,' + ','.join(f'{x:.2f}' for x in gt) + ';\n')

    a, e = p['wall_solar_abs'], p['wall_thermal_emit']
    ra = p['roof_solar_abs']
    o.append(f'Material,CementRender_20mm,MediumRough,0.020,0.72,1860,840,{e},{a},{a};\n')
    o.append('Material,HollowConcreteBlock_200mm,MediumRough,0.200,1.00,1100,840,0.9,0.7,0.7;\n')
    o.append(f'Material,XPS_Wall,Rough,{p["wall_insul_m"]},0.029,35,1400,0.9,0.7,0.7;\n')
    o.append('Material,Gypsum_13mm,Smooth,0.0127,0.16,800,1090,0.9,0.4,0.4;\n')
    o.append('Material,Concrete_HalfSlab_100mm,MediumRough,0.100,1.95,2240,900,0.9,0.7,0.7;\n')
    o.append('Material,Concrete_Slab_200mm,MediumRough,0.200,1.95,2240,900,0.9,0.7,0.7;\n')
    o.append('Material,Concrete_SlabOnGrade_150mm,MediumRough,0.150,1.95,2240,900,0.9,0.7,0.7;\n')
    o.append('Material,Carpet_10mm,VeryRough,0.010,0.06,200,1300,0.9,0.7,0.7;\n')
    o.append('Material,AcousticTile_19mm,MediumSmooth,0.019,0.06,368,590,0.9,0.3,0.3;\n')
    o.append(f'Material,XPS_Roof,Rough,{p["roof_insul_m"]},0.029,35,1400,0.9,0.7,0.7;\n')
    if p['coat_roof_abs'] is not None:
        ra = p['coat_roof_abs']
    re_ = p['coat_roof_emit'] if p['coat_roof_abs'] is not None else 0.9
    o.append(f'Material,RoofMembrane_Screed_50mm,MediumRough,0.050,0.72,1860,840,{re_},{ra},{ra};\n')
    o.append('Material:AirGap,CeilingVoid,0.18;\nMaterial:AirGap,PartitionGap,0.15;\n')
    o.append(f'WindowMaterial:SimpleGlazingSystem,Glz,{p["win_U"]},{p["win_SHGC"]*p["win_SHGC_mult"]:.4f},{p["win_VT"]*p["win_VT_mult"]:.4f};\n')
    if p['coat_walls_abs'] is not None:
        ca, ce_ = p['coat_walls_abs'], p['coat_walls_emit']
        o.append(f'Material,CementRender_Coated,MediumRough,0.020,0.72,1860,840,{ce_},{ca},{ca};\n')
    if p['pcm_position']:
        # SS-PCM composite (doc 03): ~90 wt% RT25HC + ~10 wt% expanded graphite. RT25HC data: Rubitherm datasheet.
        o.append(f'Material,SSPCM_RT25HC,Smooth,{p["pcm_thick"]},0.8,850,1870,0.9,0.7,0.7;\n')
        # enthalpy curve: sensible 1870 J/kgK + 180 kJ/kg latent spread over 22-26 C (ASSUMPTION, see inputs table).
        # pcm_shift_C moves the whole melting range (Day 3: higher-melting PCMs); shift 0 = the Day 2 RT25HC curve exactly.
        sh = float(p['pcm_shift_C']); assert 0 <= sh <= 25
        pts = [(-20, 0)] + [(T + sh, int(round((T + sh + 20) * 1870 + L))) for T, L in
               ((16, 0), (22, 0), (23, 9000), (24, 31500), (25, 94500), (26, 180000), (31, 180000))] + [(60, 80 * 1870 + 180000)]
        o.append('MaterialProperty:PhaseChange,SSPCM_RT25HC,0,' + ', '.join(f'{T:g},{h}' for T, h in pts) + ';\n')
    def wall_layers(coated):
        outer = 'CementRender_Coated' if coated else 'CementRender_20mm'
        L = [outer, 'HollowConcreteBlock_200mm', 'XPS_Wall', 'Gypsum_13mm']
        if p['pcm_position'] == 'outer': L.insert(1, 'SSPCM_RT25HC')
        if p['pcm_position'] == 'inner': L.insert(3, 'SSPCM_RT25HC')
        return ','.join(L)
    o.append(f'Construction,ExtWall,{wall_layers(False)};\n')
    if p['coat_walls_abs'] is not None:
        o.append(f'Construction,ExtWall_Coated,{wall_layers(True)};\n')
    o.append('Construction,Glazing,Glz;\n')
    o.append('Construction,Floor_Mid,Concrete_HalfSlab_100mm,Carpet_10mm;\n')
    o.append('Construction,Ceiling_Mid,Concrete_HalfSlab_100mm,CeilingVoid,AcousticTile_19mm;\n')
    o.append('Construction,Floor_Ground,Concrete_SlabOnGrade_150mm,Carpet_10mm;\n')
    o.append('Construction,Roof,RoofMembrane_Screed_50mm,XPS_Roof,Concrete_Slab_200mm,CeilingVoid,AcousticTile_19mm;\n')
    o.append('Construction,Partition,Gypsum_13mm,PartitionGap,Gypsum_13mm;\n')

    c = [(0, 0), (Lx, 0), (Lx, Ly), (0, Ly)]
    i = [(d, d), (Lx - d, d), (Lx - d, Ly - d), (d, Ly - d)]
    sides = ['S', 'E', 'N', 'W']
    all_zones = []
    for g in GROUPS:
        z0 = zfloor[g]; z1 = z0 + H
        zones = [f'{g}_Perim_{s}' for s in sides] + [f'{g}_Core']
        all_zones.append((g, zones))
        for zn in zones:
            o.append(f'Zone,{zn},0,0,0,0,1,{mult[g]},{H},autocalculate;\n')
        floor_bc = ('Ground', 'Floor_Ground') if g == 'G' else ('Adiabatic', 'Floor_Mid')
        ceil_bc = ('Outdoors', 'Roof') if g == 'T' else ('Adiabatic', 'Ceiling_Mid')
        def fl(name, zn, quad):
            return surface(name, 'Floor', floor_bc[1], zn, floor_bc[0], '', 'NoSun', 'NoWind', [(x, y, z0) for x, y in reversed(quad)])
        def ce(name, zn, quad):
            typ = 'Roof' if g == 'T' else 'Ceiling'
            sun, wind = ('SunExposed', 'WindExposed') if g == 'T' else ('NoSun', 'NoWind')
            return surface(name, typ, ceil_bc[1], zn, ceil_bc[0], '', sun, wind, [(x, y, z1) for x, y in quad])
        for k in range(4):
            zn = zones[k]
            A, B = c[k], c[(k + 1) % 4]; Bi, Ai = i[(k + 1) % 4], i[k]
            wc = 'ExtWall_Coated' if (p['coat_walls_abs'] is not None and sides[k] in p['coat_sides']) else 'ExtWall'
            o.append(surface(f'{zn}_ExtWall', 'Wall', wc, zn, 'Outdoors', '', 'SunExposed', 'WindExposed',
                             [(A[0], A[1], z1), (A[0], A[1], z0), (B[0], B[1], z0), (B[0], B[1], z1)]))
            ln = ((B[0]-A[0])**2 + (B[1]-A[1])**2) ** 0.5
            ux, uy = (B[0]-A[0])/ln, (B[1]-A[1])/ln
            m = 0.05; wh = p['wwr'] * H * ln / (ln - 2*m)
            sill = min(p['sill_height'], (H - wh) / 2)
            s0, s1 = z0 + sill, z0 + sill + wh
            P0 = (A[0]+ux*m, A[1]+uy*m); P1 = (B[0]-ux*m, B[1]-uy*m)
            o.append(window(f'{zn}_Win', f'{zn}_ExtWall', [(P0[0],P0[1],s1),(P0[0],P0[1],s0),(P1[0],P1[1],s0),(P1[0],P1[1],s1)]))
            core = zones[4]
            o.append(surface(f'{zn}_ToCore', 'Wall', 'Partition', zn, 'Surface', f'{core}_To{zn}', 'NoSun', 'NoWind',
                             [(Bi[0], Bi[1], z1), (Bi[0], Bi[1], z0), (Ai[0], Ai[1], z0), (Ai[0], Ai[1], z1)]))
            o.append(surface(f'{core}_To{zn}', 'Wall', 'Partition', core, 'Surface', f'{zn}_ToCore', 'NoSun', 'NoWind',
                             [(Ai[0], Ai[1], z1), (Ai[0], Ai[1], z0), (Bi[0], Bi[1], z0), (Bi[0], Bi[1], z1)]))
            prev = zones[(k - 1) % 4]
            o.append(surface(f'{zn}_To{prev}', 'Wall', 'Partition', zn, 'Surface', f'{prev}_To{zn}', 'NoSun', 'NoWind',
                             [(Ai[0], Ai[1], z1), (Ai[0], Ai[1], z0), (A[0], A[1], z0), (A[0], A[1], z1)]))
            o.append(surface(f'{prev}_To{zn}', 'Wall', 'Partition', prev, 'Surface', f'{zn}_To{prev}', 'NoSun', 'NoWind',
                             [(A[0], A[1], z1), (A[0], A[1], z0), (Ai[0], Ai[1], z0), (Ai[0], Ai[1], z1)]))
            quad = [A, B, Bi, Ai]
            o.append(fl(f'{zn}_Floor', zn, quad)); o.append(ce(f'{zn}_Top', zn, quad))
        o.append(fl(f'{zones[4]}_Floor', zones[4], i)); o.append(ce(f'{zones[4]}_Top', zones[4], i))

    res = p['use'] == 'residential'
    if not res:
        names = ['Fraction', 'Any Number', 'Temperature', 'on/off',
                 'BLDG_OCC_SCH_wo_SB', 'BLDG_LIGHT_SCH', 'BLDG_EQUIP_SCH', 'ACTIVITY_SCH', 'INFIL_SCH_PNNL',
                 'HVACOperationSchd', 'HTGSETP_SCH_YES_OPTIMUM', 'CLGSETP_SCH_YES_OPTIMUM', 'BLDG_ELEVATORS']
        o += prototype_schedules(names, p['workweek'], p['clg_setpoint_occ'])
        if p.get('hvac_always_on'):
            o = [x for x in o if x.split(',')[1].strip().rstrip(';') not in
                 ('HVACOperationSchd', 'HTGSETP_SCH_YES_OPTIMUM', 'CLGSETP_SCH_YES_OPTIMUM')]
            o.append('Schedule:Compact,HVACOperationSchd,on/off,Through: 12/31,For: AllDays,Until: 24:00,1.0;\n')
            o.append(f'Schedule:Compact,CLGSETP_SCH_YES_OPTIMUM,Temperature,Through: 12/31,For: AllDays,Until: 24:00,{p["clg_setpoint_occ"]:.1f};\n')
            o.append(f'Schedule:Compact,HTGSETP_SCH_YES_OPTIMUM,Temperature,Through: 12/31,For: AllDays,Until: 24:00,{HTG_SETPOINT_OCC:.1f};\n')
        sch = dict(occ='BLDG_OCC_SCH_wo_SB', lt='BLDG_LIGHT_SCH', eq='BLDG_EQUIP_SCH', act='ACTIVITY_SCH',
                   inf='INFIL_SCH_PNNL', avail='HVACOperationSchd', elev='BLDG_ELEVATORS')
    else:
        names = ['Fraction', 'Any Number', 'Temperature', 'OCC_APT_SCH', 'LTG_APT_SCH', 'EQP_APT_SCH',
                 'INF_APT_SCH', 'LTG_COR_SCH', 'Activity Schedule', 'BLDG_ELEVATORS']
        o += prototype_schedules_from(PROTOTYPE_APT, names)
        o.append(f'Schedule:Constant,RES_CLG,,{p["res_clg_C"]};\nSchedule:Constant,RES_HTG,,{p["res_htg_C"]};\nSchedule:Constant,AlwaysOn,,1;\nSchedule:Constant,FCU_Avail,,1;\n')
        sch = dict(occ='OCC_APT_SCH', lt='LTG_APT_SCH', eq='EQP_APT_SCH', act='Activity Schedule',
                   inf='INF_APT_SCH', avail='FCU_Avail', elev='BLDG_ELEVATORS')
    o.append(f'Schedule:Constant,SAT_Sched,,{p["sat_C"]};\n')

    o.append('Material,Std Wood 6inch,MediumSmooth,0.15,0.12,540,1210,0.9,0.7,0.7;\nConstruction,InteriorFurnishings,Std Wood 6inch;\n')
    zarea = {'Perim': None}
    for g, zones in all_zones:
        for zn in zones:
            core = zn.endswith('_Core')
            if res and core:   # corridor + lift lobby: lights only (prototype corridor)
                o.append(f'Lights,{zn}_Lights,{zn},LTG_COR_SCH,Watts/Area,,{p["corridor_lights_W_m2"]},,0.0,0.6,0.2,1.0,Lights;\n')
            else:
                o.append(f'People,{zn}_People,{zn},{sch["occ"]},Area/Person,,,{p["m2_per_person"]},0.3,autocalculate,{sch["act"]};\n')
                o.append(f'Lights,{zn}_Lights,{zn},{sch["lt"]},Watts/Area,,{p["lights_W_m2"]},,0.0,0.7,0.2,1.0,Lights;\n')
                o.append(f'ElectricEquipment,{zn}_Plugs,{zn},{sch["eq"]},Watts/Area,,{p["plugs_W_m2"]},,0.0,0.5,0.0,Plugs;\n')
            if not core:
                o.append(f'ZoneInfiltration:DesignFlowRate,{zn}_Infil,{zn},{sch["inf"]},Flow/ExteriorArea,,,'
                         f'{p["infil_m3s_per_m2_ext"]*p["infil_mult"]},,0,0,0.224,0;\n')
            # furniture (internal mass), per m2 of zone floor
            if core:
                a_floor = (Lx - 2*d) * (Ly - 2*d)
            else:
                k = ['S', 'E', 'N', 'W'].index(zn.split('_')[-1])
                edge = Lx if k in (0, 2) else Ly
                a_floor = (edge + edge - 2*d) / 2 * d
            if p['furniture_m2_per_m2'] > 0:
                o.append(f'InternalMass,{zn}_Furniture,InteriorFurnishings,{zn},,{p["furniture_m2_per_m2"]*a_floor:.1f};\n')
        if p['daylighting'] and p['wwr'] > 0:
            z0 = zfloor[g]
            for k in range(4):
                zn = zones[k]
                A, B = c[k], c[(k + 1) % 4]; Bi, Ai = i[(k + 1) % 4], i[k]
                mx, my = (A[0]+B[0])/2, (A[1]+B[1])/2; ix, iy = (Ai[0]+Bi[0])/2, (Ai[1]+Bi[1])/2
                r1 = (mx + (ix-mx)/3, my + (iy-my)/3); r2 = (mx + 2*(ix-mx)/3, my + 2*(iy-my)/3)
                o.append(f'Daylighting:ReferencePoint,{zn}_DayRef1,{zn},{r1[0]:.3f},{r1[1]:.3f},{z0+0.8:.3f};\n')
                o.append(f'Daylighting:ReferencePoint,{zn}_DayRef2,{zn},{r2[0]:.3f},{r2[1]:.3f},{z0+0.8:.3f};\n')
                # sensors only (no dimming): both sensors control 0 % of the lights -> light and glare are still
                # calculated at the sensors, but the lights stay at full power (existing towers without dimming)
                f1, f2 = (0.3857, 0.1385) if p['daylight_dimming'] else (0.0, 0.0)
                o.append(f'Daylighting:Controls,{zn}_DaylCtrl,{zn},SplitFlux,,ContinuousOff,0.2,0.2,3,1.0,{zn}_DayRef1,180,22,,'
                         f'{zn}_DayRef1,{f1},377,{zn}_DayRef2,{f2},377;\n')

    floor_area_total = Lx * Ly * N
    o.append(f'Exterior:FuelEquipment,Elevators,Electricity,{sch["elev"]},{p["elevator_W_per_m2"]*floor_area_total:.1f},ElevatorLift;\n')

    o.append(f'Sizing:Parameters,{p["heat_sizing"]},{p["cool_sizing"]};\n')
    if not res:
        o.append('HVACTemplate:Thermostat,Office_Tstat,HTGSETP_SCH_YES_OPTIMUM,,CLGSETP_SCH_YES_OPTIMUM,;\n')
        for g, zones in all_zones:
            for zn in zones:
                assert p['vav_reheat'] in ('Electric', 'None')
                o.append(f'HVACTemplate:Zone:VAV,{zn},VAV_{g},Office_Tstat,autosize,,,Constant,{p["min_flow_frac"]},,,'
                         + (f'Flow/Area,0,{p["oa_m3s_per_m2"]},0,Electric,,Reverse,,,35;\n' if p['vav_reheat'] == 'Electric' else
                            f'Flow/Area,0,{p["oa_m3s_per_m2"]},0,None,,Normal,,,;\n'))
            o.append(f'HVACTemplate:System:VAV,VAV_{g},HVACOperationSchd,autosize,,{p["fan_eff"]},{p["fan_dp"]},{p["fan_motor_eff"]},1.0,'
                     f'ChilledWater,,SAT_Sched,{p["sat_C"]},None,,,,,,None,,,,,,autosize,autosize,FixedMinimum,,{p["economizer"]},'
                     f'NoLockout,,,,,,,DrawThrough,VariableSpeedMotor,CycleOnAny,,None,,,None,None,None,,,None,,,,,,NonCoincident,No;\n')
    else:
        # ASSUMPTION: chilled-water fan-coil units in every zone (common in Gulf residential towers), outdoor air via the FCU
        o.append('HVACTemplate:Thermostat,Res_Tstat,RES_HTG,,RES_CLG,;\n')
        for g, zones in all_zones:
            for zn in zones:
                o.append(f'HVACTemplate:Zone:FanCoil,{zn},Res_Tstat,autosize,,,Flow/Area,0,{p["oa_m3s_per_m2"]},0,FCU_Avail,'
                         f'{p["fcu_fan_eff"]},{p["fcu_fan_dp"]},0.9,1.0,ChilledWater,,12.8,Electric,,50,,SupplyAirTemperature,,'
                         f'SupplyAirTemperature,,,,VariableFanVariableFlow;\n')
    o.append('HVACTemplate:Plant:ChilledWaterLoop,CHW_Loop,,Intermittent,Default,,,6.67,ConstantPrimaryVariableSecondary,'
             '44834,134284,Default,,SpecifiedSetpoint,,29.4,179352,None,,,,,SinglePump,SinglePump,SinglePump,Yes,No,Yes,No,Water,5.56,,SequentialLoad,SequentialLoad;\n')
    o.append(f'HVACTemplate:Plant:Chiller,Chiller_1,{p["chiller_type"]},autosize,{p["chiller_COP"]},{p["chiller_cond"]},1,1.0,0.1,1.0,1.0,0.25;\n')
    if p['chiller_cond'] == 'WaterCooled':
        o.append('HVACTemplate:Plant:Tower,Tower_1,TwoSpeed,autosize,autosize,autosize,autosize,autosize,1,1.0,ChilledWater;\n')

    o.append('Output:SQLite,SimpleAndTabular;\nOutputControl:Table:Style,HTML;\nOutput:Table:SummaryReports,AllSummary;\n')
    o.append('Output:Meter:MeterFileOnly,Electricity:Facility,Hourly;\nOutput:Meter:MeterFileOnly,Cooling:Electricity,Hourly;\n')
    o.append('Output:Variable,*,Zone Air Temperature,Hourly;\n')
    o.append('Output:Variable,*,Site Outdoor Air Drybulb Temperature,Hourly;\n')
    if p['daylight_outputs'] and p['daylighting'] and p['wwr'] > 0:
        for side in ('S', 'E', 'N', 'W'):
            for v in ('Daylighting Reference Point 1 Illuminance', 'Daylighting Reference Point 1 Glare Index',
                      'Daylighting Reference Point 2 Illuminance', 'Daylighting Reference Point 2 Glare Index',
                      'Daylighting Lighting Power Multiplier'):
                o.append(f'Output:Variable,M_Perim_{side}_DaylCtrl,{v},Hourly;\n')
    if p['humidity_cap_mult'] != 1.0:
        o.append(f'ZoneCapacitanceMultiplier:ResearchSpecial,AllZones_Cap,,1.0,{p["humidity_cap_mult"]},1.0,1.0;\n')
    if p['outage']:
        q = p['outage']; m_, d_, h0, nh = q['month'], q['day'], q['start_h'], q['hours']
        import datetime as _dt
        prev = _dt.date(2017, m_, d_) - _dt.timedelta(days=1)     # Day 4 fix: a cut on the 1st of a month (Riyadh: 1 Aug)
        assert h0 + nh <= 24 and prev.year == 2017
        o.append(f'Schedule:Compact,Grid_Avail,Fraction,Through: {prev.month}/{prev.day},For: AllDays,Until: 24:00,1,'
                 f'Through: {m_}/{d_},For: AllDays,Until: {h0}:00,1,Until: {h0+nh}:00,0,Until: 24:00,1,'
                 f'Through: 12/31,For: AllDays,Until: 24:00,1;\n')
        # during the cut EnergyPlus forces these schedules to 0 (EMS schedule override); people stay inside
        cut = [(sch['avail'], 'Schedule:Constant' if res else 'Schedule:Compact'), (sch['lt'], 'Schedule:Compact'),
               (sch['eq'], 'Schedule:Compact'), (sch['elev'], 'Schedule:Compact')]
        if res: cut.append(('LTG_COR_SCH', 'Schedule:Compact'))
        o.append('EnergyManagementSystem:Sensor,GridOn,Grid_Avail,Schedule Value;\n')
        lines = []
        for k, (nm, typ) in enumerate(cut):
            o.append(f'EnergyManagementSystem:Actuator,Cut{k},{nm},{typ},Schedule Value;\n')
            lines.append(f'Cut{k}')
        body = ['IF GridOn < 0.5'] + [f'SET {a} = 0' for a in lines]
        # (office: run_tower.py also sets the VAV night-cycle managers' applicability schedule to Grid_Avail,
        #  otherwise they would restart the fans during the cut)
        body += ['ELSE'] + [f'SET {a} = Null' for a in lines] + ['ENDIF']
        o.append('EnergyManagementSystem:Program,PowerCut,' + ','.join(body) + ';\n')
        o.append('EnergyManagementSystem:ProgramCallingManager,PowerCutMgr,BeginTimestepBeforePredictor,PowerCut;\n')
        for v in ('Zone Operative Temperature', 'Zone Air Relative Humidity', 'Zone Heat Index'):
            o.append(f'Output:Variable,*,{v},Hourly;\n')
        o.append('Output:Variable,Grid_Avail,Schedule Value,Hourly;\n')
    if p['pcm_position'] and p['pcm_outputs']:
        for side in ('S', 'W', 'N', 'E'):
            for n in range(1, 61):   # node numbers; EnergyPlus reports these per node ('... Node Temperature 5')
                o.append(f'Output:Variable,M_Perim_{side}_ExtWall,CondFD Phase Change Node Temperature {n},Hourly;\n')
        # ('CondFD Phase Change State' is not requested: it is only filled for the hysteresis PCM model and stays 0 here)
    return '\n'.join(o), p
