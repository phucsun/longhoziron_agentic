"""Exact counterfactual recovery by certified cuts and min-plus elimination, and the comparison algorithms.
Every solver returns {variable: value or None} on the variables that the agent's write can structurally reach;
None = refuse. Costs count contract violations; a value is committed iff no other value has cost <= k."""
from itertools import product
import numpy as np
from model import *
INF = 99
class TooBig(Exception): pass

class Prob:
    """Public data after local abduction. rows(m, x, y)[theta, x'..., y'] = 1 iff some u with f(theta,x,u)=y gives y' at x'."""
    def __init__(s, I, k=0, extended=None, arbitrary=None, precedent=True, reserve=None):
        s.I, s.k = I, k; s.pre, s.final = I.factual(); s.T, s.cost, s.free = [], [], []
        for kd in I.mechs:
            th = list(NOMINAL[kd]); c = [0]*len(th)
            if extended is not None: th += EXTENDED[kd]; c += [extended]*len(EXTENDED[kd])
            T_ = table(kd, th); m_ = len(s.T); s.T.append(T_[..., [QUIET[kd]]] if I.det and I.det[m_] else T_); s.cost.append(np.array(c, np.int16)); s.free.append(False)
            if arbitrary is not None: s.cost[-1] = np.append(s.cost[-1], np.int16(arbitrary)); s.free[-1] = True
        for m, x, y in list(I.history)+list(I.prefix): s._filter(m, x, y)
        # precedent: what an undeclared but deterministic mechanism is already known to do in this log
        s.pre_, s.torn = [{} for _ in I.mechs], set()
        def seen(m, x, y):
            if I.det and I.det[m] and s.pre_[m].setdefault(x, y) != y: s.torn.add(m)
        for r in I.prefix: seen(*r)
        s.xs = []
        for e, st in zip(I.events, s.pre):
            s.xs.append([tuple(st[i] for i in r) for _, r in e.cands])
            if len(e.cands) == 1 and e.cands[0][0] is not None: s._filter(e.cands[0][0], s.xs[-1][0], e.y); seen(e.cands[0][0], s.xs[-1][0], e.y)
        for m in s.torn:                                  # same input, two outputs: no deterministic function at all
            if s.free[m]: s.cost[m][-1] = INF
        if not precedent: s.pre_ = [{} for _ in I.mechs]
        # drop refuted parameters; a mechanism whose cheapest surviving explanation costs c uses c of the budget
        s.spent = 0; s.keep = []
        for m, c in enumerate(s.cost):
            keep = np.flatnonzero(c < INF); s.keep.append(keep); s.cost[m] = c[keep]
            if len(keep): s.spent += int(s.cost[m].min()); s.cost[m] = s.cost[m]-s.cost[m].min()
            else: s.spent = INF
        # reserve=r: refutations found in the log are paid for, r more undetected violations are tolerated
        # an unattributed write that no candidate explains is a refutation too, of one of its candidates (which one is unknown)
        s._R = {}; joint = [f for f in (evidence(s, j) for j in range(len(I.events))) if f] if s.spent < INF else []; s.joint = 0
        if joint:
            F = joint+[((t,), s.cost[t[1]]) for t in {t for sc, _ in joint for t in sc}]
            dims = {t: a.shape[i] for sc, a in F for i, t in enumerate(sc)}; s.joint = int(eliminate(F+[(('one',), np.zeros(1, np.int16))], {**dims, 'one': 1}, 'one', INF)[0])
        if s.joint >= INF: s.spent = INF
        s.b = k-s.spent if reserve is None else (reserve+s.joint if s.spent < INF else -1); s._R = {}
        for m in range(len(s.cost)):                       # parameters above the budget can never matter
            q = s.cost[m] <= max(s.b, 0); s.keep[m] = s.keep[m][q]; s.cost[m] = s.cost[m][q]
        s.broken = s.b < s.joint
    def _filter(s, m, x, y):
        ok = (s.T[m][(slice(None),)+x] == y).any(-1); s.cost[m][:len(ok)][~ok] = INF
    def rows(s, m, x, y):
        key = m, x, y
        if key not in s._R:
            T = s.T[m]; n = T.shape[0]; K = s.keep[m]; ar = T.ndim-2; K0 = K[K < n]
            ok = T[(slice(None),)+x][K0] == y                                  # theta, u
            A = (T[K0][..., None, :] == np.arange(D)[:, None])                 # theta, x', y', u
            Q = (A & ok.reshape((len(K0),)+(1,)*(ar+1)+(T.shape[-1],))).any(-1)
            if len(K0) < len(K):                                             # arbitrary mechanism: anything, except at x
                L = np.ones((1,)+(D,)*(ar+1), bool)
                for x_, y_ in {x: y, **s.pre_[m]}.items(): L[(0,)+x_] = np.arange(D) == y_
                if s.pre_[m].get(x, y) != y: L[:] = False                    # contradicts its own precedent
                Q = np.concatenate([Q, L])
            s._R[key] = Q
        return s._R[key]
    def explains(s, m, x, y): return s.rows(m, x, y).reshape(len(s.keep[m]), -1).any(1)

