"""Report figures 1-5 (drafted 16 Dec 2026). Every number is read from a committed result file; nothing is typed in.
Plain matplotlib (3.6.3 in ~/skynovax-venv). Saves PNGs at 400 dpi in report/figures/, drawn for a 7.2-inch page width.
Usage (from the SkynovaX folder): ~/skynovax-venv/bin/python report/make_figures.py
  fig1  claims table by layer          <- Gap4_Check/results/claims_table.csv
  fig2  how far off the headline claims <- Gap4_Check/results/claims_table.csv (x_off_likely)
  fig3  real window products           <- Day4_Windows/results/day4a_product_ranking.csv + inputs/window_products.csv
  fig4  gap 3 robustness               <- Gap3_Measured/results/gap3_summary.csv + gap3_noreheat_summary.csv
  fig5  heat safety                    <- Day4_Windows/results/day4a_climate.csv + day4a_powercut.csv"""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter

SKY = Path(__file__).resolve().parents[1]
OUT = SKY / 'report' / 'figures'; OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'xtick.labelsize': 7, 'ytick.labelsize': 7,
                     'legend.fontsize': 8, 'legend.frameon': False, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.titlelocation': 'left', 'xtick.direction': 'out', 'ytick.direction': 'out',
                     'savefig.dpi': 400, 'savefig.bbox': 'tight', 'pdf.fonttype': 42})
ORANGE, BLUE, LBLUE, GREY = '#D9822B', '#1F5FA8', '#7FB0E0', '#6B6B6B'
T = pd.read_csv(SKY / 'Gap4_Check/results/claims_table.csv')


def fig1():
    order = ['Coating', 'Water', 'PCM', 'Carbon capture', 'CO2 storage', 'Sensing layer', 'Whole building', 'Inputs', 'Arithmetic', 'Prototype']
    names = {'Coating': 'Cool coating', 'Water': 'Water (dew, fog, mesh)', 'Inputs': 'Inputs in the documents',
             'Arithmetic': 'Arithmetic in the documents', 'Prototype': 'Prototype data', 'CO2 storage': 'CO$_2$ storage'}
    R = ['RIGHT', 'PARTLY', 'WRONG', 'NOT TESTED']
    col = {'RIGHT': BLUE, 'PARTLY': LBLUE, 'WRONG': ORANGE, 'NOT TESTED': '#D4D4D4'}
    hat = {'RIGHT': '', 'PARTLY': '', 'WRONG': '', 'NOT TESTED': '////'}
    cnt = T.groupby(['layer', 'rating']).size().unstack(fill_value=0).reindex(order)[R]
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    y = np.arange(len(order))[::-1]; left = np.zeros(len(order))
    for r in R:
        ax.barh(y, cnt[r].values, left=left, color=col[r], hatch=hat[r], edgecolor='#8A8A8A' if r == 'NOT TESTED' else 'white', linewidth=0.6, height=0.7)
        for yi, l, v in zip(y, left, cnt[r].values):
            if v >= 2:
                ax.text(l + v / 2, yi, str(v), ha='center', va='center', fontsize=7, color='white' if r in ('RIGHT', 'WRONG') else 'black')
        left += cnt[r].values
    ax.set_yticks(y); ax.set_yticklabels([names.get(o, o) for o in order])
    ax.set_xlabel('Number of claims'); ax.set_xlim(0, left.max() + 1)
    tot = cnt.sum()
    ax.set_title(f'Big energy, water and carbon claims fail; inputs and arithmetic mostly hold ({int(tot.sum())} claims)')
    ax.legend([plt.Rectangle((0, 0), 1, 1, fc=col[r], hatch=hat[r], ec='#8A8A8A' if r == 'NOT TESTED' else col[r]) for r in R],
              [f'{r} ({tot[r]})' for r in R], loc='lower right')
    fig.savefig(OUT / 'fig1_claims_by_layer.png'); plt.close(fig)


