"""
Day 4A step 5 - MAIN RUN (plan approved by Pratham on 11 Dec 2026: Day4_Windows/RUN_PLAN_4A.md).

Building: EXISTING office tower (Days 2-3 'existing' settings) with real glass from inputs/window_products.csv.
Every film / new-glass / future-climate run keeps the AC of the matching base run (today's weather, same tower, city
and base glass): retrofit sizing, so 'AC sized for today' (criticism R5). Daylight sensors on, no dimming.

  a  climate stress test  2 towers x 6 cities x 10 climates x (base tinted glass, + 3M Prestige 70 Exterior)
  b  real products        2 towers x 6 cities: 8 films on double TINTED glass + 2 new-glass units
                          + double CLEAR glass base + the same 8 films on it          (today's weather, TMYx)
  c  power cut            SkynovaX tower, 6 cities x (today, 2080s SSP2-4.5, 2080s SSP5-8.5) x (base, film):
                          8 h grid failure 12:00-20:00 on the hottest workday of that weather file (Day 2 method),
                          each with default and 10x room-moisture buffering (humidity is the uncertain part)
  d  chiller check        Kuwait, Riyadh, Doha x 2 towers x (today, 2080s SSP2-4.5, SSP5-8.5) x (base, film) with the
                          chiller curves extended to 55 C instead of held at their 46.11 C values
  e  air-system check     (added after the first analysis, 11 Dec 2026) part b on double TINTED glass again with
                          COOLING-ONLY VAV boxes instead of electric reheat: the reheat design (US baseline) eats part
                          of the film saving in the slender tower; Gulf offices often have no reheat. Gives a range.

Resumable: finished runs are in results/day4a_runs.csv and are skipped if you start again.
Usage:   python3 Day4_Windows/scripts/run_day4a_main.py           (about 2 h on 12 cores)
         python3 Day4_Windows/scripts/run_day4a_main.py --list    (only print the job list)
"""
import os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day4_common as c
import day4_runner as R
import build_tower_model as btm

OUT = os.path.join(c.RESULTS, 'day4a_runs.csv')
TOWERS = ('skynovax', 'slender_glass')
STRESS_FILM = 'PR70X'                       # pre-registered (RUN_PLAN_4A.md)
FILMS = ('PR70', 'PR70X', 'PR40X', 'CER40', 'NV25', 'SP18', 'CC75', 'S15X')
NEW_GLASS = ('new_glass__SNX6227', 'new_glass__SN4023')
CHILLER_CITIES = ('Kuwait', 'Riyadh', 'Doha')
HOT_CLIMATES = ('today', 'ssp245_2080', 'ssp585_2080')
CUT_START_H, CUT_HOURS = 12, 8


def params(tower, city, climate, pid):
    p = btm.variant(tower, 'existing')
    p['timestep'] = 6
    p = c.city_params(p, city, climate)
    p.update(c.glass(pid))
    p.update(daylighting=True, daylight_dimming=False, daylight_outputs=True)
    return p


def base_name(tower, city, base, tag=''):
    return f'd4a{tag}_{tower}_{city.lower()}_today_{base}__none'


def job(study, tower, city, climate, base, prod, **extra):
    pid = f'{base}__{prod}' if not prod.startswith('new_glass') else prod
    tag = extra.pop('tag', '')
    name = f'd4a{tag}_{tower}_{city.lower()}_{climate}_{base}__{prod.replace("new_glass__", "")}'
    p = params(tower, city, climate, pid)
    p.update(extra.pop('p_extra', {}))
    j = dict(name=name, study=study, tower=tower, city=city, climate=climate,
             variant='base' if prod == 'none' else 'product', product=pid, p=p)
    ref = base_name(tower, city, base, 'e' if tag == 'e' else '')   # part e has its own base building (no reheat)
    if name != ref:
        j['needs'] = ref          # keep the AC of today's base building (retrofit sizing)
    j.update(extra)
    return j


def jobs():
    J = {}
    def add(j):
        J.setdefault(j['name'], j)          # a run shared by two parts is done once
    for tower in TOWERS:
        for city in c.CITIES:
            # b first: today's base runs are the sizing reference for everything else
            for base in ('dual_tint', 'dual_clear'):
                add(job('b_products', tower, city, 'today', base, 'none'))
                for f in FILMS:
                    add(job('b_products', tower, city, 'today', base, f))
            for g in NEW_GLASS:
                add(job('b_products', tower, city, 'today', 'dual_tint', g))
            # a: climate stress test
            for cl in c.CLIMATES:
                for prod in ('none', STRESS_FILM):
                    add(job('a_climate', tower, city, cl, 'dual_tint', prod))
            # d: chiller curves extended to 55 C
            if city in CHILLER_CITIES:
                for cl in HOT_CLIMATES:
                    for prod in ('none', STRESS_FILM):
                        add(job('d_chiller55', tower, city, cl, 'dual_tint', prod, tag='d',
                                p_extra=dict(chiller_curve_max_oat=55.0)))
    # e: cooling-only VAV boxes (no reheat), today, double tinted glass + 8 films + 2 new-glass units
    for tower in TOWERS:
        for city in c.CITIES:
            for prod in ('none',) + FILMS + NEW_GLASS:
                add(job('e_noreheat', tower, city, 'today', 'dual_tint', prod, tag='e', p_extra=dict(vav_reheat='None')))
    # c: power cut, SkynovaX tower
    for city in c.CITIES:
        for cl in HOT_CLIMATES:
            (m, d), tmax = c.hottest_workday(c.epw_path(city, cl))
            day = datetime.date(2017, m, d)
            start, end = day - datetime.timedelta(days=7), day + datetime.timedelta(days=1)
            outage = dict(month=m, day=d, start_h=CUT_START_H, hours=CUT_HOURS)
            for prod in ('none', STRESS_FILM):
                # room humidity during a cut depends on moisture soaked up by furniture and walls, which EnergyPlus
                # ignores by default: every cut is run with the default (x1) and with 10x moisture buffering (Day 2 check)
                for cap, tag in ((1.0, 'c'), (10.0, 'c10')):
                    add(job('c_powercut', 'skynovax', city, cl, 'dual_tint', prod, tag=tag,
                            p_extra=dict(outage=outage, humidity_cap_mult=cap,
                                         run_period=(start.month, start.day, end.month, end.day))))
    J = list(J.values())
    # today's base runs first, then the rest (the runner also waits for 'needs')
    J.sort(key=lambda j: (0 if not j.get('needs') else 1))
    return J


if __name__ == '__main__':
    J = jobs()
    if '--list' in sys.argv:
        import collections
        n = collections.Counter(j['study'] for j in J)
        for k in sorted(n): print(f'{k:14s} {n[k]:4d} runs')
        print(f'{"total":14s} {len(J):4d} runs')
        if '--names' in sys.argv: print('\n'.join(j['name'] for j in J))
        sys.exit()
    df = R.run_all(J, OUT, 'Day 4A main run')
    print('\nwritten: Day4_Windows/results/day4a_runs.csv')
    print('next: python3 Day4_Windows/scripts/analyse_day4a.py  (Claude will give it to you)')
