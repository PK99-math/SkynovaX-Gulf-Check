"""
Gap 3 - extra check, agreed by Pratham 13 Dec 2026 17:38, AFTER the gap 3 results (GAP3_PLAN.md section 9).
Question: how much of the near-zero film saving in the 'AC 24/7' cases (route H) comes from the ELECTRIC REHEAT in the
office air boxes? Same 4 route-H towers as gap 3 (same plug loads from gap3_calibration.csv), same 6 cities, same 4
windows; ONE change: cooling-only air boxes (vav_reheat='None', the switch already used by Day 4A study 'e').
Base sized for itself (90.1 App. G ladder); products keep the base AC (retrofit), as Day 4A and gap 3.
96 runs, resumable. Results: results/gap3_noreheat_runs.csv. Does NOT change the gap 3 verdict (NOT ROBUST).
Usage:  python3 Gap3_Measured/scripts/run_gap3_noreheat.py          (about 40-50 min on 12 cores)
        python3 Gap3_Measured/scripts/run_gap3_noreheat.py --list
"""
import os, sys, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gap3_common as g

OUT = os.path.join(g.RES, 'gap3_noreheat_runs.csv')


def jobs():
    cal = list(csv.DictReader(open(os.path.join(g.RES, 'gap3_calibration.csv'))))
    H = [r for r in cal if r['route'] == 'H']
    assert len(H) == 4, 'expected 4 route-H towers'
    J = []
    for r in H:
        tower, target, plugs = r['tower'], int(float(r['target'])), float(r['plugs_W_m2'])
        for city in g.c.CITIES:
            def p(pid):
                q = g.params(tower, city, 'today', pid, 'H', plugs)
                q['vav_reheat'] = 'None'
                return q
            base = f'g3nr_{tower}_H{target}_{city.lower()}_{g.short(g.BASE)}'
            J.append(dict(name=base, study=f'g3nr_H{target}', tower=tower, city=city, climate='today', variant='base',
                          product=g.BASE, p=p(g.BASE), size_rule=True))
            for pid in g.PRODUCTS:
                J.append(dict(name=f'g3nr_{tower}_H{target}_{city.lower()}_{g.short(pid)}', study=f'g3nr_H{target}',
                              tower=tower, city=city, climate='today', variant='product', product=pid, p=p(pid), needs=base))
    J.sort(key=lambda j: (0 if not j.get('needs') else 1))
    return J


if __name__ == '__main__':
    J = jobs()
    if '--list' in sys.argv:
        print(collections.Counter(j['study'] for j in J)); print(len(J), 'runs'); sys.exit()
    g.R.run_all(J, OUT, 'Gap 3 extra check (cooling-only air boxes)')
    print('written: Gap3_Measured/results/gap3_noreheat_runs.csv')
