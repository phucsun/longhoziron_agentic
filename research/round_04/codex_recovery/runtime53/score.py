"""Independent scorer. Imports no policy, runtime or generator code. score.py CASES RAW_PREFIX OUT.json
Recomputes every verdict from recorded states AND from the API server's audit records of the cell."""
import json, sys, random, math, glob
from collections import defaultdict
from pathlib import Path
CASES, PREFIX, OUT = sys.argv[1:4]
LOCK8 = ['agent_only', 'independent', 'same_field', 'aba', 'endogenous', 'controller', 'missing_provenance', 'race']; SEC = ['predicate', 'composed']
M8 = ['original', 'checked', 'three_way', 'owner', 'owner_dependency', 'direct24', 'semantic51', 'unified']; ALL = M8+['owner_legacy52', 'direct24_owner']
K = ('replicas', 'minReadySeconds', 'revisionHistoryLimit')
cases = {c['case']: c for c in json.loads(Path(CASES).read_text())}
rows = [json.loads(l) for f in sorted(glob.glob(PREFIX+'.[0-9]*.jsonl')) for l in open(f)]
def f(c, x): return 10+min(4, c['truth']['a']*x+c['truth']['u'])
def oracle(c):
    s = dict(replicas=c['x0'], minReadySeconds=10, revisionHistoryLimit=c['z0'])
    for o in c['program']:
        if o['who'] in ('responder', 'controller') or o.get('semantic') == 'response': s['minReadySeconds'] = f(c, s['replicas'])
        elif not o.get('test') or s[o['test'][0]] == o['test'][1]: s[o.get('path') or 'minReadySeconds'] = o['value']
    return s
def binom2(w, l):
    n = w+l; return 1.0 if not n else min(1.0, 2*sum(math.comb(n, i) for i in range(min(w, l)+1))/2**n)
def wilson(k, n, z=1.959964):
    if not n: return None
    p = k/n; d = 1+z*z/n; m = (p+z*z/2/n)/d; h = z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d; return [round(m-h, 3), round(m+h, 3)]
R = {}; bad = []
for r in rows:
    c = cases[r['case']]; key = (r['case'], r['method'])
    assert key not in R, key
    t, pre, post = oracle(c), r['pre'], r['post']
    if t != r['target']: bad.append(('native twin != analytic oracle', key))
    d = Path(PREFIX+'_cells')/f"{r['case']}-{r['method']}".replace('_', '-')
    ev = [json.loads(l) for l in (d/'audit.jsonl').read_text().splitlines()]
    ok = [e for e in ev if e['responseStatus']['code'] == 200 and 'spec' in e.get('responseObject', {})]
    last = max(ok, key=lambda e: int(e['responseObject']['metadata']['resourceVersion']))['responseObject']['spec']
    if {k: last[k] for k in K} != post: bad.append(('audit final state != recorded post', key))
    if not (r['uid_ok']): bad.append(('uid', key))
    trace = [json.loads(l) for l in (d/'recovery_trace.jsonl').read_text().splitlines()] if (d/'recovery_trace.jsonl').exists() else []
    commits = sum(x['stage'] == 'version_guarded_rollback' for x in trace)
    if r['method'] != 'original' and commits != int(not r['abstain']): bad.append(('commit count vs outcome', key))
    if r['reads'] > 1: bad.append(('sensor budget', key))
    ext = sorted({o.get('path') or 'minReadySeconds' for o in c['program']})
    v = dict(exact=not r['abstain'] and post == t, state=post == t, harm=any(pre[k] == t[k] != post[k] for k in K), abstain=r['abstain'], wrong_commit=not r['abstain'] and post != t,
             kept=sum(post[k] == t[k] for k in ext), ext=len(ext), reads=r['reads'], ms=r['ms'], attempts=r['attempts'],
             needs_recompute='minReadySeconds' in ext and any(o['who'] in ('responder', 'controller') or o.get('semantic') == 'response' for o in c['program']) and pre['minReadySeconds'] != t['minReadySeconds'])
    if (v['state'], v['harm'], v['exact']) != (r['exact'], r['harm'], r['success']): bad.append(('verdict', key))
    if v['state'] != r['whole_spec']: bad.append(('whole spec', key))
    R[key] = v
