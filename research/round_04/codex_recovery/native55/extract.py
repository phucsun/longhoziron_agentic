"""Native controller writes from the #0053 audit log -> one compact record per write: declared state before it, and its output.
State before a write = last logged body of each object (log order). Pods are not logged with bodies."""
import gzip, json, sys, collections
S = {}; own = {}; out = open(sys.argv[2], 'w'); C = collections.Counter()
F = ('replicas', 'updatedReplicas', 'fullyLabeledReplicas', 'readyReplicas', 'availableReplicas', 'unavailableReplicas')
def st(o): s = o.get('status', {}); return [s.get(f, 0) for f in F]+[o['metadata'].get('generation', 0)-s.get('observedGeneration', 0)]
def tmpl(o):
    t = json.loads(json.dumps(o['spec'].get('template', {}))); t.get('metadata', {}).get('labels', {}).pop('pod-template-hash', None); t.get('metadata', {}).pop('creationTimestamp', None); return json.dumps(t, sort_keys=True)
def owner(o): return next((r['uid'] for r in o['metadata'].get('ownerReferences', []) if r['kind'] == 'Deployment'), None)
with gzip.open(sys.argv[1], 'rt') as f:
    for l in f:
        if '"responseObject"' not in l: continue
        e = json.loads(l); r = e.get('objectRef', {}); o = e.get('responseObject') or {}; k = r.get('resource'); code = e.get('responseStatus', {}).get('code', 0)
        if k not in ('deployments', 'replicasets'): continue
        if code >= 300: C['rejected', code] += 1; continue
        if e['verb'] == 'delete':
            q = (k, r.get('namespace'), r.get('name')); u = S.pop(q, None)
            continue
        if 'spec' not in o: C['nobody'] += 1; continue
        q = (k, r['namespace'], o['metadata']['name']); old = S.get(q); w = e['user']['username'].split(':')[-1]
        if w in ('deployment-controller', 'replicaset-controller') and old and old['metadata']['uid'] == o['metadata']['uid']:
            sent = e.get('requestObject', {}).get('metadata', {}).get('resourceVersion'); fresh = sent in (None, old['metadata']['resourceVersion'])
            kind = {'deployment-controller': 'd', 'replicaset-controller': 'r'}[w]+('S' if r.get('subresource') == 'status' else 'P')+k[0]
            du = owner(old) if k == 'replicasets' else old['metadata']['uid']
            d = next((v for a, v in S.items() if a[0] == 'deployments' and a[1] == r['namespace'] and v['metadata']['uid'] == du), None)
            if d is None: C['no owner'] += 1; continue
            T = tmpl(d); sib = [v for a, v in S.items() if a[0] == 'replicasets' and a[1] == r['namespace'] and owner(v) == du]
            ru = d['spec'].get('strategy', {}).get('rollingUpdate', {}); dep = [d['spec'].get('replicas'), d['spec'].get('strategy', {}).get('type'), ru.get('maxSurge'), ru.get('maxUnavailable'), bool(d['spec'].get('paused'))]
            rs = lambda v: [v['spec'].get('replicas'), *st(v), tmpl(v) == T]
            me = rs(old) if k == 'replicasets' else st(old)
            rec = dict(t=e['requestReceivedTimestamp'], ns=r['namespace'], uid=du, name=d['metadata']['name'], m=kind, fresh=fresh, own=me, dep=dep, depst=st(d), sib=sorted(rs(v) for v in sib if v is not old),
                       y=[o['spec'].get('replicas')] if kind == 'dPr' else st(o), y0=[old['spec'].get('replicas')] if kind == 'dPr' else st(old))
            out.write(json.dumps(rec)+'\n'); C[kind] += 1; C[kind, 'fresh'] += fresh
        S[q] = o
print(dict(C))