def reach(P):
    """Static slice: writer node of every read, structurally dirty events, final writers. Node -1 = agent variable, None = clean."""
    I = P.I; cur = [None]*I.n_vars; cur[I.agent] = -1; par = []; dirty = []
    for e in I.events:
        p = [tuple(cur[i] for i in r) for _, r in e.cands]; par.append(p); d = any(q is not None for t in p for q in t); dirty.append(d)
        cur[e.var] = len(par)-1 if d else None
    return par, dirty, cur

def local(P, additive=True):
    """Forward lower bounds L[j][v] <= min cost of a world where event j writes v. Sound for every graph, exact on trees."""
    I = P.I; clean = I.init[I.agent]; L, up = [], []
    cur = [None]*I.n_vars; cur[I.agent] = -1; node = {-1: ({clean: 0}, frozenset())}
    for j, e in enumerate(I.events):
        fact = P.pre[j]; best = {}; U_ = set()
        for (m, r), x in zip(e.cands, P.xs[j]):
            if m is None: best[e.y] = 0; continue
            ps = [cur[i] for i in r]; nd = [node[p] for p in ps if p is not None]
            if all(p is None or node[p][0].keys() == {x[i]} for i, p in enumerate(ps)):
                if P.explains(m, x, e.y).any(): best[e.y] = 0
                continue
            ids = sorted({p for p in ps if p is not None}); anc = [node[p][1] for p in ids]
            allu = frozenset().union(*anc); disj = additive and sum(map(len, anc)) == len(allu); own = additive and m not in allu
            Q = P.rows(m, x, e.y); c = P.cost[m]; U_ |= allu | {m}
            for vals in product(*[node[p][0].items() for p in ids]):
                b = [w for _, w in vals]; base = sum(b) if disj else max(b); v = dict(zip(ids, [q for q, _ in vals]))
                x2 = tuple(x[i] if p is None else v[p] for i, p in enumerate(ps)); q = Q[(slice(None),)+x2]     # theta, y'
                t = np.where(q, c[:, None], INF).min(0)
                for y in range(D):
                    if t[y] < INF:
                        w = base+int(t[y]) if own else max(base, int(t[y]))
                        if w <= P.b and w < best.get(y, INF): best[y] = w
        if len(best) == 1: U_ = set(); best = {next(iter(best)): 0}
        if best.keys() == {e.y}: cur[e.var] = None
        else: cur[e.var] = j
        node[j] = (best, frozenset(U_)); L.append(best)
    return L, cur, node

