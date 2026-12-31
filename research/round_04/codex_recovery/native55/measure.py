"""Do native controllers repeat inputs, and does the same declared input give the same output?
Precedent sources: same object earlier; any earlier object; earlier objects of OTHER workload families. Descriptive, one panel."""
import json, re, sys
from collections import defaultdict, Counter
R = [json.loads(l) for l in open(sys.argv[1])]
fam = lambda n: re.sub(r'^t-', '', re.sub(r'-\d{3}.*$', '', n))
J = lambda *a: json.dumps(a)
L = {'dPr': ('deployment-controller sets ReplicaSet.spec.replicas', [('object only', lambda r: J(r['own'])), ('+deployment', lambda r: J(r['own'], r['dep'])), ('+all ReplicaSets', lambda r: J(r['own'], r['dep'], r['depst'], r['sib']))]),
     'dSd': ('deployment-controller writes Deployment.status', [('object only', lambda r: J(r['own'], r['dep'][0])), ('+deployment', lambda r: J(r['own'], r['dep'])), ('+all ReplicaSets', lambda r: J(r['own'], r['dep'], r['sib']))]),
     'rSr': ('replicaset-controller writes ReplicaSet.status (reads pods, not logged)', [('object only', lambda r: J(r['own'])), ('+deployment', lambda r: J(r['own'], r['dep'])), ('+all ReplicaSets', lambda r: J(r['own'], r['dep'], r['depst'], r['sib']))])}
out = {}
for m, (title, levels) in L.items():
    W = [r for r in R if r['m'] == m]; ch = [r for r in W if r['y'] != r['y0']]
    print(f"\n{title}\n  writes {len(W)}, change the measured output {len(ch)} ({100*len(ch)/len(W):.0f}%), objects {len({r['uid'] for r in W})}, families {sorted({fam(r['name']) for r in W})}")
    for name, key in levels:
        G = defaultdict(Counter)
        for r in W: G[key(r)][J(r['y'])] += 1
        torn = {k for k, c in G.items() if len(c) > 1}
        print(f"  {name:17} distinct inputs {len(G)}, with conflicting outputs {len(torn)}; writes on them {100*sum(sum(G[k].values()) for k in torn)/len(W):.1f}%; best possible lookup {100*sum(max(c.values()) for c in G.values())/len(W):.1f}%")
        for src in ('same object', 'any earlier', 'other families'):
            seen = defaultdict(lambda: defaultdict(Counter)); s = Counter()
            for r in W:
                k = key(r); f = fam(r['name']); c = Counter()
                for g, h in seen[k].items():
                    if src == 'any earlier' or (src == 'same object' and g == r['uid']) or (src == 'other families' and g != f): c += h
                d = r['y'] != r['y0']; s['n', d] += 1
                if c: s['hit', d] += 1; un = len(c) == 1; s['unan', d] += un; s['unan ok', d] += un and J(r['y']) in c; s['mode ok', d] += c.most_common(1)[0][0] == J(r['y'])
                seen[k][r['uid'] if src == 'same object' else f][J(r['y'])] += 1
            p = lambda a, b: f"{100*a/b:.1f}%" if b else '-'
            print(f"     {src:15}", '; '.join(f"{lab}: repeated {p(s['hit', d], s['n', d])}, unanimous {p(s['unan', d], s['n', d])}, unanimous and wrong {s['unan', d]-s['unan ok', d]}/{s['unan', d]}" for d, lab in ((True, 'changing'), (False, 'unchanged'))))
