"""analyze_live.py DIR... [--delta S]: offline, from the raw watch stream only (does not import live56).
Part A: which Deployment version did each ReplicaSet write copy? Part B: recovery decisions per pod, by method."""
import json, sys
from collections import Counter, defaultdict
args = sys.argv[1:]; delta = None
if '--delta' in args: i = args.index('--delta'); delta = float(args[i+1]); del args[i:i+2]
A = Counter(); lagv = Counter(); lagt = []; B = defaultdict(Counter); err = []; settle = []; waits = []; ex = Counter(); why = Counter(); stat = Counter(); scan = defaultdict(Counter)
for d in args:
    V = defaultdict(list); seen = set()
    for l in open(d+'/watch.jsonl'):
        e = json.loads(l); m = e['o']['metadata']; k = (e['kind'], m['name'], m['resourceVersion'], e['ev'] == 'DELETED')
        if k in seen: continue
        seen.add(k); V[e['kind'], m['name']].append((int(m['resourceVersion']), e['t'], e['ev'], e['o']))
    acts = [json.loads(l) for l in open(d+'/actions.jsonl')]; err += [a for a in acts if 'error' in a]; quietA = {a['trial']: [] for a in acts if a.get('part') == 'A'}
    for a in acts:
        if a.get('part') == 'A': quietA[a['trial']].append(a); settle.append(a['settle']); A['bursts'] += 1; A['timeouts'] += not a['quiet']
    # ---- A: tag copied into each ReplicaSet write that changed the tag (= a fresh sync), against the Deployment tag current at that revision
    for (kind, name), h in V.items():
        if kind != 'rs' or not name.startswith('a-'): continue
        tr = name.rsplit('-', 1)[0]; D = [(r, t, o['metadata']['annotations'].get('tag56')) for r, t, ev, o in V['dep', tr] if ev != 'DELETED']; prev = None
        for r, t, ev, o in h:
            tag = o['metadata'].get('annotations', {}).get('tag56')
            if ev == 'DELETED' or tag == prev: continue
            prev = tag; cur = [x for x in D if x[0] < r][-1]; n = lambda s: int(s.split('.')[1]); lag = n(cur[2])-n(tag)
            A['rs writes with a new tag'] += 1; A['copied an older version'] += lag > 0; lagv[lag] += 1
            if lag > 0: over = next(x for x in D if n(x[2]) == n(tag)+1); lagt.append(t-over[1])
    # at quiet time
    for tr, bs in quietA.items():
        for b in bs:
            T = b['last']+1; D = [x for x in V['dep', tr] if x[1] <= T and x[2] != 'DELETED']; dep = D[-1][3]; RS = {}
            for (kind, name), h in V.items():
                if kind == 'rs' and name.rsplit('-', 1)[0] == tr:
                    q = [x for x in h if x[1] <= T]
                    if q and q[-1][2] != 'DELETED': RS[name] = q[-1][3]
            tm = lambda o: json.dumps([c.get('env') for c in o['spec']['template']['spec']['containers']]); s = dep.get('status', {}); g = lambda o, k: o.get('status', {}).get(k, 0) or 0
            tot = tuple(sum(g(o, k) for o in RS.values()) for k in ('replicas', 'readyReplicas', 'availableReplicas'))+(sum(g(o, 'replicas') for o in RS.values() if tm(o) == tm(dep)),)
            A['settled: status = formula on current state'] += tot == tuple(s.get(k, 0) or 0 for k in ('replicas', 'readyReplicas', 'availableReplicas', 'updatedReplicas'))
            A['settled: newest ReplicaSet carries newest tag'] += any(o['metadata']['annotations'].get('tag56') == b['tag'] for o in RS.values() if tm(o) == tm(dep)); A['settled: replicas ready = desired'] += g(dep, 'readyReplicas') == dep['spec']['replicas']
    # per status write, same formula against the state current at that revision
    for (kind, tr), h in V.items():
        if kind != 'dep' or not tr.startswith('a-'): continue
        rs = sorted((r, name, ev, o) for (k2, name), q in V.items() if k2 == 'rs' and name.rsplit('-', 1)[0] == tr for r, _, ev, o in q); prev = None
        for r, t, ev, o in h:
            s = tuple(o.get('status', {}).get(k, 0) or 0 for k in ('replicas', 'readyReplicas', 'availableReplicas'))
            if prev is not None and s != prev and ev == 'MODIFIED':
                cur = {}
                for r2, name, e2, o2 in rs:
                    if r2 < r: cur[name] = None if e2 == 'DELETED' else o2
                f = tuple(sum(o2.get('status', {}).get(k, 0) or 0 for o2 in cur.values() if o2) for k in ('replicas', 'readyReplicas', 'availableReplicas')); stat['n'] += 1; stat['now'] += f == s
            prev = s
    # ---- B
    for a in acts:
        if a.get('part') == 'B-exec':
            ex['trials'] += 1; ex['looked'] += a['looked']; ex['killed'] += a['killed']; ex['pods after'] += len(a['after']); ex['bad after'] += sum((v or 'bad').startswith('bad') for v in a['after'].values()); ex['unreadable'] += sum(v is None for v in a['after'].values())
            if a['killed']: waits.append(a['settle'])
        if a.get('part') != 'B': continue
        C = a['versions']; K = a['kind']; T = B[K]; T['trials'] += 1; T['timeout'] += not a['quiet']; dirty = False
        for name, p in a['pods'].items():
            h = V['pod', name]; bind = next(((r, t) for r, t, _, o in h if o['spec'].get('nodeName')), None); run = next(((r, t) for r, t, _, o in h if o['status'].get('phase') == 'Running'), None)
            if p['value'] is None or p['restarts'] or not bind or not run: T['excluded'] += 1; continue
            at = lambda r: [c for c in C if c['rv'] < r][-1]; att = lambda t: ([c for c in C if c['t'] < t] or C[:1])[-1]
            W = [c for j, c in enumerate(C) if c['rv'] <= run[0] and (j+1 == len(C) or C[j+1]['rv'] > bind[0])]; val = p['value']; bad = val.startswith('bad'); dirty |= bad
            T['pods'] += 1; T['bad'] += bad; T['read inside window'] += val in {c['v'] for c in W}; T['value = version at Running'] += at(run[0])['v'] == val; T['value = version at binding'] += at(bind[0])['v'] == val
            isbad = lambda c: c['who'] == 'agent'; amb = any(map(isbad, W)) and not all(map(isbad, W)); T['ambiguous'] += amb
            M = dict(restore_and_wait=(False, 0), immediate_read=(isbad(at(run[0])), 0), read_at_binding=(isbad(at(bind[0])), 0), restart_all=(True, 0), read_every_pod=(bad, 1), window_restart=(any(map(isbad, W)), 0), window_then_look=(bad if amb else all(map(isbad, W)), int(amb)))
            if delta is not None: M['fixed_delay'] = (isbad(att(run[1]-delta)), 0)
            for x in range(0, 31): scan[x/10]['e'] += isbad(att(run[1]-x/10)) != bad
            for m, (act, look) in M.items(): T[m, 'missed'] += bad and not act; T[m, 'needless'] += act and not bad; T[m, 'looks'] += look
        T['trials with a bad pod'] += dirty
