"""Read EnergyPlus HTML summary tables (eplustbl.htm) into Python dicts. Standard library only."""
import re, html

def _clean(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()

def tables(path):
    """Return {(report, table_name): [[cell,...], ...]} for every table in eplustbl.htm."""
    t = open(path, encoding='latin-1').read()
    out = {}
    report = ''
    for m in re.finditer(r'<p>Report:<b>(.*?)</b></p>|<b>([^<]+)</b><br><br>\s*(?:<!--.*?-->\s*)?<table[^>]*>(.*?)</table>', t, re.S):
        if m.group(1):
            report = _clean(m.group(1)); continue
        name, body = _clean(m.group(2)), m.group(3)
        rows = []
        for r in re.findall(r'<tr>(.*?)</tr>', body, re.S):
            rows.append([_clean(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)])
        out[(report, name)] = rows
    return out

def get(tabs, report, name):
    for (r, n), rows in tabs.items():
        if r.startswith(report) and n == name:
            return rows
    raise KeyError((report, name))

def summary(path):
    """Key numbers: site energy, area, end uses (kWh), unmet hours."""
    T = tables(path)
    res = {}
    site = get(T, 'Annual Building Utility Performance Summary', 'Site and Source Energy')
    res['site_GJ'] = float(site[1][1])
    area = get(T, 'Annual Building Utility Performance Summary', 'Building Area')
    res['area_m2'] = float(area[1][1]); res['cond_area_m2'] = float(area[2][1])
    eu = get(T, 'Annual Building Utility Performance Summary', 'End Uses')
    hdr = eu[0]
    ie = hdr.index('Electricity [GJ]')
    for row in eu[1:]:
        if row and row[0] and row[0] != 'Total End Uses':
            try: res['elec_kWh_' + row[0]] = float(row[ie]) / 0.0036
            except ValueError: pass
    res['elec_kWh_total'] = sum(v for k, v in res.items() if k.startswith('elec_kWh_'))
    un = get(T, 'Annual Building Utility Performance Summary', 'Comfort and Setpoint Not Met Summary')
    for row in un:
        if 'Occupied Cooling' in row[0]: res['unmet_occ_cooling_h'] = float(row[1])
        if 'Occupied Heating' in row[0]: res['unmet_occ_heating_h'] = float(row[1])
    res['EUI_kWh_m2'] = res['elec_kWh_total'] / res['area_m2']
    return res, T

def summary_full(path):
    res, T = summary(path)
    res.update(extra(T))
    return res, T

def extra(T):
    """Peak demand, equipment sizes, sensible heat-gain breakdown."""
    x = {}
    eu = get(T, 'Demand End Use Components Summary', 'End Uses')
    hdr = eu[0]; ie = hdr.index('Electricity [W]')
    x['peak_time'] = eu[1][ie]
    x['peak_elec_W'] = sum(float(r[ie]) for r in eu[2:] if r[0] and r[0] != 'Total End Uses' and r[ie] not in ('', '-'))
    x['peak_cooling_elec_W'] = float([r for r in eu if r[0] == 'Cooling'][0][ie])
    try:
        ch = get(T, 'Equipment Summary', 'Chillers'); x['chiller_ref_cap_W'] = float(ch[1][ch[0].index('Reference Capacity[W]')])
        cc = get(T, 'Equipment Summary', 'Cooling Coils'); x['coil_design_load_W'] = float(cc[1][cc[0].index('Design Coil Load [W]')])
    except (KeyError, ValueError, IndexError):
        pass
    hg = get(T, 'Sensible Heat Gain Summary', 'Annual Building Sensible Heat Gain Components')
    tot = dict(zip(hg[0], hg[-1]))
    for k_out, k_in in [('gain_people_GJ', 'People Sensible Heat Addition [GJ]'),
                        ('gain_lights_GJ', 'Lights Sensible Heat Addition [GJ]'),
                        ('gain_equip_GJ', 'Equipment Sensible Heat Addition [GJ]'),
                        ('gain_window_GJ', 'Window Heat Addition [GJ]'),
                        ('loss_window_GJ', 'Window Heat Removal [GJ]'),
                        ('gain_infil_GJ', 'Infiltration Heat Addition [GJ]'),
                        ('loss_infil_GJ', 'Infiltration Heat Removal [GJ]'),
                        ('gain_opaque_GJ', 'Opaque Surface Conduction and Other Heat Addition [GJ]'),
                        ('loss_opaque_GJ', 'Opaque Surface Conduction and Other Heat Removal [GJ]'),
                        ('zone_sens_cooling_GJ', 'HVAC Terminal Unit Sensible Air Cooling [GJ]')]:
        x[k_out] = float(tot.get(k_in, 'nan'))
    return x
