"""Certified recovery with hidden read positions. Unknowns: shared parameters, one position per read, and (robust) the level controllers' own timing.
Positions are merged into classes: two positions are one class iff they expose the same recorded value and the same counterfactual node."""
import itertools, time
from pysat.solvers import Solver
from asim import f, D
class Enc:
    def __init__(s, I, delta=None, robust=True, collapse=True, share=True, exact_delay=None, trig=False):
        s.I, s.dl, s.rob, s.col, s.share, s.ex = I, I['delta'] if delta is None else delta, robust, collapse, share, exact_delay
        s.n = 0; s.C = []; s.src = {f's{i}': [(0, v, True)] for i, v in enumerate(I['src0'])}
        for e in I['log']: s.src[e['var']].append((e['slot'], e['value'], e['who'] != 'agent'))
        s.lev = {L['var']: L for L in I['levels']}; s.lat = {L['var']: L for L in I['latches']}; s.node = {}; s.memo = {}; s.trig = trig; s.stats = dict(classes=0, positions=0)
        s.th = [s.onehot(len(t)) for t in I['thetas']]
        for L in I['levels']: s.level_evidence(L)
        for L in sorted(I['latches'], key=lambda L: L['slot']): s.latch(L)
    def new(s): s.n += 1; return s.n
    def onehot(s, k):
        v = [s.new() for _ in range(k)]; s.C.append(list(v)); s.C += [[-a, -b] for a, b in itertools.combinations(v, 2)]; return v
    def at(s, var, p, cf):
        if var in s.src:
            r = None
            for t, v, keep in s.src[var]:
                if t <= p or t == 0:
                    if not cf or keep: r = v
            return r
        if var in s.lat: L = s.lat[var]; return 0 if p < L['slot'] else (('n', var) if cf else L['y'])
        if var not in s.lev: return 0                     # a latch that never fired: later legitimate writes are the same in both worlds, so it does not fire there either
        L = s.lev[var]; w = [x for x in L['writes'] if x['slot'] <= p]
        if not cf: return w[-1]['value'] if w else L['init']
        if s.rob: return ('v', var, p)
        return ('w', var, w[-1]['slot']) if w else L['init_cf']
    def window(s, slot): return [slot-1-s.ex] if s.ex is not None else range(slot-1-s.dl, slot)
    def classes(s, var, ps):
        out = {}
        for p in ps:
            c = s.at(var, p, True)
            if s.rob and s.col and isinstance(c, tuple) and c[0] == 'v': c = s.vclass(var, p)
            k = (s.at(var, p, False), c)
            out.setdefault(k if s.col else (k, p), k)
        s.stats['classes'] += len(out); s.stats['positions'] += len(list(ps)) if not isinstance(ps, range) else len(ps); return list(out.values())
    def theta(s, m, own):
        if s.share: return s.th[m], s.I['thetas'][m]
        if own not in s.memo: s.memo[own] = s.onehot(len(s.I['thetas'][m]))
        return s.memo[own], s.I['thetas'][m]
    def vclass(s, var, p):                                # which source values a level controller may have combined by position p
        L = s.lev[var]; lo = p-s.I['Lam']-s.dl
        return ('V', var, tuple(tuple(sorted({s.at(r, q, True) for q in range(lo, p+1)})) for r in L['reads']))
    def val(s, c):                                        # literals of a counterfactual node: list of (value, lit or None)
        if not isinstance(c, tuple): return [(c, None)]
        if c[0] == 'n': return list(enumerate(s.node[c[1]]))
        return list(enumerate(s.cfread(c)))
    def cfread(s, c):                                     # a fresh node per reading latch (two reads may see different timings)
        k = (c, s.cur)
        if k in s.memo: return s.memo[k]
        L = s.lev[c[1]]; X = s.onehot(D); s.memo[k] = X; th, T = s.theta(L['mech'], ('own', c[1])); kd = s.I['kinds'][L['mech']]
        sets = s.vclass(c[1], c[2])[2] if c[0] == 'v' else c[2]
        for lit, t in zip(th, T):
            P = {f(kd, t, x) for x in itertools.product(*sets)}; s.C += [[-lit, -X[y]] for y in range(D) if y not in P]
        return X
    def level_evidence(s, L):
        kd = s.I['kinds'][L['mech']]; th, T = s.theta(L['mech'], ('own', L['var'])); x0 = tuple(s.at(r, 0, False) for r in L['reads'])
        for lit, t in zip(th, T):
            if f(kd, t, x0) != L['init']: s.C.append([-lit])
        L['init_cf'] = L['init']
        for w in L['writes']:
            cl = [s.classes(r, s.window(w['slot'])) for r in L['reads']]; s.explain(L['mech'], kd, th, T, cl, w['value'], ('w', L['var'], w['slot']))
    def explain(s, m, kd, th, T, cl, y, name):
        """One choice literal per class; y recorded; returns the counterfactual output node."""
        X = s.onehot(D); s.cur = name; ch = [s.onehot(len(c)) for c in cl]
        if name[0] == 'w': s.memo[name, None] = X
        for combo in itertools.product(*[range(len(c)) for c in cl]):
            g = [-ch[i][a] for i, a in enumerate(combo)]; x = tuple(cl[i][a][0] for i, a in enumerate(combo)); cfv = [s.val(cl[i][a][1]) if not (isinstance(cl[i][a][1], tuple) and cl[i][a][1][0] == 'w') else list(enumerate(s.memo[cl[i][a][1], None])) for i, a in enumerate(combo)]
            for lit, t in zip(th, T):
                if f(kd, t, x) != y: s.C.append(g+[-lit]); continue
                for vs in itertools.product(*cfv): s.C.append(g+[-lit]+[-l for _, l in vs if l]+[X[f(kd, t, tuple(v for v, _ in vs))]])
        return X
    def latch(s, L):
        kd = s.I['kinds'][L['mech']]; th, T = s.theta(L['mech'], ('own', L['var']))
        s.node[L['var']] = s.explain(L['mech'], kd, th, T, [s.classes(r, s.window(L['slot'])) for r in L['reads']], L['y'], ('l', L['var']))
        if s.trig and 'trig' in L and not any(t for t, v, keep in s.src[f"s{L['trig']}"] if keep and L['slot']-6 <= t < L['slot']):
            s.node[L['var']] = X = s.onehot(D); s.C.append([X[0]])   # only the removed write triggered it: the event itself disappears
