"""Native Kubernetes evidence inside the panel, from the API server's audit log (read-only, after the panel).
For each Deployment: spec/status writes by the native deployment-controller, and whether the ReplicaSet it owns
converged to the recovered replica count. native.py AUDIT_LOG_COPY CELLS_PREFIX"""
import glob, json, sys
from collections import Counter
rows = {f"{r['case']}-{r['method']}".replace('_', '-'): r for f in glob.glob(sys.argv[2]+'.[0-9]*.jsonl') for r in map(json.loads, open(f))}
rs, users, levels = {}, Counter(), Counter()
for l in open(sys.argv[1]):
    if '"lab53"' not in l: continue
    e = json.loads(l); r = e.get('objectRef', {}); o = e.get('responseObject') or {}
    if r.get('namespace') != 'lab53' or e['responseStatus'].get('code') not in (200, 201): continue
    if r.get('resource') == 'deployments': users[e['user']['username'].split(':')[-1], e['verb'], r.get('subresource')] += 1; levels[e['level']] += 1
    if r.get('resource') == 'replicasets' and 'spec' in o:
        for own in o['metadata'].get('ownerReferences', []):
            v = int(o['metadata']['resourceVersion'])
            if v > rs.get(own['name'], (0,))[0] : rs[own['name']] = v, o['spec']['replicas'], e['user']['username'].split(':')[-1]
seen = [(n, r) for n, r in rows.items() if n in rs]
bad = [n for n, r in seen if rs[n][1] != r['post']['replicas']]
print('cells', len(rows), 'with ReplicaSet audit', len(seen), 'ReplicaSet converged to final Deployment replicas', len(seen)-len(bad), 'not', bad[:5])
print('deployment writes by principal', dict(users)); print('levels', dict(levels))
