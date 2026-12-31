"""exp54.py PART SEED N -> one JSON line per (condition, method). Unit = case; coordinates are nested in cases."""
import json, random, sys, time
from collections import defaultdict
from solve import *
from struct54 import fan
def huang(P, s=None): return stateset(P, False, 2048, s)
def keep_only(P, s=None):
    """Owner's patch, executed only when the budgeted solver certifies it."""
    a, o = cut_exact(P), owner(P); return {v: a[v] if a[v] == o[v] else None for v in a}
N0, K1, K2 = dict(k=0), dict(k=1, arbitrary=1), dict(k=2, arbitrary=1)
METHODS = {
 'owner': (N0, owner), 'huang': (N0, huang), 'local_k0': (N0, local_only), 'exact_k0': (N0, cut_exact),
 'extended_k1': (dict(k=1, extended=1), cut_exact), 'radius_k1': (K1, cut_exact), 'radius_k2': (K2, cut_exact), 'local_k1': (K1, local_only),
 'refuted_only': (dict(k=0, arbitrary=1, reserve=0), cut_exact), 'reserve_1': (dict(k=0, arbitrary=1, reserve=1), cut_exact), 'reserve_1_tight': (dict(k=0, arbitrary=1, reserve=1), lambda P: sat(P, coupled=True)),
 'keep_only_k1': (K1, keep_only), 'no_precedent_k1': (dict(K1, precedent=False), cut_exact)}
def run(cond, N, seed, gen, kw, meth, label=None):
    R = random.Random(f'{seed}/{cond}'); T = {m: defaultdict(int) for m in meth}
    for _ in range(N):
        I, t = gen(R, **kw); par, dirty, last = None, None, None
        for m in meth:
            p, fn = METHODS[m]; P = Prob(I, **p); q = T[m]
            try: a = fn(P)
            except TooBig: q['failed'] += 1; a = {v: None for v in owner(P)}
            q['cases'] += 1; q['coords'] += len(a); w = sum(a[v] is not None and a[v] != t.target[v] for v in a); c = sum(a[v] is not None for v in a)
            q['commit'] += c; q['wrong'] += w; q['right'] += c-w; q['case_wrong'] += w > 0; q['case_full'] += c == len(a) and w == 0; q['broken'] += P.broken
            q['changed_right'] += sum(a[v] is not None and a[v] == t.target[v] != P.final[v] for v in a); q['needs_change'] += sum(t.target[v] != P.final[v] for v in a)
    for m in meth: print(json.dumps(dict(cond=label or cond, method=m, seed=seed, **T[m])), flush=True)
BASE = dict(n=25, n_vars=8, n_mech=5, literal=0.08, unattributed=0.1, n_pre=25)
def misspec(seed, N):
    M = ['owner', 'huang', 'local_k0', 'exact_k0', 'extended_k1', 'refuted_only', 'radius_k1', 'reserve_1', 'reserve_1_tight', 'radius_k2', 'local_k1', 'keep_only_k1', 'no_precedent_k1']
    for how, v in (('none', 0), ('param', 1), ('branch', 1), ('stale', 1), ('branch', 2), ('hidden', 1)):
        run(f'{how}{v}', N, seed, generate, dict(BASE, violate=v, how=how), M)
def horizon(seed, N):
    """Paired: the same cases, the solver sees only the last n attributed records from before the agent's write."""
    def masked(R, seen, **kw):
        I, t = generate(R, **kw); I.prefix = I.prefix[-seen:] if seen else []; return I, t
    for n in (0, 10, 30, 100, 300, 1000):
        run('pre', N, seed, masked, dict(BASE, n_pre=1000, p_det=1., violate=1, how='branch', seen=n), ['exact_k0', 'refuted_only', 'radius_k1', 'no_precedent_k1', 'keep_only_k1', 'local_k1'], label=f'pre{n}')
