"""
SkynovaX - Day 1: build the EnergyPlus model of ONE TYPICAL MIDDLE FLOOR of the tower.

Geometry (from 00_Calculations doc, section 0.1):
  square floor 142.857 m x 142.857 m, floor-to-floor 3.5 m, typical floor at mid height (floor 25).
  4 perimeter zones (N, E, S, W) 4.572 m deep (15 ft, ASHRAE 90.1 Appendix G zoning rule) + 1 core zone.
  Floor and ceiling are "adiabatic" (same conditions above and below = middle floor).

Every input value is in PARAMS below, with its source in inputs/inputs_and_sources.csv.
Nothing is hand-edited after the IDF is written: change PARAMS (or pass overrides) and rebuild.

Usage:  python build_floor_model.py            -> writes models/floor_baseline.idf
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idf_tools as t
from config import EPLUS_DIR, DDY, ROOT

PROTOTYPE = os.path.join(EPLUS_DIR, 'ExampleFiles', 'ASHRAE901_OfficeLarge_STD2019_Denver.idf')

PARAMS = dict(
    # ---------- geometry ----------
    side=142.857,            # m   (00_Calculations 0.1: 100,000 m2 facade / 175 m / 4)
    floor_height=3.5,        # m   (00_Calculations 0.1)
    floor_index=25,          # typical middle floor -> z = 87.5 m (affects wind speed + air temp with height)
    perim_depth=4.572,       # m   (15 ft, ASHRAE 90.1-2019 G3.1-8 perimeter zoning)
    north_axis=0.0,          # deg (facades face exactly N/E/S/W, same as the PC ray-tracer)
    # ---------- facade ----------
    wwr=0.40,                # window-to-wall ratio (ASSUMPTION; = 90.1 App. G baseline cap 40%)
    sill_height=0.9,         # m
    wall_solar_abs=0.70,     # outer wall solar absorptance (ASSUMPTION: medium-colour render)
    wall_thermal_emit=0.90,  # outer wall thermal emittance (typical non-metal surface)
    wall_insul_m=0.040,      # m of XPS -> wall U ~0.54 W/m2K (Bahrain EWA limit 0.57)
    win_U=2.84,              # W/m2K (90.1-2019 Table 5.5-0, CZ0 fixed fenestration U-0.50 IP)
    win_SHGC=0.22,           # (90.1-2019 Table 5.5-0, CZ0 fixed fenestration)
    win_VT=0.35,             # (ASSUMPTION: spectrally selective low-e, VT/SHGC = 1.6 >= 1.10 code min)
    # ---------- internal loads (90.1-2019 DOE/PNNL Large Office prototype, mid floor) ----------
    m2_per_person=18.5787942465724,
    lights_W_m2=6.888902667,
    plugs_W_m2=8.0699,
    infil_m3s_per_m2_ext=0.00056896,   # per m2 of exterior wall, scheduled INFIL_SCH_PNNL
    oa_m3s_per_m2=0.000431773,         # outdoor air per floor area
    daylighting=True,                  # continuous-off dimming, 377 lux, perimeter zones (prototype)
    # ---------- HVAC ----------
    hvac='VAV',              # 'VAV' (full system, electricity) or 'Ideal' (loads only)
    chiller_cond='AirCooled',# 'AirCooled' (typical Bahrain, ASSUMPTION) or 'WaterCooled'
    chiller_COP=2.96,        # 90.1-2019 Table 6.8.1-3: air-cooled >=150 t, 10.1 EER -> 2.96 W/W
    chiller_type='ElectricReciprocatingChiller',  # template type; air-cooled curves are replaced in run_model.py
    fan_eff=0.6084, fan_dp=1314.72, fan_motor_eff=0.936,  # prototype VAV_mid fan
    sat_C=12.8,              # supply air temperature (prototype)
    min_flow_frac=0.30,      # VAV box minimum (prototype Sizing:System / boxes ~0.2-0.3)
    economizer='NoEconomizer',
    clg_setpoint_occ=24.0,   # occupied cooling setpoint (prototype 24.0 C); sensitivity: Gulf over-cooling
    infil_mult=1.0,          # multiplier on prototype infiltration (sensitivity only)
    cool_sizing=1.15, heat_sizing=1.25,  # 90.1 App. G G3.1.2.2
    # ---------- numerics ----------
    timestep=6,              # per hour
    algorithm='ConductionTransferFunction',   # or 'ConductionFiniteDifference'
    condfd_space_disc=3.0,   # CondFD space discretisation constant (default 3)
    min_warmup=6, max_warmup=25,
    monthly_design_days=True,
    run_year_start_day='Sunday',
    workweek='Bahrain',      # 'Bahrain' = Sun-Thu work, Sat reduced, Fri off; 'US' = prototype as-is
)

def _pts(pts):
    return ',\n    '.join(f'{x:.4f},{y:.4f},{z:.4f}' for x, y, z in pts)

def surface(name, typ, cons, zone, bc, bc_obj, sun, wind, pts):
    return (f'BuildingSurface:Detailed,\n    {name},{typ},{cons},{zone},,{bc},{bc_obj},{sun},{wind},autocalculate,{len(pts)},\n'
            f'    {_pts(pts)};\n')

def window(name, host, pts):
    return (f'FenestrationSurface:Detailed,\n    {name},Window,Glazing_Baseline,{host},,autocalculate,,1,4,\n'
            f'    {_pts(pts)};\n')

def bahrain_week(sched_text):
    """Move the prototype's US work week to Bahrain's: work Sun-Thu, reduced-ops Sat, off Fri.
    Only the 'For:' day-type lines of Schedule:Compact are changed."""
    def fix(m):
        line = m.group(0)
        line = re.sub(r'\bWeekdays\b', 'Sunday Monday Tuesday Wednesday Thursday', line)
        # prototype 'Sunday Holidays AllOtherDays' -> Friday is the day off
        line = re.sub(r'\bSunday Holidays\b', 'Friday Holidays', line)
        line = re.sub(r'\bSunday\b(?! Monday)', 'Friday', line)
        return line
    return re.sub(r'For:?[^,;]*', fix, sched_text)

def prototype_schedules(names, workweek):
    txt = open(PROTOTYPE).read()
    out = []; seen = set()
    for cls, o in t.split_objects(txt):
        if cls in ('schedule:compact', 'scheduletypelimits'):
            nm = o.split(',')[1].strip().rstrip(';')
            if nm.lower() in {n.lower() for n in names} and nm.lower() not in seen:
                seen.add(nm.lower())
                out.append(bahrain_week(o) if (workweek == 'Bahrain' and cls == 'schedule:compact') else o)
    missing = {n.lower() for n in names} - seen
    assert not missing, f'missing prototype schedules: {missing}'
    return out

def build(**over):
    p = dict(PARAMS); p.update(over)
    L, H, d = p['side'], p['floor_height'], p['perim_depth']
    z0 = p['floor_index'] * H; z1 = z0 + H
    o = []
    o.append(f'Version,26.2;\n')
    o.append(f'Building,SkynovaX_TypicalFloor,{p["north_axis"]},City,0.04,0.4,FullInteriorAndExterior,{p["max_warmup"]},{p["min_warmup"]};\n')
    o.append(f'Timestep,{p["timestep"]};\n')
    o.append(f'HeatBalanceAlgorithm,{p["algorithm"]},200;\n')
    if p['algorithm'] == 'ConductionFiniteDifference':
        o.append(f'HeatBalanceSettings:ConductionFiniteDifference,FullyImplicitFirstOrder,{p["condfd_space_disc"]},1.0,0.002;\n')
    o.append('SurfaceConvectionAlgorithm:Inside,TARP;\nSurfaceConvectionAlgorithm:Outside,DOE-2;\n')
    o.append('GlobalGeometryRules,UpperLeftCorner,Counterclockwise,World;\n')
    o.append('SimulationControl,Yes,Yes,Yes,No,Yes,No,1;\n')
    o.append(f'RunPeriod,FullYear,1,1,,12,31,,{p["run_year_start_day"]},No,No,No,Yes,Yes;\n')
    o.append('Site:Location,Bahrain.Intl.AP,26.2618,50.6433,3.0,1.8;\n')
    # design days from the Bahrain .ddy (ASHRAE 2025 HoF climatic design data inside the TMYx package)
    dd_names = ['Ann Htg 99.6% Condns DB', 'Ann Clg .4% Condns DB=>MWB', 'Ann Clg .4% Condns WB=>MDB']
    if p['monthly_design_days']:   # low winter sun on the south facade can peak outside July
        dd_names += [f'{m} .4% Condns DB=>MCWB' for m in ['January','February','March','April','May','June',
                     'August','September','October','November','December']]
    o += t.ddy_design_days(open(DDY).read(), dd_names)
    o.append('Site:GroundTemperature:BuildingSurface,24,24,24,24,24,24,24,24,24,24,24,24;\n')  # not used (no ground contact)

    # ---------- materials (ASHRAE HoF 2021 Ch.26 / Ch.33 typical values; see inputs table) ----------
    a, e = p['wall_solar_abs'], p['wall_thermal_emit']
    o.append(f'Material,CementRender_20mm,MediumRough,0.020,0.72,1860,840,{e},{a},{a};\n')
    o.append('Material,HollowConcreteBlock_200mm,MediumRough,0.200,1.00,1100,840,0.9,0.7,0.7;\n')
    o.append(f'Material,XPS_Insulation,Rough,{p["wall_insul_m"]},0.029,35,1400,0.9,0.7,0.7;\n')
    o.append('Material,Gypsum_13mm,Smooth,0.0127,0.16,800,1090,0.9,0.4,0.4;\n')
    o.append('Material,Concrete_HalfSlab_100mm,MediumRough,0.100,1.95,2240,900,0.9,0.7,0.7;\n')
    o.append('Material,Carpet_10mm,VeryRough,0.010,0.06,200,1300,0.9,0.7,0.7;\n')
    o.append('Material,AcousticTile_19mm,MediumSmooth,0.019,0.06,368,590,0.9,0.3,0.3;\n')
    o.append('Material:AirGap,CeilingVoid,0.18;\n')
    o.append('Material:AirGap,PartitionGap,0.15;\n')
    o.append(f'WindowMaterial:SimpleGlazingSystem,Glz_Baseline,{p["win_U"]},{p["win_SHGC"]},{p["win_VT"]};\n')
    o.append('Construction,ExtWall_Baseline,CementRender_20mm,HollowConcreteBlock_200mm,XPS_Insulation,Gypsum_13mm;\n')
    o.append('Construction,Glazing_Baseline,Glz_Baseline;\n')
    # half-slab trick: each adiabatic face carries half of a 200 mm slab (mid-plane symmetry)
    o.append('Construction,Floor_Mid,Concrete_HalfSlab_100mm,Carpet_10mm;\n')
    o.append('Construction,Ceiling_Mid,Concrete_HalfSlab_100mm,CeilingVoid,AcousticTile_19mm;\n')
    o.append('Construction,Partition,Gypsum_13mm,PartitionGap,Gypsum_13mm;\n')

    # ---------- zones + surfaces ----------
    zones = ['Perim_S', 'Perim_E', 'Perim_N', 'Perim_W', 'Core']
    for zn in zones:
        o.append(f'Zone,{zn},0,0,0,0,1,1,{H},autocalculate;\n')
    c = [(0, 0), (L, 0), (L, L), (0, L)]                 # outer corners SW, SE, NE, NW
    i = [(d, d), (L - d, d), (L - d, L - d), (d, L - d)]  # inner corners
    # perimeter zone k spans outer edge c[k]->c[k+1]
    for k, zn in enumerate(zones[:4]):
        A, B = c[k], c[(k + 1) % 4]; Bi, Ai = i[(k + 1) % 4], i[k]
        # exterior wall (counter-clockwise seen from outside, upper-left first)
        wpts = [(A[0], A[1], z1), (A[0], A[1], z0), (B[0], B[1], z0), (B[0], B[1], z1)]
        o.append(surface(f'{zn}_ExtWall', 'Wall', 'ExtWall_Baseline', zn, 'Outdoors', '', 'SunExposed', 'WindExposed', wpts))
        # window strip: full length (minus 5 cm each end), height = wwr * H
        wh = p['wwr'] * H * 1.0
        ln = ((B[0]-A[0])**2 + (B[1]-A[1])**2) ** 0.5
        ux, uy = (B[0]-A[0])/ln, (B[1]-A[1])/ln
        m = 0.05; wh = p['wwr'] * H * ln / (ln - 2*m)
        s0, s1 = z0 + p['sill_height'], z0 + p['sill_height'] + wh
        P0 = (A[0]+ux*m, A[1]+uy*m); P1 = (B[0]-ux*m, B[1]-uy*m)
        if p['wwr'] > 0:
            o.append(window(f'{zn}_Win', f'{zn}_ExtWall', [(P0[0],P0[1],s1),(P0[0],P0[1],s0),(P1[0],P1[1],s0),(P1[0],P1[1],s1)]))
        # interior partition to core (from perimeter side: Bi -> Ai seen from inside of perim zone)
        ppts = [(Bi[0], Bi[1], z1), (Bi[0], Bi[1], z0), (Ai[0], Ai[1], z0), (Ai[0], Ai[1], z1)]
        o.append(surface(f'{zn}_ToCore', 'Wall', 'Partition', zn, 'Surface', f'Core_To{zn}', 'NoSun', 'NoWind', ppts))
        cpts = [(Ai[0], Ai[1], z1), (Ai[0], Ai[1], z0), (Bi[0], Bi[1], z0), (Bi[0], Bi[1], z1)]
        o.append(surface(f'Core_To{zn}', 'Wall', 'Partition', 'Core', 'Surface', f'{zn}_ToCore', 'NoSun', 'NoWind', cpts))
        # side partitions between neighbouring perimeter zones (diagonal at corner A)
        prev = zones[(k - 1) % 4]
        dp = [(Ai[0], Ai[1], z1), (Ai[0], Ai[1], z0), (A[0], A[1], z0), (A[0], A[1], z1)]
        o.append(surface(f'{zn}_To{prev}', 'Wall', 'Partition', zn, 'Surface', f'{prev}_To{zn}', 'NoSun', 'NoWind', dp))
        dq = [(A[0], A[1], z1), (A[0], A[1], z0), (Ai[0], Ai[1], z0), (Ai[0], Ai[1], z1)]
        o.append(surface(f'{prev}_To{zn}', 'Wall', 'Partition', prev, 'Surface', f'{zn}_To{prev}', 'NoSun', 'NoWind', dq))
        # floor (normal down -> clockwise seen from above) and ceiling (counter-clockwise from above)
        quad = [A, B, Bi, Ai]
        o.append(surface(f'{zn}_Floor', 'Floor', 'Floor_Mid', zn, 'Adiabatic', '', 'NoSun', 'NoWind', [(x, y, z0) for x, y in reversed(quad)]))
        o.append(surface(f'{zn}_Ceiling', 'Ceiling', 'Ceiling_Mid', zn, 'Adiabatic', '', 'NoSun', 'NoWind', [(x, y, z1) for x, y in quad]))
    o.append(surface('Core_Floor', 'Floor', 'Floor_Mid', 'Core', 'Adiabatic', '', 'NoSun', 'NoWind', [(x, y, z0) for x, y in reversed(i)]))
    o.append(surface('Core_Ceiling', 'Ceiling', 'Ceiling_Mid', 'Core', 'Adiabatic', '', 'NoSun', 'NoWind', [(x, y, z1) for x, y in i]))

    # ---------- schedules (copied verbatim from the DOE/PNNL 90.1-2019 prototype) ----------
    names = ['Fraction', 'Any Number', 'Temperature', 'on/off',
             'BLDG_OCC_SCH_wo_SB', 'BLDG_LIGHT_SCH', 'BLDG_EQUIP_SCH', 'ACTIVITY_SCH', 'INFIL_SCH_PNNL',
             'HVACOperationSchd', 'HTGSETP_SCH_YES_OPTIMUM', 'CLGSETP_SCH_YES_OPTIMUM']
    sch = prototype_schedules(names, p['workweek'])
    if p['clg_setpoint_occ'] != 24.0:
        sch = [re.sub(r'(Until:\s*\d+:\d+,\s*)24\.0\b', lambda m: m.group(1) + f'{p["clg_setpoint_occ"]:.1f}', s)
               if 'CLGSETP_SCH_YES_OPTIMUM' in s else s for s in sch]
    o += sch
    o.append('Schedule:Constant,AlwaysOn,,1;\n')
    o.append(f'Schedule:Constant,SAT_Sched,,{p["sat_C"]};\n')

    # ---------- internal gains ----------
    for zn in zones:
        o.append(f'People,{zn}_People,{zn},BLDG_OCC_SCH_wo_SB,Area/Person,,,{p["m2_per_person"]},0.3,autocalculate,ACTIVITY_SCH;\n')
        o.append(f'Lights,{zn}_Lights,{zn},BLDG_LIGHT_SCH,Watts/Area,,{p["lights_W_m2"]},,0.0,0.7,0.2,1.0,Lights;\n')
        o.append(f'ElectricEquipment,{zn}_Plugs,{zn},BLDG_EQUIP_SCH,Watts/Area,,{p["plugs_W_m2"]},,0.0,0.5,0.0,Plugs;\n')
        if zn != 'Core':
            o.append(f'ZoneInfiltration:DesignFlowRate,{zn}_Infil,{zn},INFIL_SCH_PNNL,Flow/ExteriorArea,,,{p["infil_m3s_per_m2_ext"]*p["infil_mult"]},,0,0,0.224,0;\n')
    # ---------- daylighting (perimeter zones, prototype settings) ----------
    if p['daylighting'] and p['wwr'] > 0:
        for k, zn in enumerate(zones[:4]):
            A, B = c[k], c[(k + 1) % 4]; Bi, Ai = i[(k + 1) % 4], i[k]
            mx, my = (A[0]+B[0])/2, (A[1]+B[1])/2
            ix, iy = (Ai[0]+Bi[0])/2, (Ai[1]+Bi[1])/2
            # ref pt 1 at 1/3 depth, ref pt 2 at 2/3 depth, 0.8 m above floor (prototype uses 2 points)
            r1 = (mx + (ix-mx)/3, my + (iy-my)/3); r2 = (mx + 2*(ix-mx)/3, my + 2*(iy-my)/3)
            o.append(f'Daylighting:ReferencePoint,{zn}_DayRef1,{zn},{r1[0]:.3f},{r1[1]:.3f},{z0+0.8:.3f};\n')
            o.append(f'Daylighting:ReferencePoint,{zn}_DayRef2,{zn},{r2[0]:.3f},{r2[1]:.3f},{z0+0.8:.3f};\n')
            o.append(f'Daylighting:Controls,{zn}_DaylCtrl,{zn},SplitFlux,,ContinuousOff,0.2,0.2,3,1.0,{zn}_DayRef1,180,22,,'
                     f'{zn}_DayRef1,0.3857,377,{zn}_DayRef2,0.1385,377;\n')

    # ---------- HVAC ----------
    o.append('HVACTemplate:Thermostat,Office_Tstat,HTGSETP_SCH_YES_OPTIMUM,,CLGSETP_SCH_YES_OPTIMUM,;\n')
    o.append(f'Sizing:Parameters,{p["heat_sizing"]},{p["cool_sizing"]};\n')
    if p['hvac'] == 'Ideal':
        for zn in zones:
            o.append(f'DesignSpecification:OutdoorAir,{zn}_DSOA,Flow/Area,0,{p["oa_m3s_per_m2"]},0,0,HVACOperationSchd;\n')
            o.append(f'HVACTemplate:Zone:IdealLoadsAirSystem,{zn},Office_Tstat,,50,13,0.0156,0.0077,NoLimit,,,NoLimit,,,,,'
                     f'ConstantSensibleHeatRatio,0.7,60,None,30,DetailedSpecification,0,0,0,{zn}_DSOA,None,NoEconomizer,None,0.7,0.65;\n')
    else:
        for zn in zones:
            o.append(f'HVACTemplate:Zone:VAV,{zn},VAV_Floor,Office_Tstat,autosize,,,Constant,{p["min_flow_frac"]},,,'
                     f'Flow/Area,0,{p["oa_m3s_per_m2"]},0,Electric,,Reverse,,,35;\n')
        o.append(f'HVACTemplate:System:VAV,VAV_Floor,HVACOperationSchd,autosize,,{p["fan_eff"]},{p["fan_dp"]},{p["fan_motor_eff"]},1.0,'
                 f'ChilledWater,,SAT_Sched,{p["sat_C"]},None,,,,,,None,,,,,,autosize,autosize,FixedMinimum,,{p["economizer"]},'
                 f'NoLockout,,,,,,,DrawThrough,VariableSpeedMotor,CycleOnAny,,None,,,None,None,None,,,None,,,,,,NonCoincident,No;\n')
        o.append('HVACTemplate:Plant:ChilledWaterLoop,CHW_Loop,,Intermittent,Default,,,6.67,ConstantPrimaryVariableSecondary,'
                 '44834,134284,Default,,SpecifiedSetpoint,,29.4,179352,None,,,,,SinglePump,SinglePump,SinglePump,Yes,No,Yes,No,Water,5.56,,SequentialLoad,SequentialLoad;\n')
        o.append(f'HVACTemplate:Plant:Chiller,Chiller_1,{p["chiller_type"]},autosize,{p["chiller_COP"]},{p["chiller_cond"]},1,1.0,0.1,1.0,1.0,0.25;\n')
        if p['chiller_cond'] == 'WaterCooled':
            o.append('HVACTemplate:Plant:Tower,Tower_1,TwoSpeed,autosize,autosize,autosize,autosize,autosize,1,1.0,ChilledWater;\n')

    # ---------- outputs ----------
    o.append('Output:VariableDictionary,IDF;\nOutput:SQLite,SimpleAndTabular;\n')
    o.append('OutputControl:Table:Style,HTML;\n')
    o.append('Output:Table:SummaryReports,AllSummary;\n')
    o.append('Output:Table:Monthly,ZoneCoolingSummaryMonthly,2,Zone Air System Sensible Cooling Energy,SumOrAverage,Zone Air System Sensible Cooling Rate,Maximum;\n')
    o.append('Output:Meter:MeterFileOnly,Electricity:Facility,Hourly;\n')
    o.append('Output:Meter:MeterFileOnly,Cooling:Electricity,Hourly;\n')
    o.append('Output:Meter:MeterFileOnly,Fans:Electricity,Hourly;\n')
    o.append('Output:Variable,*,Zone Air Temperature,Hourly;\n')
    o.append('Output:Variable,*,Zone Air System Sensible Cooling Rate,Hourly;\n')
    o.append('Output:Variable,*,Zone Air System Latent Cooling Rate,Hourly;\n')
    o.append('Output:Variable,*,Surface Outside Face Temperature,Hourly;\n')
    o.append('Output:Variable,*,Surface Inside Face Conduction Heat Transfer Rate per Area,Hourly;\n')
    o.append('Output:Variable,*,Surface Window Transmitted Solar Radiation Rate,Hourly;\n')
    o.append('Output:Variable,*,Surface Outside Face Incident Solar Radiation Rate per Area,Hourly;\n')
    o.append('Output:Variable,*,Daylighting Lighting Power Multiplier,Hourly;\n')
    o.append('Output:Variable,*,Chiller COP,Hourly;\n')
    o.append('Output:Variable,*,Site Outdoor Air Drybulb Temperature,Hourly;\n')
    o.append('Output:Diagnostics,DisplayExtraWarnings;\n')
    return '\n'.join(o), p

if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'models'), exist_ok=True)
    txt, p = build()
    path = os.path.join(ROOT, 'models', 'floor_baseline.idf')
    open(path, 'w').write(txt)
    print('wrote', path)