def eliminate(factors, dims, target, cap, limit=5e7, stats=None):
    """Min-plus variable elimination, greedy min-size order. factors: [(scope, array)]."""
    F = [(tuple(s), a) for s, a in factors]; V = {v for s, _ in F for v in s}-{target}
    if stats is not None: stats.setdefault('table', 0)
    nb = {v: set() for v in V | {target}}
    for s, _ in F:
        for v in s: nb[v] |= set(s)
    size = lambda v: float(np.prod([float(dims[q]) for q in nb[v]])) if nb[v] else 1.
    sz = {v: size(v) for v in V}
    while V:
        v = min(V, key=lambda q: (sz[q], str(q))); B = [f for f in F if v in f[0]]; F = [f for f in F if v not in f[0]]
        sc = sorted(nb[v]-{v}, key=str)+[v]
        if stats is not None: stats['table'] = max(stats['table'], sz[v]); stats['work'] = stats.get('work', 0)+sz[v]*len(B)
        if sz[v] > limit: raise TooBig
        acc = combine(B, sc, dims, cap); F.append((tuple(sc[:-1]), acc.min(-1))); V.discard(v)
        for q in sc[:-1]: nb[q] |= set(sc); nb[q].discard(v)
        for q in sc[:-1]:
            if q in sz and q in V: sz[q] = size(q)
    return combine(F, [target], dims, cap)
def combine(B, sc, dims, cap):
    acc = np.zeros([dims[q] for q in sc], np.int16); pos = {q: i for i, q in enumerate(sc)}
    for s, a in B:
        if not s: acc += int(a); continue
        o = sorted(range(len(s)), key=lambda i: pos[s[i]]); b = a.transpose(o); sh = [1]*len(sc)
        for i in o: sh[pos[s[i]]] = a.shape[i]
        acc = acc+b.reshape(sh)
    return np.minimum(acc, cap)

def factor(P, j, node_of, doms):
    """phi_j over (theta_m of every candidate, dirty parents, x'_j), restricted to doms."""
    e = P.I.events[j]; ys = doms[j]; sc = []
    for (m, r) in e.cands:
        if m is not None and ('t', m) not in sc: sc.append(('t', m))
    pars = sorted({p for t in node_of[j] for p in t if p is not None}); sc += pars+[j]
    dims = [len(P.keep[q[1]]) if isinstance(q, tuple) else len(doms[q]) for q in sc]; best = np.full(dims, INF, np.int16)
    for (m, r), x, ps in zip(e.cands, P.xs[j], node_of[j]):
        if m is None:
            if e.y in ys: best[..., ys.index(e.y)] = 0
            continue
        Q = P.rows(m, x, e.y); own = sorted({p for p in ps if p is not None}); idx = list(product(*[range(len(doms[p])) for p in own]))
        A = np.full([len(P.keep[m])]+[len(doms[p]) for p in own]+[len(ys)], INF, np.int16)
        for t in idx:
            v = {p: doms[p][i] for p, i in zip(own, t)}; x2 = tuple(x[i] if p is None else v[p] for i, p in enumerate(ps))
            A[(slice(None),)+t] = np.where(Q[(slice(None),)+x2][:, ys], 0, INF)
        s2 = [('t', m)]+own+[j]; sh = [A.shape[s2.index(q)] if q in s2 else 1 for q in sc]
        best = np.minimum(best, A.transpose([s2.index(q) for q in sc if q in s2]).reshape(sh))
    return sc, best
def evidence(P, j):
    """An unattributed write whose value nobody but its candidates can explain constrains their parameters jointly."""
    e = P.I.events[j]
    if len(e.cands) == 1 or any(m is None for m, _ in e.cands): return None
    ok = [(('t', m), P.explains(m, x, e.y)) for (m, _), x in zip(e.cands, P.xs[j])]
    if any(o.all() for _, o in ok): return None
    sc = []
    for q, _ in ok:
        if q not in sc: sc.append(q)
    A = np.full([len(P.keep[q[1]]) for q in sc], INF, np.int16)
    for q, o in ok: A = np.where(o.reshape([-1 if s == q else 1 for s in sc]), 0, A)
    return sc, A.astype(np.int16)