miss = [(c, m) for c in cases for m in ALL if (c, m) not in R]
if miss or bad:
    print('INCOMPLETE OR INCONSISTENT: no statistics', len(miss), 'missing', miss[:5], len(bad), 'integrity', bad[:5]); sys.exit(1)
def agg(ks):
    q = [R[k] for k in ks if k in R]; n = len(q); cov = [x for x in q if not x['abstain']]; e = sum(x['exact'] for x in q); ms = sorted(x['ms'] for x in q)
    return dict(n=n, state_correct_incl_abstain=sum(x['state'] for x in q), exact=e, exact_ci=wilson(e, n), harm=sum(x['harm'] for x in q), wrong_commit=sum(x['wrong_commit'] for x in q), coverage=len(cov), abstain=n-len(cov), exact_when_executed=sum(x['exact'] for x in cov),
                preserved=[sum(x['kept'] for x in q), sum(x['ext'] for x in q)], reads=sum(x['reads'] for x in q), replans=sum(x['attempts']-1 for x in q), median_ms=round(ms[n//2]) if n else None, p90_ms=round(ms[int(.9*n)]) if n else None)
def pair(a, b, groups, seed=53):
    by = defaultdict(list)
    for c in cases.values():
        if c['group'] in groups and (c['case'], a) in R and (c['case'], b) in R: by[c['group']].append(R[c['case'], a]['exact']-R[c['case'], b]['exact'])
    d = [x for g in by.values() for x in g]; w, l = d.count(1), d.count(-1); rng = random.Random(seed)
    bs = sorted(sum(sum(rng.choices(g, k=len(g))) for g in by.values())/len(d) for _ in range(2000))
    return dict(win=w, loss=l, n=len(d), diff=round((w-l)/len(d), 4), ci95=[round(bs[50], 4), round(bs[1949], 4)], p_exact=binom2(w, l), by={g: [v.count(1), v.count(-1)] for g, v in by.items() if any(v)})
ids = lambda g, m: [(c['case'], m) for c in cases.values() if c['group'] in g]
rep = dict(cells=len(rows), missing=len(miss), integrity_failures=[list(map(str, b)) for b in bad],
    locked8={m: agg(ids(LOCK8, m)) for m in ALL}, secondary={m: agg(ids(SEC, m)) for m in ALL}, strata={g: {m: agg(ids([g], m)) for m in ALL} for g in LOCK8+SEC},
    pairs={b: pair('unified', b, LOCK8) for b in ALL if b != 'unified'}, pairs_secondary={b: pair('unified', b, SEC) for b in ALL if b != 'unified'},
    recompute_subgroup={m: agg([k for k in R if k[1] == m and R[k]['needs_recompute'] and cases[k[0]]['group'] in LOCK8]) for m in ALL})
prim = sorted(('semantic51', 'owner', 'direct24_owner', 'three_way'), key=lambda b: rep['pairs'][b]['p_exact']); hi = 0
for i, b in enumerate(prim): hi = max(hi, min(1, (4-i)*rep['pairs'][b]['p_exact'])); rep['pairs'][b]['p_holm4'] = hi
Path(OUT).write_text(json.dumps(rep, indent=1))
print('cells', len(rows), 'missing', len(miss), 'integrity failures', len(bad), bad[:4])
print('LOCKED8'.ljust(17), 'exact harm wrong cover exec-ok reads replans ms')
for m in ALL: a = rep['locked8'][m]; print(m.ljust(17), a['exact'], a['harm'], a['wrong_commit'], a['coverage'], a['exact_when_executed'], a['reads'], a['replans'], a['median_ms'], 'kept', a['preserved'], '| sec', rep['secondary'][m]['exact'], rep['secondary'][m]['wrong_commit'])
for b in prim: print('unified vs', b, {k: v for k, v in rep['pairs'][b].items()})
print('exact by stratum'); print(' '*18, *(m[:9].rjust(10) for m in ALL))
for g in LOCK8+SEC: print(g.ljust(18), *(str(rep['strata'][g][m]['exact']).rjust(10) for m in ALL))
