#!/usr/bin/env python3
"""Do the dates of the air photos explain the displaced sheets? Rule: docs/research/photo-dates-rule.md."""
import contextlib, csv, io, sys
from collections import defaultdict
import numpy as np
from scipy.stats import fisher_exact, hypergeom
sys.argv = sys.argv[:1]
with contextlib.redirect_stdout(io.StringIO()):
    import region as R
C = {r['sheet']: r for r in csv.DictReader(open('work/photo-dates-100k/classes.tsv'), delimiter='\t')}
q = defaultdict(list)
for i, r in C.items():
    q[('south' if R.S(i) else 'else', r['class'])].append(i)
    q[('south' if R.S(i) else 'else', r['class'] + ' ' + r['kind'])].append(i)
tab = {}
for k, v in sorted(q.items()):
    e = [float(R.T[i]['error_m']) for i in v if i in R.M]
    tab[k] = (sum(i in R.far for i in v), len(e))
    print(f"{k[0]:6}{k[1]:15} records {len(v):3} measured {len(e):3} over 600 m {tab[k][0]:3} median {round(np.median(e)) if e else '-'}")
strata = []
for a in ('south', 'else'):
    (o, no), (n, nn) = tab.get((a, 'old'), (0, 0)), tab.get((a, 'new'), (0, 0))
    print(a, f"old {o}/{no} new {n}/{nn}", 'Fisher p', fisher_exact([[o, no - o], [n, nn - n]])[1] if no and nn else None)
    strata.append((o, no, n, nn))
# exact test stratified by area: distribution of the total far among old, margins fixed in each area
d = np.array([1.0]); lo = 0; obs = 0
for o, no, n, nn in strata:
    s = np.arange(0, no + 1); d = np.convolve(d, hypergeom.pmf(s, no + nn, o + n, no)); obs += o
print('stratified exact p (two-sided)', d[d <= d[obs] * (1 + 1e-9)].sum())
print('old:', {a: sorted(R.T[i]['country'] if 'country' in R.T[i] else '' for i in q[(a, 'old')])[:1] for a in ('south', 'else')})
for i in q[('else', 'old')]: print('else old', R.N.name[i], R.T[i].get('error_m'))
for i in q[('south', 'new')]: print('south new', R.N.name[i], R.T[i].get('error_m'))
