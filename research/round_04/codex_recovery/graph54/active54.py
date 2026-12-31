"""Refinement after the first confirmation: a refusal names the missing record; an isolated run of one deterministic mechanism supplies it.
The run (m, x') -> y' is appended to the log prefix, i.e. it becomes a precedent. Solver unchanged (solve.py is locked).
active54.py SEED N -> one JSON line per (condition, policy)."""
import json, random, sys
from collections import defaultdict
import copy, model
from solve import *
from struct54 import fan
# the true mechanisms, for simulating a run only; the locked generator does not export them
_src = open(model.__file__).read(); _a = '    return Instance(n_vars, init, a, bad'; assert _src.count(_a) == 1
_ns = {'__name__': 'model_probe'}; sys.modules['model_probe'] = type(sys)('model_probe'); exec(_src.replace(_a, '    EXPORT.update(fns=fns, hidden=hidden)\n'+_a).replace('Instance(n_vars, init, a, bad', 'INST(n_vars, init, a, bad').replace(' Truth(th, us, who, tuple(c)', ' TRUTH(th, us, who, tuple(c)'), _ns)
_ns.update(EXPORT={}, INST=model.Instance, TRUTH=model.Truth)
class Lab:
    def __init__(s, R, how, **kw):
        if how == 'fan': s.I, s.t = fan(R, **kw); s.fns = [(lambda x, u, t=t, k=k: FAM[k][1](t, x, u)) for t, k in zip(s.t.theta, s.I.mechs)]; s.hidden = {}
        else: s.I, s.t = _ns['generate'](R, how=how, **kw); s.fns, s.hidden = _ns['EXPORT']['fns'], dict(_ns['EXPORT']['hidden'])
        s.pre, _ = s.I.factual()
    def run(s, j, x):                                    # sandbox = logged state before write j, declared inputs replaced by x
        m, r = s.I.events[j].cands[0]; y = s.fns[m](x, QUIET[s.I.mechs[m]]); s.n += 1
        if m in s.hidden:
            st = list(s.pre[j])
            for i, v in zip(r, x): st[i] = v
            y = clip(y+st[s.hidden[m]])
        return int(y)
def cone(P, const=()):
    par, dirty, last = reach(P); G, st = set(), [j for j in last if j is not None and j != -1]
    while st:
        q = st.pop()
        if q in G or q in const or q == -1: continue
        G.add(q); st += [p for t in par[q] for p in t if p is not None]
    return par, dirty, last, G
def able(I, j): c = I.events[j].cands; return len(c) == 1 and c[0][0] is not None and I.det[c[0][0]]
def rerun(L, memo):
    """Selective re-execution (RETRO style): run every needed write whose input changed; memo = never run the same input twice, use the log."""
    I = L.I; P = Prob(I, k=0, arbitrary=1, reserve=0); par, dirty, last, G = cone(P); val = {-1: I.init[I.agent]}; tab = [dict(q) for q in P.pre_] if memo else [{} for _ in I.mechs]
    for j in sorted(G):
        e = I.events[j]
        if len(e.cands) > 1: continue
        if e.cands[0][0] is None: val[j] = e.y; continue
        x, ps, m = P.xs[j][0], par[j][0], e.cands[0][0]
        if any(p is not None and p not in val for p in ps): continue
        x2 = tuple(x[i] if p is None else val[p] for i, p in enumerate(ps))
        if x2 == x: val[j] = e.y
        elif I.det[m]:
            if x2 not in tab[m]: y = L.run(j, x2); tab[m].update({x2: y} if memo else {}); val[j] = y
            else: val[j] = tab[m][x2]
    return {v: val.get(j) for v, j in enumerate(last) if j is not None}
def active(L, reserve, budget=99):
    """Solve; while a coordinate is refused, run the first uncertified write whose inputs are already certified; solve again."""
    I = copy.copy(L.I); I.prefix = list(I.prefix)
    while True:
        P = Prob(I, k=0, arbitrary=1, reserve=reserve); a = cut_exact(P)
        if P.broken or all(q is not None for q in a.values()) or L.n >= budget: return a
        B, _, _ = local(P); par, dirty, last = reach(P); val = {-1: I.init[I.agent], **{j: next(iter(b)) for j, b in enumerate(B) if dirty[j] and len(b) == 1}}
        G, st = set(), [last[v] for v in a if a[v] is None]
        while st:
            q = st.pop()
            if q in G or q in val: continue
            G.add(q); st += [p for t in par[q] for p in t if p is not None]
        todo = [j for j in sorted(G) if able(I, j) and all(p is None or p in val for p in par[j][0])]
        for j in todo:
            m = I.events[j].cands[0][0]; x = tuple(P.xs[j][0][i] if p is None else val[p] for i, p in enumerate(par[j][0]))
            if x not in P.pre_[m]: I.prefix.append((m, x, L.run(j, x))); break
        else: return a
POL = {'passive_b0': lambda L: active(L, 0, 0), 'passive_b1': lambda L: active(L, 1, 0), 'one_run_b1': lambda L: active(L, 1, 1), 'active_b0': lambda L: active(L, 0), 'active_b1': lambda L: active(L, 1),
       'rerun': lambda L: rerun(L, False), 'rerun_memo': lambda L: rerun(L, True)}
BASE = dict(n=25, n_vars=8, n_mech=5, literal=0.08, unattributed=0.1, n_pre=25)
COND = {'none': ('none', BASE), 'branch': ('branch', dict(BASE, violate=1)), 'stale': ('stale', dict(BASE, violate=1)), 'hidden': ('hidden', dict(BASE, violate=1)),
        'none_det': ('none', dict(BASE, p_det=1., unattributed=0.)), 'branch_det': ('branch', dict(BASE, violate=1, p_det=1., unattributed=0.)), 'long_det': ('branch', dict(BASE, violate=1, p_det=1., unattributed=0., n=100, n_pre=0)),
        'fan_det': ('fan', dict(W=6, layers=2, groups=2, p_det=1.))}
if __name__ == '__main__':
    seed, N = sys.argv[1], int(sys.argv[2])
    for c, (how, kw) in COND.items():
        R = random.Random(f'{seed}/{c}'); T = {p: defaultdict(int) for p in POL}
        for _ in range(N):
            L = Lab(R, how, **kw)
            for p, f in POL.items():
                L.n = 0; a = f(L); q = T[p]; q['cases'] += 1; q['coords'] += len(a); q['commit'] += sum(v is not None for v in a.values())
                w = sum(a[v] is not None and a[v] != L.t.target[v] for v in a); q['wrong'] += w; q['case_wrong'] += w > 0; q['runs'] += L.n; q['full'] += all(v is not None for v in a.values())
        for p in POL: print(json.dumps(dict(cond=c, method=p, seed=seed, **T[p])), flush=True)