def acyclic(seed, N):
    """Prediction: the local rule equals the exact solver whenever the residual factor graph has no cycle."""
    C = defaultdict(int)
    for how, gen, kw in (('random', generate, dict(BASE, n_pre=0)), ('fan', fan, dict(W=5, layers=1, groups=1, p_det=1.)), ('fan_noisy', fan, dict(W=5, layers=1, groups=1, p_det=0.)), ('fan2', fan, dict(W=4, layers=2, groups=1, p_det=1.))):
        R = random.Random(f'{seed}/{how}')
        for _ in range(N):
            I, t = gen(R, **kw)
            for b, p in (('k0', N0), ('k1', K1)):
                P = Prob(I, **p); a, l = solve(P), local_only(P); tr = trees(P)
                for v in a: c = 'tree' if tr.get(v, True) else 'cyclic'; C[f'{how}/{b}/{c}/n'] += 1; C[f'{how}/{b}/{c}/gap'] += a[v] is not None and l[v] is None; C[f'{how}/{b}/{c}/exact'] += a[v] is not None; C[f'{how}/{b}/unsound'] += l[v] is not None and l[v] != a[v]
    print(json.dumps(dict(part='acyclic', seed=seed, **C)))
def trees(P):
    """Is the residual factor graph of each coordinate a forest? (variables: dirty nodes, parameters; factors: writes)"""
    par, dirty, last = reach(P)
    if P.broken: return {}
    L, _, _ = local(P); const = {-1} | {j for j, b in enumerate(L) if dirty[j] and len(b) == 1}; out = {}
    for v, j in enumerate(last):
        if j is None or j in const: continue
        G, st = set(), [j]
        while st:
            q = st.pop()
            if q in G or q in const: continue
            G.add(q); st += [p for t in par[q] for p in t if p is not None and p not in const]
        up = {}; ok = True
        def find(a):
            while up.setdefault(a, a) != a: a = up[a]
            return a
        for q in G:
            for s in {('t', m) for m, _ in P.I.events[q].cands if m is not None} | {p for t in par[q] for p in t if p in G} | {q}:
                a, b = find(('f', q)), find(s); ok &= a != b; up[a] = b
        out[v] = ok
    return out
def scale(seed, N):
    fns = dict(ours=lambda P, s: cut_exact(P, s), cut_ve=lambda P, s: solve(P, use_quotient=False, stats=s), cut_sat=lambda P, s: sat(P, cut=True), plain=lambda P, s: solve(P, False, False, s), sat=sat, local=local_only, stateset=lambda P, s: stateset(P, True, 20000, s), huang=huang)
    C = [(f'width{W}', fan, dict(W=W, layers=2, groups=2)) for W in (2, 4, 8, 16, 32)]+[(f'depth{l}', fan, dict(W=4, layers=l, groups=2)) for l in (1, 2, 4, 8, 16)]
    C += [(f'horizon{n}', generate, dict(n=n, n_vars=12, n_mech=6, literal=.02, unattributed=.05)) for n in (25, 100, 400, 1600)]+[(f'vars{v}', generate, dict(n=10*v, n_vars=v, n_mech=6, literal=.02, unattributed=.05)) for v in (6, 12, 24, 48)]
    for b, p in (('k0', N0), ('k1', K1)):
        for cond, gen, kw in C:
            R = random.Random(f'{seed}/{cond}'); T = defaultdict(list); F = defaultdict(int); tab = defaultdict(int); bad = 0
            for _ in range(N):
                I, t = gen(R, **kw); ref = None; Prob(I, **p)
                for m, fn in fns.items():
                    t0 = time.perf_counter(); s = {}
                    try: a = fn(Prob(I, **p), s); T[m].append(1e3*(time.perf_counter()-t0))
                    except TooBig: F[m] += 1; T[m].append(float('inf')); continue
                    tab[m] = max(tab[m], s.get('table', 0))
                    if m == 'ours': ref = a
                    elif m in ('cut_ve', 'cut_sat', 'plain', 'sat', 'stateset') and ref is not None: bad += a != ref
            for m in fns: print(json.dumps(dict(cond=f'{cond}/{b}', method=m, seed=seed, n=N, ms=[round(x, 3) if x < 1e9 else None for x in T[m]], failed=F[m], table=tab[m], disagree=bad)), flush=True)
if __name__ == '__main__': globals()[sys.argv[1]](sys.argv[2], int(sys.argv[3]))
