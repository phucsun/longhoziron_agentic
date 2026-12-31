"""Development-seed power for the paired sign test; also live/offline agreement if a panel is given."""
import sys, json, math, glob
from env53 import *; from bridge import METHODS
def p2(w, l): n = w+l; return 1. if not n else min(1., 2*sum(math.comb(n, i) for i in range(min(w, l)+1))/2**n)
if len(sys.argv) > 2:
    C = {c['case']: c for c in json.load(open(sys.argv[1]))}; bad = n = 0
    for fn in glob.glob(sys.argv[2]+'.[0-9]*.jsonl'):
        for r in map(json.loads, open(fn)):
            o = simulate(C[r['case']], METHODS[r['method']]); n += 1
            if any(o[k] != r[k] for k in ('success', 'exact', 'harm', 'abstain', 'reads')): bad += 1; print('differs', r['case'], r['method'], {k: (o[k], r[k]) for k in ('success', 'exact', 'harm', 'abstain', 'reads')})
    print('live vs offline core:', n-bad, '/', n)
else:
    for n in (24, 40, 60):
        res = {b: [] for b in ('semantic51', 'owner', 'direct24_owner', 'three_way')}
        for s in range(100):
            C = generate(f'power{s}', n, LOCKED); U = [simulate(c, METHODS['unified'])['success'] for c in C]
            for b in res:
                d = [u-simulate(c, METHODS[b])['success'] for u, c in zip(U, C)]; res[b].append((p2(d.count(1), d.count(-1)) < .0125, sum(d)/len(d)))
        print('n/stratum', n, {b: (f'power {sum(x[0] for x in v)/100:.2f}', f'diff {sum(x[1] for x in v)/100:.3f}') for b, v in res.items()})