def solve(P, use_cuts=True, use_quotient=True, stats=None, limit=5e7):
    """The proposed algorithm. use_cuts=False, use_quotient=False is textbook elimination on the statically sliced graph."""
    I = P.I; par, dirty, last = reach(P); out = {v: None for v in range(I.n_vars) if last[v] is not None}
    if P.broken: return out
    if last[I.agent] == -1: out[I.agent] = I.init[I.agent]
    doms, const = {}, {-1: I.init[I.agent]}
    if use_cuts:
        L, _, _ = local(P)
        for j, b in enumerate(L):
            if dirty[j]:
                if not b: return out                        # no world within budget
                doms[j] = sorted(b)
                if len(b) == 1: const[j] = doms[j][0]
    else: doms = {j: list(range(D)) for j in range(len(I.events)) if dirty[j]}
    todo = [v for v in out if last[v] != -1]
    # constants leave the graph: they are substituted into the reads
    doms2 = {**doms, **{j: [c] for j, c in const.items()}}
    ev = [f for f in (evidence(P, j) for j in range(len(I.events))) if f]
    comp = {}
    for v in todo:
        j = last[v]
        if j in const and not (ev and not use_cuts): out[v] = const[j]; continue
        G, st = set(), [j]
        while st:
            q = st.pop()
            if q in G or q in const: continue
            G.add(q); st += [p for t in par[q] for p in t if p is not None and p not in const]
        F = []
        for q in sorted(G):
            sc, a = factor(P, q, par, doms2); keep = [i for i, s in enumerate(sc) if not (s in const)]
            F.append((tuple(sc[i] for i in keep), a.reshape([a.shape[i] for i in keep])))
        F += ev; th = {s for sc, _ in F for s in sc if isinstance(s, tuple)}
        F += [((t,), P.cost[t[1]]) for t in th]; dims = {s: a.shape[i] for sc, a in F for i, s in enumerate(sc)}
        if use_quotient: F, dims = quotient(F, dims, th)
        if stats is not None: stats['nodes'] = stats.get('nodes', 0)+len(G); stats['theta'] = max(stats.get('theta', 0), max([dims[t] for t in th], default=0))
        c = eliminate(F, dims, j, P.b+1, limit, stats); vals = [doms[j][i] for i in np.flatnonzero(c <= P.b)]
        if len(vals) == 1: out[v] = vals[0]
    return out
def quotient(F, dims, th):
    """Merge parameters that act identically on every counterfactual input that can still occur."""
    for t in th:
        use = [(i, sc.index(t)) for i, (sc, a) in enumerate(F) if t in sc and len(sc) > 1]; un = next(a for sc, a in F if sc == (t,))
        if not use: continue
        sig = np.concatenate([np.moveaxis(F[i][1], ax, 0).reshape(dims[t], -1) for i, ax in use], 1); cls = {}
        for r in range(dims[t]): cls.setdefault(sig[r].tobytes(), []).append(r)
        rep = [min(g, key=lambda r: un[r]) for g in cls.values()]
        if len(rep) < dims[t]:
            F = [(sc, a.take(rep, sc.index(t))) if t in sc else (sc, a) for sc, a in F]; dims = {**dims, t: len(rep)}
    return F, dims

# ---- comparison algorithms
def local_only(P, stats=None):
    """The #0053 / test_reading rule carried to many writes: each write judged alone, sets propagated, no joint reasoning."""
    _, dirty, last = reach(P); out = {v: None for v in range(P.I.n_vars) if last[v] is not None}
    if P.broken: return out
    L, _, _ = local(P)
    for v in out:
        if last[v] == -1: out[v] = P.I.init[v]
        elif len(L[last[v]]) == 1: out[v] = next(iter(L[last[v]]))
    return out
def owner(P, stats=None):
    """Last writer keeps its recorded value."""
    _, _, last = reach(P); return {v: P.I.init[v] if last[v] == -1 else P.final[v] for v in range(P.I.n_vars) if last[v] is not None}