def sets(I, **k):
    """Possible counterfactual values per latch; None if no world explains the log."""
    E = Enc(I, **k); out = {}
    with Solver('cadical153', bootstrap_with=E.C) as S:
        if not S.solve(): return None, E
        for v, X in E.node.items(): out[v] = {y for y in range(D) if S.solve(assumptions=[X[y]])}
    return out, E
def certify(I, **k):
    """Two calls per latch: value if unique, else None."""
    E = Enc(I, **k); out = {}
    with Solver('cadical153', bootstrap_with=E.C) as S:
        if not S.solve(): return {v: None for v in E.node}, E
        for v, X in E.node.items():
            S.solve(); M = set(S.get_model()); y = next(y for y in range(D) if X[y] in M); out[v] = None if S.solve(assumptions=[-X[y]]) else y
    return out, E
def latest_compatible(I):
    """Pick, write by write, the newest read positions that still explain the log, then compute as if they were known (ties in theta: all must agree)."""
    out, cf = {}, {}; E = Enc(I); ok = [list(t) for t in I['thetas']]
    L = sorted(I['latches'], key=lambda L: L['slot']); pick = {}
    for l in L:
        kd = I['kinds'][l['mech']]
        for tot in sorted(itertools.product(range(I['delta']+1), repeat=len(l['reads'])), key=lambda q: (sum(q), q)):
            x = tuple(E.at(r, l['slot']-1-d, False) for r, d in zip(l['reads'], tot)); keep = [t for t in ok[l['mech']] if f(kd, t, x) == l['y']]
            if keep: pick[l['var']] = tot; ok[l['mech']] = keep; break
    for l in L:
        if l['var'] not in pick: out[l['var']] = None; continue
        kd = I['kinds'][l['mech']]; x = []
        for r, d in zip(l['reads'], pick[l['var']]):
            p = l['slot']-1-d; c = E.at(r, p, True)
            if isinstance(c, tuple) and c[0] == 'n': c = cf.get(r)
            elif isinstance(c, tuple): q = E.lev[r]; k2 = I['kinds'][q['mech']]; z = {f(k2, t, tuple(E.at(a, p, True) for a in q['reads'])) for t in ok[q['mech']]}; c = z.pop() if len(z) == 1 else None
            x.append(c)
        z = {f(kd, t, tuple(x)) for t in ok[l['mech']]} if None not in x else set(); out[l['var']] = cf[l['var']] = z.pop() if len(z) == 1 else None
    return out
