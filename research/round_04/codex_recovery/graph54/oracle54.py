"""World-by-world oracle written from the definitions only: uses FAM/NOMINAL formulas and the raw log, none of solve.Prob.
An undeclared mechanism is a real function: a lazily filled table for deterministic ones, a fresh value per write otherwise."""
import random, sys, time
from collections import Counter
from itertools import product, combinations
from model import *
import solve as S
def oracle(I, b, reserve=False, cap=60000):
    det = I.det or (False,)*len(I.mechs); us = lambda m: [QUIET[I.mechs[m]]] if det[m] else range(U)
    f = lambda m, t, x, u: FAM[I.mechs[m]][1](t, x, u)
    pre = []; s = list(I.init); s[I.agent] = I.bad
    for e in I.events: pre.append(tuple(s)); s[e.var] = e.y
    own = [[] for _ in I.mechs]; new = [[] for _ in I.mechs]
    for m, x, y in I.history: own[m].append((x, y))
    for m, x, y in I.prefix: own[m].append((x, y)); new[m].append((x, y))
    for e, p in zip(I.events, pre):
        if len(e.cands) == 1 and e.cands[0][0] is not None: m, r = e.cands[0]; q = (tuple(p[i] for i in r), e.y); own[m].append(q); new[m].append(q)
    good = [[t for t in NOMINAL[k] if all(any(f(m, t, x, u) == y for u in us(m)) for x, y in own[m])] for m, k in enumerate(I.mechs)]
    refuted = [m for m, g in enumerate(good) if not g]; left = b if reserve else b-len(refuted)
    if left < 0: return None
    for m in refuted:                                    # not even an arbitrary deterministic function fits
        if det[m] and len(dict(new[m])) < len(set(new[m])): return None
    seen = Counter(); outs = {}; work = [0]
    first = None                                         # reserve: b beyond the cheapest explanation of the log
    for r in range((len(good) if reserve else left)+1):
        if reserve and first is not None and r > first+b: break
        for extra in combinations([m for m in range(len(good)) if good[m]], r):
            wild = set(refuted) | set(extra)
            if any(det[m] and len(dict(new[m])) < len(set(new[m])) for m in wild): continue
            for th in product(*[[None] if m in wild else good[m] for m in range(len(good))]):
                def go(j, st, tabs):
                    work[0] += 1
                    if work[0] > cap: raise S.TooBig
                    if j == len(I.events):
                        for v in range(I.n_vars): outs.setdefault(v, set()).add(st[v])
                        return
                    e = I.events[j]
                    for m, rd in e.cands:
                        nx = lambda y, tb: go(j+1, st[:e.var]+(y,)+st[e.var+1:], tb)
                        if m is None: nx(e.y, tabs); continue
                        x, x2 = tuple(pre[j][i] for i in rd), tuple(st[i] for i in rd)
                        if th[m] is not None:
                            for y in {f(m, th[m], x2, u) for u in us(m) if f(m, th[m], x, u) == e.y}: nx(y, tabs)
                        elif not det[m]:
                            for y in ([e.y] if x2 == x else range(D)): nx(y, tabs)
                        else:
                            T = dict(tabs)
                            if T.setdefault((m, x), e.y) != e.y: continue
                            if (m, x2) in T: nx(T[m, x2], tuple(T.items()))
                            else:
                                for y in range(D): nx(y, tuple({**T, (m, x2): y}.items()))
                go(0, I.init, tuple(((m, x), y) for m in wild if det[m] for x, y in new[m]))
        if outs and first is None: first = r
    return outs
if __name__ == '__main__':
    R = random.Random('oracle'+sys.argv[1]); b, res = int(sys.argv[2]), int(sys.argv[3]); C = Counter(); t0 = time.time(); amb = [0, .4] if len(sys.argv) < 5 else [0]
    while time.time()-t0 < 25:
        I, T = generate(R, n=R.randrange(2, 6), n_vars=R.randrange(2, 5), n_mech=R.randrange(1, 4), unattributed=R.choice(amb), literal=.1, episodes=R.randrange(3), n_pre=R.choice([0, 5]), violate=R.choice([0, 1]), how=R.choice(['param', 'branch', 'stale', 'hidden']))
        try: o = oracle(I, b, bool(res))
        except S.TooBig: C['skipped'] += 1; continue
        a = S.solve(S.Prob(I, k=b, arbitrary=1, reserve=b if res else None)); C['cases'] += 1; AMB = any(len(e.cands) > 1 for e in I.events); tight = S.sat(S.Prob(I, k=b, arbitrary=1, reserve=b if res else None), coupled=True)
        for v in a:
            truth = None if o is None or len(o.get(v, ())) != 1 else next(iter(o[v])); C['coords'] += 1
            C['agree'] += a[v] == truth; C['UNSOUND'] += a[v] is not None and a[v] != truth; C['over-refusal'+(', ambiguous log' if AMB else ', attributed log')] += a[v] is None and truth is not None
            C['TIGHT UNSOUND'] += tight[v] is not None and tight[v] != truth; C['tight over-refusal, ambiguous log' if AMB else 'tight over-refusal, attributed log'] += tight[v] is None and truth is not None
            C['committed'] += truth is not None
    print(sys.argv[1:], dict(C))
