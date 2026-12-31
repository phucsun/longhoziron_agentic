"""Structure-aware certification under hidden read positions (#0057). Independent of solve56 (no shared code except f and the instance format).
Temporal independence lemma: with every factual value logged, a world is (theta per mechanism, one feasible read class per write); the classes of
different writes are independent given theta. So the possible counterfactuals are the solutions of a CSP on the read-from DAG plus theta nodes:
  1. Theta*_m: parameters consistent with every write of m (separable per mechanism).
  2. Value-set propagation (sound upper bound; exact on forests). Singletons are certified and become constants.
  3. For a target still uncertain: bucket elimination on its residual cone (uncertain latches + theta of mechanisms that still matter).
Cost: O(|cone| * d^(w+1)), w = induced width of the residual cone, d = max(D, |Theta*|). Independent of horizon and delay except through #classes."""
import itertools, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async56'))
from asim import f, D
def build(I, trig=False):
    src = {f's{i}': [(0, v, True)] for i, v in enumerate(I['src0'])}
    for e in I['log']: src[e['var']].append((e['slot'], e['value'], e['who'] != 'agent'))
    lev = {L['var']: L for L in I['levels']}; lat = {L['var']: L for L in I['latches']}; dl, Lam = I['delta'], I['Lam']
    def sv(var, p, cf):
        r = None
        for t, v, keep in src[var]:
            if (t <= p or t == 0) and (keep or not cf): r = v
        return r
    def read(var, p):                                     # (factual value, counterfactual spec) at position p
        if var in src: return sv(var, p, False), ('c', sv(var, p, True))
        if var in lat:
            L = lat[var]; return (0, ('c', 0)) if p < L['slot'] else (L['y'], ('n', var))
        if var in lev:
            L = lev[var]; w = [x['value'] for x in L['writes'] if x['slot'] <= p]
            sets = tuple(frozenset(sv(r, q, True) for q in range(p-Lam-dl, p+1)) for r in L['reads'])
            return (w[-1] if w else L['init']), ('v', var, sets)
        return 0, ('c', 0)                                # a latch that never fired
    def classes(reads, slot):
        out = []
        for r in reads:
            seen = {}
            for p in range(slot-1-dl, slot): seen.setdefault(read(r, p), None)
            out.append(list(seen))
        return out
    K = {m: [] for m in range(len(I['thetas']))}           # mechanism -> list of (arity classes, y) to explain
    for L in I['levels']:
        K[L['mech']].append(([[(sv(r, 0, False), None)] for r in L['reads']], L['init']))
        for w in L['writes']: K[L['mech']].append((classes(L['reads'], w['slot']), w['value']))
    C = {}
    for L in I['latches']: C[L['var']] = classes(L['reads'], L['slot']); K[L['mech']].append((C[L['var']], L['y']))
    kinds = I['kinds']
    TH = {m: [t for t in I['thetas'][m] if all(any(f(kinds[m], t, tuple(c[0] for c in combo)) == y for combo in itertools.product(*cl)) for cl, y in K[m])] for m in K}
    forced = set()
    if trig:
        for L in I['latches']:
            if 'trig' in L and not any(t for t, v, keep in src[f"s{L['trig']}"] if keep and L['slot']-6 <= t < L['slot']): forced.add(L['var'])
    return dict(I=I, lev=lev, lat=lat, C=C, TH=TH, forced=forced, order=[L['var'] for L in sorted(I['latches'], key=lambda L: L['slot'])])
def levset(M, spec, th):                                  # counterfactual values a level read may show, given the level's theta
    L = M['lev'][spec[1]]; return {f(M['I']['kinds'][L['mech']], th, x) for x in itertools.product(*spec[2])}
def propagate(M):
    """Sound value sets (over all theta). Exact on forests with theta known."""
    S = {}; kinds = M['I']['kinds']
    for v in M['order']:
        L = M['lat'][v]; m = L['mech']
        if v in M['forced']: S[v] = {0}; continue
        out = set()
        for t in M['TH'][m]:
            for combo in itertools.product(*M['C'][v]):
                if f(kinds[m], t, tuple(c[0] for c in combo)) != L['y']: continue
                ins = [{c[1][1]} if c[1][0] == 'c' else S[c[1][1]] if c[1][0] == 'n' else set().union(*[levset(M, c[1], t2) for t2 in M['TH'][M['lev'][c[1][1]]['mech']]]) for c in combo]
                out |= {f(kinds[m], t, x) for x in itertools.product(*ins)}
        S[v] = out
    return S
