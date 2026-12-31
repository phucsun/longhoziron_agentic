"""Stronger placebos for stale.py, per family, and how far the log pins down the lag. Is a disagreement a wrong function or a late read? Fixed public formula, evaluated on the state h logged versions back.
Placebo: the same number of versions taken from another object with the same desired count path length (shows what a free window buys)."""
import gzip, json, sys, random
from collections import Counter, defaultdict
own = lambda o: next((r['uid'] for r in o['metadata'].get('ownerReferences', []) if r['kind'] == 'Deployment'), None)
def tm(o): t = json.loads(json.dumps(o['spec']['template'])); t['metadata'].get('labels', {}).pop('pod-template-hash', None); t['metadata'].pop('creationTimestamp', None); return json.dumps(t, sort_keys=True)
def slim(o): s = o.get('status', {}); return dict(n=o['spec'].get('replicas') or 0, r=s.get('replicas', 0), rd=s.get('readyReplicas', 0), av=s.get('availableReplicas', 0), t=tm(o))
def formula(d, rs):                                       # deployment-controller calculateStatus, replica counts only
    A = rs.values(); av = sum(x['av'] for x in A); return (sum(x['r'] for x in A), sum(x['r'] for x in A if x['t'] == d['t']), sum(x['rd'] for x in A), av, max(0, sum(x['n'] for x in A)-av))
out = lambda o: tuple(o.get('status', {}).get(k, 0) for k in ('replicas', 'updatedReplicas', 'readyReplicas', 'availableReplicas', 'unavailableReplicas'))
Dv, Rv, last, W = defaultdict(list), defaultdict(lambda: [{}]), {}, []
with gzip.open(sys.argv[1], 'rt') as f:
    for l in f:
        if '"responseObject"' not in l: continue
        e = json.loads(l); r = e['objectRef']; k = r.get('resource'); o = e.get('responseObject') or {}
        if k not in ('deployments', 'replicasets') or e.get('responseStatus', {}).get('code', 0) >= 300 or 'spec' not in o or e['verb'] == 'delete': continue
        u = o['metadata']['uid'] if k == 'deployments' else own(o); dc = e['user']['username'].endswith(':deployment-controller')
        old = last.get((k, o['metadata']['uid'])); last[k, o['metadata']['uid']] = o
        if dc and old and Dv[u]:
            if k == 'deployments' and r.get('subresource') == 'status' and out(o) != out(old): W.append(('status', u, len(Dv[u]), len(Rv[u]), out(o), o['status'].get('observedGeneration')))
            if k == 'replicasets' and (o['spec'].get('replicas') != old['spec'].get('replicas')): W.append(('intent', u, len(Dv[u]), len(Rv[u]), o['spec'].get('replicas'), None))
        if k == 'deployments':
            v = dict(g=o['metadata']['generation'], n=o['spec'].get('replicas'), t=tm(o))
            if not Dv[u] or Dv[u][-1] != v: Dv[u].append(v)
        else:
            z = {**Rv[u][-1], o['metadata']['name']: slim(o)}
            if z != Rv[u][-1]: Rv[u].append(z)

import re
fam = {}
with gzip.open(sys.argv[1], 'rt') as f:
    for l in f:
        if '"responseObject"' in l and '"resource":"deployments"' in l:
            o = json.loads(l).get('responseObject') or {}
            if 'spec' in o: fam[o['metadata']['uid']] = re.sub(r'^t-', '', re.sub(r'-\d{3}.*$', '', o['metadata']['name']))
S = [w for w in W if w[0] == 'status']; rng = random.Random(55); N = len(S); C = Counter(); F = defaultdict(Counter)
for _, u, nd, nr, y, g in S:
    d = next((v for v in Dv[u][:nd] if v['g'] == g), Dv[u][nd-1]); f = [formula(d, z) for z in reversed(Rv[u][:nr])]; now, true = {f[0]}, set(f[:3]); k = len(true)-1
    C['now'] += y in now; C['lag<=2'] += y in true; C['no version matches at all'] += y not in f
    C['same number of outputs from other writes'] += y in now | {rng.choice(S)[4] for _ in range(k)}
    fut = [formula(d, z) for z in Rv[u][nr:nr+2]]; C['now or next 2 versions (future)'] += y in now | set(fut)
    C['now or versions 3-4 back'] += y in now | set(f[3:5])
    m = [i for i, q in enumerate(f[:3]) if q == y]; C['lag pinned to one value'] += len(m) == 1; C['min lag', m[0] if m else None] += 1
    F[fam.get(u)]['n'] += 1; F[fam.get(u)]['now'] += y in now; F[fam.get(u)]['ok'] += y in set(f[:2])
print('status changing writes', N)
for k, v in C.items(): print('  ', k, f'{v} ({100*v/N:.2f}%)')
for k, v in sorted(F.items()): print(f"   {k:20} n {v['n']:5} now {100*v['now']/v['n']:.1f}% lag<=1 {100*v['ok']/v['n']:.2f}%")
