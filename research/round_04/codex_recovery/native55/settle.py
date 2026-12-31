"""Same declared root input -> same outcome, per write versus after the controllers fall quiet?
Segment = from one external change of a Deployment spec to the next external change/delete. Outcome = last logged values in the segment.
Quiet time (gap from the last controller write to the segment end) is not derived from the outcome. Also: conflicts among changing writes, by source."""
import gzip, json, re, sys
from collections import Counter, defaultdict
from datetime import datetime
ts = lambda s: datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()
fam = lambda n: re.sub(r'^t-', '', re.sub(r'-\d{3}.*$', '', n))
own = lambda o: next((r['uid'] for r in o['metadata'].get('ownerReferences', []) if r['kind'] == 'Deployment'), None)
def sp(o): u = o['spec'].get('strategy', {}).get('rollingUpdate') or {}; return [o['spec'].get('replicas'), o['spec'].get('strategy', {}).get('type'), u.get('maxSurge'), u.get('maxUnavailable'), bool(o['spec'].get('paused'))]
def tm(o): t = json.loads(json.dumps(o['spec']['template'])); t['metadata'].get('labels', {}).pop('pod-template-hash', None); t['metadata'].pop('creationTimestamp', None); return json.dumps(t, sort_keys=True)
D, RS, seg, done, U = {}, defaultdict(dict), {}, [], {}
def close(u, t, why):
    s = seg.pop(u, None)
    if not s: return
    d = D[u]; T = tm(d); new = sum(r['spec'].get('replicas') or 0 for r in RS[u].values() if tm(r) == T); old = sum(r['spec'].get('replicas') or 0 for r in RS[u].values() if tm(r) != T); st = d.get('status', {})
    done.append(dict(fam=fam(d['metadata']['name']), x=json.dumps([sp(d), s['start']]), root=json.dumps(sp(d)), quiet=t-s['last'], n=s['n'], why=why,
        intent=(new, old), status=(st.get('replicas', 0), st.get('updatedReplicas', 0), st.get('unavailableReplicas', 0), d['metadata']['generation']-st.get('observedGeneration', 0)), ready=st.get('readyReplicas', 0)))
with gzip.open(sys.argv[1], 'rt') as f:
    for l in f:
        if '"responseObject"' not in l: continue
        e = json.loads(l); r = e['objectRef']; k = r.get('resource'); o = e.get('responseObject') or {}
        if k not in ('deployments', 'replicasets') or e.get('responseStatus', {}).get('code', 0) >= 300: continue
        t = ts(e['requestReceivedTimestamp']); native = e['user']['username'].endswith(('deployment-controller', 'replicaset-controller')); q = (k, r['namespace'], r.get('name'))
        if e['verb'] == 'delete':
            u = U.pop(q, None)
            if k == 'deployments' and u: close(u, t, 'delete')
            continue
        if 'spec' not in o: continue
        u = o['metadata']['uid']
        if k == 'replicasets': u = own(o); RS[u][o['metadata']['name']] = o
        else:
            U[('deployments', r['namespace'], o['metadata']['name'])] = u; prev = D.get(u)
            if not native and (prev is None or prev['spec'] != o['spec']):
                close(u, t, 'external'); D[u] = o; T = tm(o); n = [sorted((x['spec'].get('replicas') or 0) for x in RS[u].values() if (tm(x) == T) == b) for b in (True, False)]
                seg[u] = dict(start=n, last=t, n=0); continue
            D[u] = o
        if native and u in seg: seg[u]['last'] = t; seg[u]['n'] += 1
print('segments', len(done), 'families', len({s['fam'] for s in done}), 'with >=1 controller write', sum(s['n'] > 0 for s in done), Counter(s['why'] for s in done))
A = [s for s in done if s['n']]
print('quiet-time quantiles (s)', [round(sorted(s['quiet'] for s in A)[int(q*(len(A)-1))], 2) for q in (.1, .25, .5, .75, .9, 1)])
for field in ('intent', 'status', 'ready'):
    for lo in (-1, .1, .3, 1, 2):
        S = [s for s in A if s['quiet'] > lo]; G = defaultdict(Counter); F = defaultdict(lambda: defaultdict(Counter))
        for s in S: G[s['root']][s[field]] += 1; F[s['root']][s['fam']][s[field]] += 1
        mino = sum(sum(c.values())-max(c.values()) for c in G.values()); hit = ok = 0
        for s in S:
            c = sum((h for g, h in F[s['root']].items() if g != s['fam']), Counter())
            if c: hit += 1; ok += c.most_common(1)[0][0] == s[field]
        if S: print(f"{field:7} quiet>{lo:4}: segments {len(S):5} families {len({s['fam'] for s in S})} root inputs {len(G)}, conflicting {sum(len(c) > 1 for c in G.values())}, minority {mino} ({100*mino/len(S):.2f}%); precedent from other families: covers {100*hit/len(S):.1f}%, right {100*ok/max(hit,1):.2f}%")
G = defaultdict(Counter)
for s in A:
    if s['quiet'] > .3: G[s['root']][s['intent']] += 1
print({k: dict(c) for k, c in G.items() if len(c) > 1})