def factor(M, v, S):
    """Relation of latch v over (v, theta of its mechanism, theta of levels it reads, uncertain parent latches). Singletons are substituted."""
    L = M['lat'][v]; m = L['mech']; kinds = M['I']['kinds']; tv = lambda m: ('t', m)
    if v in M['forced']: return (('x', v),), {(0,)}
    par = sorted({c[1][1] for cl in M['C'][v] for c in cl if c[1][0] == 'n' and len(S[c[1][1]]) > 1})
    lm = sorted({M['lev'][c[1][1]]['mech'] for cl in M['C'][v] for c in cl if c[1][0] == 'v'})
    th = [m] + [k for k in lm if k != m]
    scope = (('x', v),) + tuple(tv(k) for k in th if len(M['TH'][k]) > 1) + tuple(('x', p) for p in par); rows = set()
    for tt in itertools.product(*[M['TH'][k] for k in th]):
        T = dict(zip(th, tt))
        for combo in itertools.product(*M['C'][v]):
            if f(kinds[m], T[m], tuple(c[0] for c in combo)) != L['y']: continue
            for pv in itertools.product(*[sorted(S[p]) for p in par]):
                P = dict(zip(par, pv))
                ins = [{c[1][1]} if c[1][0] == 'c' else ({P[c[1][1]]} if c[1][1] in P else S[c[1][1]]) if c[1][0] == 'n' else levset(M, c[1], T[M['lev'][c[1][1]]['mech']]) for c in combo]
                for x in itertools.product(*ins):
                    rows.add((f(kinds[m], T[m], x),) + tuple(T[k] for k in th if len(M['TH'][k]) > 1) + pv)
    return scope, rows
def eliminate(factors, keep):
    """Bucket elimination over relations (sets of tuples). Returns the projection on `keep` and the largest scope seen."""
    F = list(factors); width = 0
    while True:
        vars_ = {x for s, _ in F for x in s} - {keep}
        if not vars_: break
        nb = lambda x: {y for s, _ in F if x in s for y in s} - {x}
        x = min(vars_, key=lambda x: (len(nb(x)), str(x)))  # min-degree
        A = [fr for fr in F if x in fr[0]]; F = [fr for fr in F if x not in fr[0]]
        sc, rows = A[0]
        for s2, r2 in A[1:]: sc, rows = join(sc, rows, s2, r2)
        width = max(width, len(sc)); i = sc.index(x); F.append((sc[:i]+sc[i+1:], {r[:i]+r[i+1:] for r in rows}))
        if any(not r for _, r in F): return set(), width
    out = None
    for s, r in F:
        if not s: continue
        vals = {t[0] for t in r}; out = vals if out is None else out & vals
    return out, width
def join(s1, r1, s2, r2):
    com = [x for x in s1 if x in s2]; i1 = [s1.index(x) for x in com]; i2 = [s2.index(x) for x in com]; rest = [j for j, x in enumerate(s2) if x not in s1]
    idx = {}
    for t in r2: idx.setdefault(tuple(t[j] for j in i2), []).append(t)
    return s1 + tuple(s2[j] for j in rest), {a + tuple(b[j] for j in rest) for a in r1 for b in idx.get(tuple(a[j] for j in i1), ())}
def predict(factors, keep, dom):
    """Cost of bucket elimination under the min-degree order, computed from scopes only (no tables built): sum over buckets of prod |domain|."""
    F = [set(s) for s, _ in factors]; cost = 0
    while True:
        vars_ = set().union(*F) - {keep} if F else set()
        if not vars_: return cost
        x = min(vars_, key=lambda x: (len(set().union(*[s for s in F if x in s]) - {x}), str(x)))
        sc = set().union(*[s for s in F if x in s]); F = [s for s in F if x not in s] + [sc - {x}]; c = 1
        for y in sc: c *= dom[y]
        cost += c
        if cost > 10**12: return cost
def residual_sat(factors, keep):
    """The same residual CSP as a CNF: one-hot per variable, one selector per allowed row. Returns the target's possible values (at most 2 found)."""
    from pysat.solvers import Solver
    n = [0]; lit = {}; C = []
    def new(): n[0] += 1; return n[0]
    vals = {}
    for s, rows in factors:
        for i, x in enumerate(s): vals.setdefault(x, set()).update(r[i] for r in rows)
    for x, vs in vals.items():
        L = [lit.setdefault((x, v), new()) for v in vs]; C.append(L); C += [[-a, -b] for a, b in itertools.combinations(L, 2)]
    for s, rows in factors:
        sel = [new() for _ in rows]; C.append(sel)
        for r, q in zip(rows, sel): C += [[-q, lit[(x, v)]] for x, v in zip(s, r)]
    out = set()
    with Solver('cadical153', bootstrap_with=C) as S:
        while len(out) < 2 and S.solve(assumptions=[-lit[(keep, v)] for v in out]):
            m = set(S.get_model()); out.add(next(v for v in vals[keep] if lit[(keep, v)] in m))
    return out
