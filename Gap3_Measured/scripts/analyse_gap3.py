"""
Gap 3 step 3 - does the window saving change when the model uses as much energy as measured Gulf offices?
Compares the matched towers (results/gap3_runs.csv) with Day 4A (Day4_Windows/results/day4a_runs.csv, same tower, city,
base glass and product). Rule fixed before any run (GAP3_PLAN.md section 7): the 2.6-3.2 % headline is ROBUST if, for
Prestige 70 Exterior and Prestige 40 Exterior, |matched % saving - Day 4A % saving| <= 0.5 points in >= 90 % of the
96 comparisons. All numbers are MODELLED (EnergyPlus 26.2.0).

Writes results/gap3_comparison.csv, results/gap3_checks.csv, results/gap3_summary.csv, results/GAP3_RESULTS.md.
Usage:  python3 Gap3_Measured/scripts/analyse_gap3.py
"""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gap3_common as g

TOL_POINTS, SHARE = 0.5, 0.90


def last_ok(f):
    d = pd.read_csv(f).drop_duplicates('name', keep='last')
    return d[d.error.isna()].set_index('name')


def main():
    R3 = last_ok(os.path.join(g.RES, 'gap3_runs.csv'))
    R4 = last_ok(os.path.join(g.SKY, 'Day4_Windows', 'results', 'day4a_runs.csv'))
    cal = pd.read_csv(os.path.join(g.RES, 'gap3_calibration.csv'))
    checks = []
    # reproducibility: gap 3 code with its changes OFF must equal Day 4A
    for pid in (g.BASE, 'dual_tint__PR70X'):
        a = float(R3.loc[f'g3repro_skynovax_bahrain_today_{pid}', 'elec_kWh_total'])
        b = float(R4.loc[f'd4a_skynovax_bahrain_today_{pid}', 'elec_kWh_total'])
        checks.append(dict(check=f'reproduces Day 4A ({g.short(pid)}): electricity kWh', value=a, must_reach=f'= {b:.1f}',
                           result='PASS' if abs(a - b) <= 1e-6 * b else 'FAIL'))
    rows = []
    for _, cr in cal.iterrows():
        tower, route, target = cr.tower, cr.route, int(cr.target)
        for city in g.c.CITIES:
            nb = f'g3_{tower}_{route}{target}_{city.lower()}_{g.short(g.BASE)}'
            nb4 = f'd4a_{tower}_{city.lower()}_today_dual_tint__{g.short(g.BASE)}'
            if nb not in R3.index or nb4 not in R4.index:
                continue
            b3, b4 = R3.loc[nb], R4.loc[nb4]
            for pid in g.PRODUCTS:
                n3 = f'g3_{tower}_{route}{target}_{city.lower()}_{g.short(pid)}'
                n4 = f'd4a_{tower}_{city.lower()}_today_dual_tint__{g.short(pid)}'
                if n3 not in R3.index or n4 not in R4.index:
                    continue
                s3 = 100 * (b3.elec_kWh_total - R3.loc[n3, 'elec_kWh_total']) / b3.elec_kWh_total
                s4 = 100 * (b4.elec_kWh_total - R4.loc[n4, 'elec_kWh_total']) / b4.elec_kWh_total
                k3 = (b3.elec_kWh_total - R3.loc[n3, 'elec_kWh_total']) / b3.floor_m2
                k4 = (b4.elec_kWh_total - R4.loc[n4, 'elec_kWh_total']) / b4.floor_m2
                rows.append(dict(tower=tower, route=route, target=target, plugs_W_m2=cr.plugs_W_m2, calibration=cr.status,
                                 city=city, product=g.short(pid), EUI_matched=g.eui(b3), EUI_day4a=g.eui(b4),
                                 saving_pct_matched=s3, saving_pct_day4a=s4, delta_pct_points=s3 - s4,
                                 saving_kWh_m2_matched=k3, saving_kWh_m2_day4a=k4,
                                 unmet_base_matched_h=float(b3.unmet_occ_cooling_h), cool_sizing_matched=float(b3.cool_sizing)))
    C = pd.DataFrame(rows); C.to_csv(os.path.join(g.RES, 'gap3_comparison.csv'), index=False)
    H = C[C['product'].isin([g.short(x) for x in g.HEADLINE_FILMS])]
    share = float((H.delta_pct_points.abs() <= TOL_POINTS).mean()) if len(H) else float('nan')
    checks.append(dict(check='calibration cases matched within +/-5 %', value=int((cal.status == 'matched').sum()),
                       must_reach='8 of 8', result='PASS' if (cal.status == 'matched').all() else 'PARTLY (see gap3_calibration.csv)'))
    checks.append(dict(check='headline comparisons available', value=len(H), must_reach='96', result='PASS' if len(H) == 96 else 'FAIL'))
    checks.append(dict(check='ROBUST rule: share of headline comparisons within +/-0.5 points', value=share,
                       must_reach='>= 0.90', result='ROBUST' if share >= SHARE else 'NOT ROBUST -> report the matched range'))
    K = pd.DataFrame(checks); K.to_csv(os.path.join(g.RES, 'gap3_checks.csv'), index=False)
    S = C.groupby(['product', 'tower', 'route', 'target']).agg(
        EUI_matched_median=('EUI_matched', 'median'), saving_pct_matched_median=('saving_pct_matched', 'median'),
        saving_pct_matched_min=('saving_pct_matched', 'min'), saving_pct_matched_max=('saving_pct_matched', 'max'),
        saving_pct_day4a_median=('saving_pct_day4a', 'median'), delta_median=('delta_pct_points', 'median'),
        delta_min=('delta_pct_points', 'min'), delta_max=('delta_pct_points', 'max'),
        kWh_m2_matched_median=('saving_kWh_m2_matched', 'median'), kWh_m2_day4a_median=('saving_kWh_m2_day4a', 'median')).reset_index()
    S.to_csv(os.path.join(g.RES, 'gap3_summary.csv'), index=False)
    md = ['# Gap 3 - window saving in towers matched to measured Gulf office energy use (written by analyse_gap3.py)', '',
          'All numbers MODELLED (EnergyPlus 26.2.0). Level matching to yearly totals only - not an ASHRAE Guideline 14 calibration.',
          'Plan and decisions: GAP3_PLAN.md. Every number below is in the csv named in the heading.', '',
          '## Calibration (gap3_calibration.csv)', g.c.md_table(cal, digits=2), '',
          '## Checks (gap3_checks.csv)', g.c.md_table(K, digits=3), '',
          '## Summary over the 6 cities (gap3_summary.csv)', g.c.md_table(S, digits=2), '']
    open(os.path.join(g.RES, 'GAP3_RESULTS.md'), 'w').write('\n'.join(md) + '\n')
    print(K.to_string(index=False)); print('written: Gap3_Measured/results/GAP3_RESULTS.md')


if __name__ == '__main__':
    main()