q = lambda v, p: round(sorted(v)[min(len(v)-1, int(p*len(v)))], 2) if v else None
print('errors', len(err), [e['error'][:100] for e in err[:3]])
print('A', dict(A)); print('  version lag of copied tag', dict(sorted(lagv.items())), 'seconds since superseded, when older: median', q(lagt, .5), 'p95', q(lagt, .95), 'max', q(lagt, 1)); print('  settle seconds median', q(settle, .5), 'p95', q(settle, .95)); print('  status writes', stat['n'], 'equal to formula on current state', stat['now'])
TOT = Counter()
for K, T in B.items(): TOT.update(T)
for K, T in list(B.items())+[('ALL', TOT)]:
    print('B', K, {k: v for k, v in T.items() if isinstance(k, str)})
    for m in ('restore_and_wait', 'immediate_read', 'read_at_binding', 'fixed_delay', 'restart_all', 'read_every_pod', 'window_restart', 'window_then_look'):
        if (m, 'missed') in T: print(f"    {m:18} bad pods left {T[m, 'missed']:4}  needless restarts {T[m, 'needless']:4}  pod reads {T[m, 'looks']:4}")
print('executed online:', dict(ex), 'settle after restart median', q(waits, .5)); b = min(scan, key=lambda x: scan[x]['e']) if scan else None; print('best fixed delay on this data', b, 'errors', scan[b]['e'] if scan else None, '; at 0:', scan[0.0]['e'])
