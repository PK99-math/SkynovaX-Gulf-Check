"""R5: claims-table totals, W13a-c/W15 vs mesh_ratings.csv, CLAIMS_TABLE.md vs claims_table.csv,
re-run vs committed results (pass the folder of the committed copy as argv[1] and the re-run copy as argv[2])."""
import pandas as pd, re, sys, os, filecmp
ROOT = os.environ.get('SKY', '/tmp/rv')
t = pd.read_csv(os.path.join(ROOT, 'Gap4_Check/results/claims_table.csv'))
print('rows', len(t), dict(t['rating'].value_counts()))
mr = pd.read_csv(os.path.join(ROOT, 'Gap4_Check/mesh_exposure/results/mesh_ratings.csv')).set_index('row')
for rid in ['W13a', 'W13b', 'W13c', 'W15']:
    r = t[t.id == rid].iloc[0]
    print(rid, 'rating match:', r.rating == mr.loc[rid, 'rating'], '| reason starts with mesh reason:', str(r.working_and_reason).startswith(mr.loc[rid, 'reason']), '| evidence_type:', r.evidence_type)
md = {}
for l in open(os.path.join(ROOT, 'Gap4_Check/results/CLAIMS_TABLE.md')):
    m = re.search(r'\*\*Totals \((\d+) rows\):\*\*(.*)', l)
    if m: print('CLAIMS_TABLE.md totals:', m.group(1), m.group(2).strip())
    if l.startswith('| ') and '**' in l:
        c = [x.strip() for x in l.split('|')]; md[c[1]] = re.search(r'\*\*(.+?)\*\*', l).group(1)
tt = t.set_index('id')
print('md rows', len(md), '; differences md vs csv:', [(k, v, tt.loc[k, 'rating']) for k, v in md.items() if k in tt.index and tt.loc[k, 'rating'] != v],
      '; md-only:', [k for k in md if k not in tt.index], '; csv-only:', [k for k in tt.index if k not in md])
if len(sys.argv) == 3:
    a, b = sys.argv[1], sys.argv[2]
    for f in sorted(os.listdir(a)):
        if f.endswith('.csv') or f.endswith('.md'):
            print(('SAME ' if filecmp.cmp(os.path.join(a, f), os.path.join(b, f), shallow=False) else 'DIFF ') + f)