def stateset(P, shared=False, cap=2048, stats=None):
    """Replay over sets of joint states. shared=False: Huang et al. 2026 Eq. 6, operations retained per write independently.
    shared=True: the exact version, the state also carries every parameter already used."""
    I = P.I; par, dirty, last = reach(P); out = {v: None for v in range(I.n_vars) if last[v] is not None}
    if P.broken: return out
    W = {(I.init, (-1,)*len(I.mechs)): 0}
    for j, e in enumerate(I.events):
        N = {}
        for (st, th), w in W.items():
            for (m, r), x in zip(e.cands, P.xs[j]):
                if m is None: res = [(e.y, th, w)]
                else:
                    x2 = tuple(st[i] for i in r); Q = P.rows(m, x, e.y)[(slice(None),)+x2]; c = P.cost[m]
                    if not shared: res = [(int(y), th, w+int(c[Q[:, y]].min())) for y in np.flatnonzero(Q.any(0))]
                    else: res = [(int(y), th if th[m] >= 0 else th[:m]+(t,)+th[m+1:], w if th[m] >= 0 else w+int(c[t]))
                                 for t in ([th[m]] if th[m] >= 0 else range(len(c))) for y in np.flatnonzero(Q[t])]
                for y, t2, w2 in res:
                    if w2 <= P.b:
                        key = (st[:e.var]+(y,)+st[e.var+1:], t2)
                        if w2 < N.get(key, INF): N[key] = w2
            if len(N) > cap: raise TooBig
        W = N
    if stats is not None: stats['states'] = len(W)
    for v in out:
        q = {s[v] for s, _ in W}
        if len(q) == 1: out[v] = q.pop()
    return out
def sat(P, stats=None, coupled=False, cut=False):
    """CaDiCaL on the same abducted relations and the same static slice; two calls per coordinate."""
    from pysat.solvers import Solver; from pysat.card import CardEnc
    I = P.I; par, dirty, last = reach(P); out = {v: None for v in range(I.n_vars) if last[v] is not None}
    if P.broken: return out
    todo, use = [v for v in out if last[v] != -1], None
    if last[I.agent] == -1: out[I.agent] = I.init[I.agent]
    if cut:                                              # same certified cuts as solve(); only the residual is encoded
        L, _, _ = local(P); fixed = {j for j, b in enumerate(L) if dirty[j] and len(b) == 1}; st = []
        if any(dirty[j] and not b for j, b in enumerate(L)): return out
        for v in todo:
            if last[v] in fixed: out[v] = next(iter(L[last[v]]))
            else: st.append(last[v])
        todo = [v for v in todo if last[v] not in fixed]; use = set()
        if not todo: return out
        while st:
            q = st.pop()
            if q in use or q in fixed: continue
            use.add(q); st += [p for t in par[q] for p in t if p is not None and p != -1]
    n = [0]; new = lambda: (n.__setitem__(0, n[0]+1), n[0])[1]; C = []
    th = [[new() for _ in q] for q in P.keep]; X = {j: [new() for _ in range(D)] for j in range(len(dirty)) if dirty[j] and (use is None or j in use or j in fixed)}
    one = lambda q: C.append(q) or [C.append([-a, -b]) for i, a in enumerate(q) for b in q[:i]]
    for q in list(th)+list(X.values()): one(q)
    if cut: C += [[-X[j][y]] for j in X for y in range(D) if y not in L[j]]
    pay = [t for q, c in zip(th, P.cost) for t, w in zip(q, c) for _ in range(int(w))]      # weight = repeated literals
    for j, e in enumerate(I.events):
        if not dirty[j] and (len(e.cands) == 1 or any(m is None for m, _ in e.cands)): continue
        if dirty[j] and use is not None and j not in use:    # outside the cone, but its record still constrains the parameters
            f = evidence(P, j)
            if f:
                for ix in np.argwhere(f[1] >= INF): C.append([-th[q[1]][i] for q, i in zip(f[0], ix)])
            continue
        sel = [new() for _ in e.cands] if len(e.cands) > 1 else None
        if sel: C.append(sel)
        for i, ((m, r), x) in enumerate(zip(e.cands, P.xs[j])):
            g = [-sel[i]] if sel else []
            if m is None: C.append(g+[X[j][e.y]]); continue
            ps = par[j][i]; Q = P.rows(m, x, e.y); own = sorted({p for p in ps if p is not None and p != -1})
            for val in (product(range(D), repeat=len(own)) if not cut else product(*[sorted(L[p]) for p in own])):
                v = dict(zip(own, val)); v[-1] = I.init[I.agent]; x2 = tuple(x[a] if p is None else v[p] for a, p in enumerate(ps)); h = g+[-X[p][v[p]] for p in own]
                for t, tv in enumerate(th[m]):
                    q = Q[(t,)+x2]
                    if not dirty[j]:
                        if not q.any(): C.append(h+[-tv])
                    elif not q.all(): C.append(h+[-tv]+[X[j][y] for y in np.flatnonzero(q)])
    if coupled:                                          # one unknown value per (undeclared deterministic mechanism, unseen input)
        g = {}
        for j, e in enumerate(I.events):
            if not dirty[j] or len(e.cands) > 1 or e.cands[0][0] is None: continue
            m, x, ps = e.cands[0][0], P.xs[j][0], par[j][0]
            if not (P.free[m] and I.det[m]) or P.keep[m][-1] != P.T[m].shape[0]: continue
            own = sorted({p for p in ps if p is not None and p != -1})
            for val in product(range(D), repeat=len(own)):
                v = dict(zip(own, val)); v[-1] = I.init[I.agent]; x2 = tuple(x[a] if p is None else v[p] for a, p in enumerate(ps))
                if x2 in P.pre_[m] or x2 == x: continue
                if (m, x2) not in g: g[m, x2] = [new() for _ in range(D)]; one(g[m, x2])
                for y in range(D): C.append([-th[m][-1]]+[-X[p][v[p]] for p in own]+[-g[m, x2][y], X[j][y]])
    if pay:
        dup = []
        for t in pay: a = new(); C.append([-t, a]); dup.append(a)
        if P.b < len(dup): E = CardEnc.atmost(dup, P.b, top_id=n[0]); C += E.clauses
    with Solver('cadical153', bootstrap_with=C) as S:
        for v in todo:
            j = last[v]
            if not S.solve(): continue
            mod = set(S.get_model()); y = next(y for y in range(D) if X[j][y] in mod)
            if not S.solve(assumptions=[-X[j][y]]): out[v] = y
    return out