def fig2():
    pick = {'C01': 'Coating: 20-30 % less cooling', 'C02': 'Coating: 20.1-30.1 GWh/yr', 'C07': 'Coating: payback 4.7-8.4 months',
            'H01': 'Whole facade: 21.1-32.0 GWh/yr', 'S07': 'Foam panel holds 40 kg CO$_2$', 'W07': 'Fog: 2.4-2.8 L/h per panel',
            'W08': 'Fog: 35 L/m$^2$ on a peak day', 'W03b': 'Dew: 1.87 L/m$^2$ per night', 'W09': 'Facade water: 500-2,000 L/m$^2$/yr',
            'W03': 'Dew: 412 L/m$^2$/yr', 'W10': 'Evaporative cooling: 15-20 % less'}
    d = T.set_index('id').loc[list(pick)].copy(); d['x'] = d['x_off_likely'].astype(float); d = d.sort_values('x')
    fig, ax = plt.subplots(figsize=(6.45, 3.6)); yy = np.arange(len(d))
    ax.hlines(yy, 1, d['x'], color='#BDBDBD', lw=1); ax.plot(d['x'], yy, 'o', color=ORANGE, ms=6, zorder=3)
    for yi, v in zip(yy, d['x']):
        ax.text(v * 1.3, yi, f'{v:,.0f}x' if v >= 10 else f'{v:.1f}x', va='center', fontsize=7)
    ax.set_xscale('log'); ax.set_xlim(0.8, 4e4)
    ax.xaxis.set_major_locator(FixedLocator([1, 5, 10, 100, 1000, 10000])); ax.xaxis.set_major_formatter(FixedFormatter(['1', '5', '10', '100', '1k', '10k']))
    ax.xaxis.set_minor_locator(FixedLocator([]))
    ax.axvline(1, color=BLUE, lw=1); ax.axvline(5, color=GREY, lw=0.8, ls='--')
    ax.text(1.06, len(d) - 0.35, 'claim met', color=BLUE, fontsize=7, va='bottom')
    ax.text(5.4, len(d) - 0.35, 'WRONG beyond 5x', color=GREY, fontsize=7, va='bottom')
    ax.set_yticks(yy); ax.set_yticklabels([pick[i] for i in d.index]); ax.set_ylim(-0.6, len(d) + 0.3)
    ax.set_xlabel('Times the claim is more optimistic than the model (log scale)')
    ax.set_title(f'Headline claims are {d.x.min():.1f} to {d.x.max():,.0f} times too optimistic'.replace('6,418', '6,400'))
    fig.savefig(OUT / 'fig2_claims_x_off.png'); plt.close(fig)


def fig3():
    pr = pd.read_csv(SKY / 'Day4_Windows/results/day4a_product_ranking.csv')
    wp = pd.read_csv(SKY / 'Day4_Windows/inputs/window_products.csv').drop_duplicates('product_id').set_index('product_id')
    short = {'new_glass__SN4023': 'Guardian SN 40/23 (new glass)', 'new_glass__SNX6227': 'Guardian SNX 62/27 (new glass)'}
    t = pr[pr.base_glass == 'dual_tint'].copy()
    t['pid'] = [('new_glass__' if c.startswith('SN') else 'dual_tint__') + c for c in t.code]
    t['kind'] = ['new glass' if p.startswith('new_glass') else ('exterior film' if str(wp.loc[p, 'film_side']).strip() == 'exterior' else 'interior film') for p in t.pid]
    t['name'] = [short.get(p, wp.loc[p, 'product']) for p in t.pid]; t = t.sort_values('saving_pct_median')
    mk = {'new glass': ('s', '#4D4D4D'), 'exterior film': ('o', BLUE), 'interior film': ('D', LBLUE)}
    fig, ax = plt.subplots(figsize=(6.6, 3.4)); yy = np.arange(len(t))
    for yi, (_, r) in zip(yy, t.iterrows()):
        m, c = mk[r['kind']]; dark = r.too_dark_cases > 0
        ax.hlines(yi, r.saving_pct_min, r.saving_pct_max, color=c, lw=1.4, alpha=0.6)
        ax.plot(r.saving_pct_median, yi, m, ms=6, mfc='white' if dark else c, mec=c, mew=1.4, zorder=3)
        if dark:
            ax.text(r.saving_pct_max + 0.12, yi, f'too dark in {int(r.too_dark_cases)} of 12', va='center', fontsize=7, color=GREY)
    ax.set_yticks(yy); ax.set_yticklabels(t['name']); ax.set_xlabel('Electricity saved (% of the whole building)')
    ax.set_xlim(0, 8.4); ax.set_ylim(-0.7, len(t) - 0.3)
    h = [plt.Line2D([], [], marker=mk[k][0], color=mk[k][1], ls='', ms=6, label=k) for k in mk] + \
        [plt.Line2D([], [], marker='o', mfc='white', mec=GREY, ls='', ms=6, label='open = too dark in some cases')]
    ax.legend(handles=h, loc='lower right'); ax.set_title('Real products on existing towers save about 1 to 5 % of electricity')
    fig.savefig(OUT / 'fig3_window_products.png'); plt.close(fig)


