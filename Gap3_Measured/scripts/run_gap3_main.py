"""
Gap 3 step 2 - the window products on the matched towers (GAP3_PLAN.md section 3).

Reads results/gap3_calibration.csv (8 matched towers = 2 towers x 2 routes x 2 targets). For each: 6 cities x
(double tinted base; 3M Prestige 70 Exterior; 3M Prestige 40 Exterior; Guardian SN 40/23 new glass), today's weather.
Base sized for itself (90.1 App. G ladder); products keep the base AC (retrofit), as Day 4A.
Plus a reproducibility check: 2 runs with the gap 3 changes OFF must equal Day 4A (SkynovaX tower, Bahrain, base + PR70X).
Resumable. Results: results/gap3_runs.csv.
Usage:  python3 Gap3_Measured/scripts/run_gap3_main.py          (about 1 h on 12 cores)
        python3 Gap3_Measured/scripts/run_gap3_main.py --list
"""
import os, sys, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gap3_common as g

OUT = os.path.join(g.RES, 'gap3_runs.csv')


def jobs():
    cal = list(csv.DictReader(open(os.path.join(g.RES, 'gap3_calibration.csv'))))
    assert len(cal) == 8 and not any(r['status'].startswith('ERROR') for r in cal), 'calibration not complete'
    J = []
    # reproducibility check: identical inputs to Day 4A (no sizing ladder, as in Day 4A)
    p0 = g.params('skynovax', 'Bahrain', 'today', g.BASE, 'L', 10.76)
    p0.pop('hvac_always_on')
    rb = 'g3repro_skynovax_bahrain_today_dual_tint__none'
    J.append(dict(name=rb, study='g3_repro', tower='skynovax', city='Bahrain', climate='today', variant='base', product=g.BASE, p=p0))
    p1 = g.params('skynovax', 'Bahrain', 'today', 'dual_tint__PR70X', 'L', 10.76); p1.pop('hvac_always_on')
    J.append(dict(name='g3repro_skynovax_bahrain_today_dual_tint__PR70X', study='g3_repro', tower='skynovax', city='Bahrain',
                  climate='today', variant='product', product='dual_tint__PR70X', p=p1, needs=rb))
    for r in cal:
        tower, route, target, plugs = r['tower'], r['route'], int(float(r['target'])), float(r['plugs_W_m2'])
        for city in g.c.CITIES:
            base = f'g3_{tower}_{route}{target}_{city.lower()}_{g.short(g.BASE)}'
            J.append(dict(name=base, study=f'g3_{route}{target}', tower=tower, city=city, climate='today', variant='base',
                          product=g.BASE, p=g.params(tower, city, 'today', g.BASE, route, plugs), size_rule=True))
            for pid in g.PRODUCTS:
                J.append(dict(name=f'g3_{tower}_{route}{target}_{city.lower()}_{g.short(pid)}', study=f'g3_{route}{target}',
                              tower=tower, city=city, climate='today', variant='product', product=pid,
                              p=g.params(tower, city, 'today', pid, route, plugs), needs=base))
    J.sort(key=lambda j: (0 if not j.get('needs') else 1))
    return J


if __name__ == '__main__':
    J = jobs()
    if '--list' in sys.argv:
        print(collections.Counter(j['study'] for j in J)); print(len(J), 'runs'); sys.exit()
    g.R.run_all(J, OUT, 'Gap 3 main runs')
    print('written: Gap3_Measured/results/gap3_runs.csv')