def cut_exact(P, stats=None, limit=2e5):
    """Certified cuts, then elimination while tables stay small, otherwise SAT on the residual."""
    try: return solve(P, use_quotient=False, stats=stats, limit=limit)
    except TooBig: return sat(P, cut=True)
def enumerate_worlds(P, cap=3e5):
    """Independent oracle: every parameter vector, writer identity and u, full simulation, no abduction tables."""
    I = P.I; th = [list(range(len(q))) for q in P.keep]; seen = {}; total = np.prod([float(len(q)) for q in th])
    if total > cap: raise TooBig
    par, _, last = reach(P); out = {v: set() for v in range(I.n_vars) if last[v] is not None}
    if P.broken: return {v: None for v in out}
    for t in product(*th):
        w = sum(int(P.cost[m][i]) for m, i in enumerate(t))
        if w > P.b: continue
        S = {I.init}
        for j, e in enumerate(I.events):
            N = set()
            for (m, r), x in zip(e.cands, P.xs[j]):
                if m is None: N |= {s[:e.var]+(e.y,)+s[e.var+1:] for s in S}; continue
                i = P.keep[m][t[m]]; T = P.T[m]
                if i == T.shape[0]:
                    for s in S: N |= {s[:e.var]+(y,)+s[e.var+1:] for y in np.flatnonzero(P.rows(m, x, e.y)[(t[m],)+tuple(s[a] for a in r)]).tolist()}
                    continue
                for u in range(T.shape[-1]):
                    if T[(i,)+x+(u,)] == e.y:
                        N |= {s[:e.var]+(int(T[(i,)+tuple(s[a] for a in r)+(u,)]),)+s[e.var+1:] for s in S}
            S = N
            if len(S) > cap: raise TooBig
        for v in out: out[v] |= {s[v] for s in S}
    return {v: q.pop() if len(q) == 1 else None for v, q in ((v, set(q)) for v, q in out.items())}
