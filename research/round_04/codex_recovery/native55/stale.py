"""Is a disagreement a wrong function or a late read? Fixed public formula, evaluated on the state h logged versions back.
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
rng = random.Random(55); us = sorted(Dv)
for kind in ('intent', 'status'):
    S = [w for w in W if w[0] == kind]; print(kind, 'changing writes', len(S))
    for h in (0, 1, 2, 3, 5):
        ok = size = pl = 0
        for _, u, nd, nr, y, g in S:
            P = set()
            if kind == 'intent': P = {v['n'] for v in Dv[u][max(0, nd-1-h):nd]}; q = rng.choice(us); Q = {v['n'] for v in Dv[q][-1-h:]}|{Dv[u][nd-1]['n']}
            else:
                d = next((v for v in Dv[u][:nd] if v['g'] == g), Dv[u][nd-1])       # the version it reports having observed
                P = {formula(d, z) for z in Rv[u][max(0, nr-1-h):nr]}; q = rng.choice(us); Q = {formula(d, z) for z in Rv[q][-1-h:]}|{formula(d, Rv[u][nr-1])}
            ok += y in P; size += len(P); pl += y in Q
        print(f"   read up to {h} versions late: explains {ok}/{len(S)} ({100*ok/len(S):.2f}%), mean possible outputs {size/len(S):.2f}; placebo window {100*pl/len(S):.2f}%")
