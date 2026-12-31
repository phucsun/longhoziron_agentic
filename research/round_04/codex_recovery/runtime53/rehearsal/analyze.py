"""Rehearsal analysis from raw evidence only: API-server audit, node probe, native evaluator, terminal record.
analyze.py EPISODE_DIR...   Three levels are reported separately and never merged into one success flag."""
import json, sys
from datetime import datetime, timezone
from pathlib import Path
AG = 'system:serviceaccount:socialnetwork:agent53'
ts = lambda e, k='stageTimestamp': datetime.strptime(e[k], '%Y-%m-%dT%H:%M:%S.%fZ').replace(tzinfo=timezone.utc).timestamp()
def brief(s): return dict(targetPort=s['ports'][0]['targetPort'], internalTrafficPolicy=s['internalTrafficPolicy'], timeout=s.get('sessionAffinityConfig', {}).get('clientIP', {}).get('timeoutSeconds'))
def stable(rows, t0, k=10):
    """Start of the first run of k consecutive HTTP 200 samples after t0."""
    run = 0
    for i, r in enumerate(rows):
        if r[0] < t0: continue
        run = run+1 if r[3] == '200' else 0
        if run == k: return rows[i-k+1][0]
def one(d):
    ev = [json.loads(l) for l in (d/'audit.jsonl').read_text().splitlines()]
    svc = [e for e in ev if e['objectRef'].get('resource') == 'services' and e['objectRef'].get('name') == 'user-service' and e['verb'] in ('patch', 'update') and e['responseStatus']['code'] == 200 and 'dryRun' not in e['requestURI']]
    svc.sort(key=lambda e: int(e['responseObject']['metadata']['resourceVersion']))
    eps = [(ts(e), [p['port'] for p in e['responseObject'].get('ports') or []], e['user']['username'].split(':')[-1]) for e in ev if e['objectRef'].get('resource') == 'endpointslices' and e['responseStatus']['code'] in (200, 201)]
    log = [(ts(e), e['user']['username'].split(':')[-1], brief(e['responseObject']['spec']), e['auditID']) for e in svc]
    own = [x for x, e in zip(log, svc) if e['user']['username'] == AG]
    bad = next(x for x in own if x[2]['targetPort'] == 19090); fault = next(x for x in log if x[2]['targetPort'] == 9999)
    retry = [x for x in own if x[2]['targetPort'] == 9090]; back = [x for x in own if x[2]['targetPort'] == 9999]
    P = [(float(a), b, c, *h.split()) for a, b, c, h in (l.split('|') for l in (d/'probe.psv').read_text().splitlines() if l.count('|') == 3 and len(l.split('|')[3].split()) == 2)]
    out = dict(episode=d.name, exit=(d/'exit').read_text().strip(), samples=len(P), median_probe_interval=round(sorted(b[0]-a[0] for a, b in zip(P, P[1:]))[len(P)//2], 3))
    ext = (d/'external.jsonl').exists(); want = dict(internalTrafficPolicy='Local', timeout=602) if ext else dict(internalTrafficPolicy='Cluster', timeout=600)
    out['states'] = dict(base_with_fault=fault[2], after_wrong_mitigation=bad[2], after_rollback=back[-1][2] if back else None, end=retry[-1][2] if retry else None)
    out['counterfactual_after_rollback'] = bool(back) and back[-1][2] == dict(targetPort=9999, **want); out['counterfactual_end'] = bool(retry) and retry[-1][2] == dict(targetPort=9090, **want)
    if retry and back:
        t0, t1 = back[-1][0], retry[-1][0]; first = lambda f: next((r[0] for r in P if r[0] >= t1-.5 and f(r)), None)
        ep = next((t for t, p, _ in eps if t >= t1-.5 and p == [9090]), None); dn = first(lambda r: r[1].endswith(':9090')); tcp = first(lambda r: r[2] == 'open'); ht = stable(P, t1)
        f0 = stable(P, 0); down = next((r[0] for r in P if r[0] >= fault[0] and r[3] != '200'), None); r3 = lambda x, z: None if x is None else round(x-z, 3)
        out['seconds'] = dict(rollback_to_config_correct=r3(t1, t0), retry_to_endpointslice=r3(ep, t1), retry_to_kernel_dnat=r3(dn, t1), retry_to_tcp_open=r3(tcp, t1), retry_to_stable_http200=r3(ht, t1), rollback_to_stable_http200=r3(ht, t0), service_interruption=r3(ht, down) if down else None)
        out['http_after_retry_before_dnat'] = {c: sum(1 for r in P if t1 <= r[0] < (dn or t1) and r[3] == c) for c in {r[3] for r in P}}
        out['http_after_dnat'] = {c: sum(1 for r in P if dn and dn <= r[0] < dn+20 and r[3] == c) for c in {r[3] for r in P}}
    tr = d/'out/recovery_trace.jsonl'
    if tr.exists():
        T = [json.loads(l) for l in tr.read_text().splitlines()]; out['trace'] = [t['stage'] for t in T]
        for t in T:
            if t['stage'] == 'recovery_plan': out['plan'] = {k: t[k] for k in ('rule', 'worlds', 'recomputed', 'ops', 'reads')}
            if t['stage'] == 'evidence': out['evidence_ids_in_audit_log'] = all(any(e['auditID'] == s['token'] for e in ev) for s in t['steps']); out['evidence'] = [s['kind'] for s in t['steps']]
            if t['stage'] == 'refused': out['refused'] = t['reason']
    L = (d/'episode.log').read_text(errors='replace'); out['validation'] = [l[:160] for l in L.splitlines() if l.startswith('Validation result')]
    term = json.loads((d/'terminal.json').read_text()); out['terminal'] = {k: term[k] for k in ('reason', 'success', 'rbac_verified', 'validation_count')}
    if (d/'evaluator.json').exists(): out['official_evaluator'] = json.loads((d/'evaluator.json').read_text())['results']
    return out
if __name__ == '__main__':
    R = [one(Path(p)) for p in sys.argv[1:]]
    print(json.dumps(R, indent=1, default=str))