BUDGET = 2*10**5
def certify(I, trig=False, stats=None, budget=None):
    """Per latch: the unique counterfactual value, else None. Exact for the robust schedule class (same semantics as solve56.certify).
    The uncertain region is split into connected components; a component is solved by bucket elimination per target if the predicted
    cost fits the budget, otherwise by one incremental SAT call per target on that component only."""
    M = build(I, trig)
    if any(not t for t in M['TH'].values()): return {v: None for v in M['order']}
    S = propagate(M); out = {}; st = stats if stats is not None else {}; B = BUDGET if budget is None else budget
    for k in ('certified_by_propagation', 've_calls', 'max_width', 'residual', 'sat_fallback', 'components'): st.setdefault(k, 0)
    U = [v for v in M['order'] if len(S[v]) > 1]
    for v in M['order']:
        if len(S[v]) == 1: out[v] = next(iter(S[v])); st['certified_by_propagation'] += 1
        elif not S[v]: out[v] = None
    F = {u: factor(M, u, S) for u in U}; st['residual'] += len(U)
    par = {u: [x[1] for x in F[u][0] if x[0] == 'x' and x[1] != u] for u in U}
    comp = {}                                              # union-find over shared variables (latches and theta)
    def find(a):
        while comp.setdefault(a, a) != a: comp[a] = comp[comp[a]]; a = comp[a]
        return a
    for u in U:
        for x in F[u][0]: comp[find(('x', u))] = find(x)
    groups = {}
    for u in U: groups.setdefault(find(('x', u)), []).append(u)
    for g in groups.values():
        st['components'] += 1; cones = {}
        for v in g:
            c, todo = set(), [v]
            while todo:
                u = todo.pop()
                if u not in c: c.add(u); todo += par[u]
            cones[v] = c
        dom = {}
        for u in g:
            sc, rows = F[u]
            for i, x in enumerate(sc): dom.setdefault(x, set()).update(r[i] for r in rows)
        dom = {x: len(vs) for x, vs in dom.items()}; cost = 0
        for v in g:
            cost += predict([F[u] for u in cones[v]], ('x', v), dom)
            if cost > B: break
        if cost <= B:
            for v in g:
                vals, w = eliminate([F[u] for u in cones[v]], ('x', v)); st['ve_calls'] += 1; st['max_width'] = max(st['max_width'], w)
                out[v] = next(iter(vals)) if vals and len(vals) == 1 else None
        else:
            st['sat_fallback'] += 1; out.update(component_sat([F[u] for u in g], g))
    return out
def component_sat(factors, targets):
    from pysat.solvers import Solver
    n = [0]; lit = {}; C = []; vals = {}
    def new(): n[0] += 1; return n[0]
    for s, rows in factors:
        for i, x in enumerate(s): vals.setdefault(x, set()).update(r[i] for r in rows)
    for x, vs in vals.items():
        L = [lit.setdefault((x, v), new()) for v in vs]; C.append(L); C += [[-a, -b] for a, b in itertools.combinations(L, 2)]
    for s, rows in factors:
        sel = [new() for _ in rows]; C.append(sel)
        for r, q in zip(rows, sel): C += [[-q, lit[(x, v)]] for x, v in zip(s, r)]
    out = {}
    with Solver('cadical153', bootstrap_with=C) as S:
        if not S.solve(): return {v: None for v in targets}
        for v in targets:
            S.solve(); m = set(S.get_model()); a = next(z for z in vals[('x', v)] if lit[(('x', v), z)] in m)
            out[v] = None if S.solve(assumptions=[-lit[(('x', v), a)]]) else a
    return out
def sets(I, trig=False):
    """Full counterfactual value sets (for checking against the exhaustive oracle)."""
    M = build(I, trig)
    if any(not t for t in M['TH'].values()): return None
    S = propagate(M); out = {}; F = {}
    for v in M['order']:
        if len(S[v]) <= 1: out[v] = set(S[v]); continue
        cone, todo = set(), [v]
        while todo:
            u = todo.pop()
            if u in cone: continue
            cone.add(u); F.setdefault(u, factor(M, u, S)); todo += [x[1] for x in F[u][0] if x[0] == 'x' and x[1] != u]
        out[v] = eliminate([F[u] for u in cone], ('x', v))[0]
    return out