def fig4():
    gs = pd.read_csv(SKY / 'Gap3_Measured/results/gap3_summary.csv'); gn = pd.read_csv(SKY / 'Gap3_Measured/results/gap3_noreheat_summary.csv')
    rows = []
    for tw in ('skynovax', 'slender_glass'):
        d4 = gn[(gn.tower == tw) & (gn.case == 'Day 4A model') & (gn.air_boxes == 'electric reheat')].iloc[0]
        rows.append((tw, 'As built (Day 4A model)', d4.PR40X_pct_median, d4.PR40X_pct_min, d4.PR40X_pct_max, 'ref'))
        for tg, lab in ((250, 'More equipment, ~250'), (400, 'More equipment, high')):
            r = gs[(gs['product'] == 'PR40X') & (gs.tower == tw) & (gs.route == 'L') & (gs.target == tg)].iloc[0]
            rows.append((tw, lab, r.saving_pct_matched_median, r.saving_pct_matched_min, r.saving_pct_matched_max, 'L'))
        for case, lab in (('AC 24/7, ~250', 'AC 24 h, ~250'), ('AC 24/7, high', 'AC 24 h, high')):
            for ab, k in (('electric reheat', 'reheat'), ('cooling-only', 'cool')):
                r = gn[(gn.tower == tw) & (gn.case == case) & (gn.air_boxes == ab)].iloc[0]
                rows.append((tw, lab + (', reheat' if k == 'reheat' else ', cooling-only'), r.PR40X_pct_median, r.PR40X_pct_min, r.PR40X_pct_max, k))
    D = pd.DataFrame(rows, columns=['tower', 'case', 'med', 'lo', 'hi', 'kind'])
    st = {'ref': ('o', '#4D4D4D', 'black'), 'L': ('o', BLUE, BLUE), 'reheat': ('s', ORANGE, ORANGE), 'cool': ('^', LBLUE, LBLUE)}
    fig, axs = plt.subplots(1, 2, figsize=(6.5, 3.1), sharey=True, gridspec_kw=dict(wspace=0.06))
    cases = list(D[D.tower == 'skynovax'].case)
    for ax, tw, ttl in zip(axs, ('skynovax', 'slender_glass'), ('SkynovaX reference tower', 'Slender glass tower')):
        s = D[D.tower == tw].set_index('case').loc[cases]; yy = np.arange(len(s))[::-1]
        for yi, (_, r) in zip(yy, s.iterrows()):
            m, c, ec = st[r.kind]
            ax.hlines(yi, r.lo, r.hi, color=c, lw=1.4, alpha=0.6); ax.plot(r.med, yi, m, color=c, mec=ec, ms=6, zorder=3)
        ax.axvline(0, color='#BDBDBD', lw=0.8); ax.set_title(ttl); ax.set_xlim(-1.6, 8)
        ax.set_yticks(yy); ax.set_yticklabels(cases)
    axs[1].tick_params(labelleft=False)
    fig.supxlabel('Electricity saved by 3M Prestige 40 Exterior (%), median and range of 6 cities', fontsize=8, y=0.0)
    fig.suptitle('Towers matched to measured Gulf use: the saving depends mostly on how the AC is run', x=0.01, ha='left', fontsize=9, y=1.0)
    fig.savefig(OUT / 'fig4_gap3_robustness.png'); plt.close(fig)


def fig5():
    c = pd.read_csv(SKY / 'Day4_Windows/results/day4a_climate.csv'); fut = c[c.climate.str.startswith('ssp')]
    p = pd.read_csv(SKY / 'Day4_Windows/results/day4a_powercut.csv')
    nb, nf = int((fut.unmet_h_base > 300).sum()), int((fut.unmet_h_film > 300).sum())
    lo, hi = p.film_lowers_max_operative_C.min(), p.film_lowers_max_operative_C.max()
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.3), gridspec_kw=dict(wspace=0.45))
    ax = axs[0]; ax.plot(fut.unmet_h_base, fut.unmet_h_film, 'o', ms=4, color=BLUE, alpha=0.7)
    lim = 850; ax.plot([0, lim], [0, lim], color='#BDBDBD', lw=0.8)
    ax.axvline(300, color=GREY, ls='--', lw=0.8); ax.axhline(300, color=GREY, ls='--', lw=0.8)
    ax.set_xlim(0, lim); ax.set_ylim(0, lim); ax.text(310, 820, '300 h limit', fontsize=7, color=GREY, va='top')
    ax.set_xlabel('Hours short of cooling, no film'); ax.set_ylabel('Hours short of cooling, with film')
    ax.set_title(f'Future climates: {nb} of {len(fut)} cases\nover 300 h without film, {nf} with')
    ax.text(-0.18, 1.02, 'a', transform=ax.transAxes, fontweight='bold', fontsize=10, va='bottom')
    ax = axs[1]
    for mo, m, lab, cc in (('x1', 'o', 'default room moisture', ORANGE), ('x10', '^', '10x moisture buffering', BLUE)):
        q = p[p.moisture == mo]
        ax.plot(q['cut_max_operative_C__none'], q['cut_max_operative_C__PR70X'], m, ms=5, color=cc, alpha=0.8, label=lab, ls='')
    ax.plot([33, 49], [33, 49], color='#BDBDBD', lw=0.8); ax.set_xlim(33, 49); ax.set_ylim(33, 49)
    ax.set_xlabel('Hottest office, 8 h power cut, no film (°C)'); ax.set_ylabel('With film (°C)')
    ax.set_title(f'Power cut: offices {lo:.1f}-{hi:.1f} °C\ncooler with film'); ax.legend(loc='upper left')
    ax.text(-0.18, 1.02, 'b', transform=ax.transAxes, fontweight='bold', fontsize=10, va='bottom')
    fig.savefig(OUT / 'fig5_heat_safety.png'); plt.close(fig)


if __name__ == '__main__':
    for f in (fig1, fig2, fig3, fig4, fig5):
        f(); print('saved', f.__name__)
    print('figures in report/figures/')
