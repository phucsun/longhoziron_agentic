"""Recovery instances: ordered log, shared mechanism parameters, private exogenous inputs, fully recorded factual values.
Truth (parameters, u, writer identity, contract violations) lives in Truth and never enters Instance."""
import random
from dataclasses import dataclass, field
from itertools import product
import numpy as np
D, U = 5, 3                                            # value domain, private exogenous domain
clip = lambda v: max(0, min(D-1, v))

# ---- declared mechanism families. fn(theta, x, u) -> value. Each Theta is a finite list of (cost, theta).
FAM = {
 'affine': (1, lambda t, x, u: clip(min(t[1], t[0]*x[0]+u))),            # slope, cap       (the #0053 response)
 'step':   (1, lambda t, x, u: clip((t[1] if x[0] >= t[0] else t[2])+(u if t[3] else 0))),   # threshold, hi, lo, noisy
 'sum':    (2, lambda t, x, u: clip(t[0]*x[0]+t[1]*x[1]+t[2]+(u-1))),     # weights in {-1,0,1}, offset
 'match':  (2, lambda t, x, u: clip(t[0] if (x[0] == x[1]) == bool(t[2]) else t[1]+u)),
 'max':    (2, lambda t, x, u: clip(max(x[0]-t[0], x[1]-t[1])+(u if t[2] else 0))),
}
NOMINAL = {
 'affine': [(a, c) for a in (0, 1, 2) for c in (3, 4)],
 'step': [(h, a, b, s) for h in (1, 2, 3) for a in (2, 3, 4) for b in (0, 1) for s in (0, 1)],
 'sum': [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (0, 2)],
 'match': [(a, b, e) for a in (0, 2, 4) for b in (0, 1) for e in (0, 1)],
 'max': [(a, b, s) for a in (0, 1) for b in (0, 1) for s in (0, 1)],
}
EXTENDED = {                                            # parameters outside the declared family, same functional form
 'affine': [(a, c) for a in (0, 1, 2, 3) for c in (1, 2, 3, 4)],
 'step': [(h, a, b, s) for h in (1, 2, 3, 4) for a in range(5) for b in range(5) for s in (0, 1) if a != b],
 'sum': [(a, b, c) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) for c in range(5)],
 'match': [(a, b, e) for a in range(5) for b in range(5) for e in (0, 1)],
 'max': [(a, b, s) for a in range(4) for b in range(4) for s in (0, 1)],
}
for k in EXTENDED: EXTENDED[k] = [t for t in EXTENDED[k] if t not in NOMINAL[k]]
_tab = {}
def table(kind, thetas):
    """T[theta, x..., u]"""
    key = kind, tuple(thetas)
    if key not in _tab:
        ar, fn = FAM[kind]; T = np.empty((len(thetas),)+(D,)*ar+(U,), np.int8)
        for i, t in enumerate(thetas):
            for x in product(range(D), repeat=ar):
                for u in range(U): T[(i,)+x+(u,)] = fn(t, x, u)
        _tab[key] = T
    return _tab[key]

@dataclass
class Event:
    var: int
    cands: tuple            # ((mechanism, reads), ...); mechanism None = literal write (value does not depend on state)
    y: int                  # recorded value
@dataclass
class Instance:
    """events[*] all come after the agent's write. Counterfactual: variable `agent` keeps `clean` instead of `bad`."""
    n_vars: int; init: tuple; agent: int; bad: int; events: list
    mechs: list                                          # kind per mechanism (the public contract)
    history: list                                        # (mechanism, x, y) from earlier episodes
    det: tuple = ()                                      # public: mechanism m has no exogenous input
    prefix: list = field(default_factory=list)           # (mechanism, x, y) attributed writes of this log before the agent's write
    def factual(self):
        s = list(self.init); s[self.agent] = self.bad; out = []
        for e in self.events:
            out.append(tuple(s)); s[e.var] = e.y
        return out, tuple(s)
@dataclass
class Truth:
    theta: list; u: list; who: list; target: tuple; violated: list = field(default_factory=list); kind: str = ''

QUIET = {'affine': 0, 'step': 0, 'sum': 1, 'match': 0, 'max': 0}   # the u at which a deterministic mechanism is evaluated
def generate(R, n, n_vars=6, n_mech=4, unattributed=0.15, literal=0.15, episodes=2, kinds=None, violate=0, how='param', p_det=0.5, n_pre=0):
    """No rejection sampling and no conditioning on any method's outcome."""
    kinds = kinds or list(FAM); mechs = [R.choice(kinds) for _ in range(n_mech)]; det = tuple(R.random() < p_det for _ in mechs)
    draw = lambda m: QUIET[mechs[m]] if det[m] else R.randrange(U)
    th = [R.choice(NOMINAL[k]) for k in mechs]; old = list(th)
    bad_m = R.sample(range(n_mech), violate) if violate else []
    fns = [(lambda x, u, t=t, k=k: FAM[k][1](t, x, u)) for t, k in zip(th, mechs)]; hidden = {}
    for m in bad_m:
        k = mechs[m]
        if how == 'param': th[m] = R.choice(EXTENDED[k]); old[m] = th[m]; fns[m] = lambda x, u, t=th[m], k=k: FAM[k][1](t, x, u)
        elif how == 'stale': th[m] = R.choice([t for t in NOMINAL[k] if t != old[m]]); fns[m] = lambda x, u, t=th[m], k=k: FAM[k][1](t, x, u)
        elif how == 'branch':                            # an undeclared branch: arbitrary value on one random half of inputs
            tab = {x: R.randrange(D) for x in product(range(D), repeat=FAM[k][0]) if R.random() < .5}
            fns[m] = lambda x, u, t=th[m], k=k, tab=tab: tab[x] if x in tab else FAM[k][1](t, x, u)
        elif how == 'hidden': hidden[m] = R.randrange(n_vars)   # also reads an undeclared variable
        else: raise ValueError(how)
    reads = [tuple(R.sample(range(n_vars), FAM[k][0])) for k in mechs]
    init = tuple(R.randrange(D) for _ in range(n_vars)); prefix = []
    pick = lambda m: reads[m] if R.random() < .5 else tuple(R.sample(range(n_vars), FAM[mechs[m]][0]))
    if n_pre:                                            # the same process, before the agent acts
        s = list(init)
        for _ in range(n_pre):
            v = R.randrange(n_vars)
            if R.random() < literal: s[v] = R.randrange(D); continue
            m = R.randrange(n_mech); r = pick(m); x = tuple(s[i] for i in r); y = fns[m](x, draw(m))
            if m in hidden: y = clip(y+s[hidden[m]])
            s[v] = y
            if R.random() >= unattributed: prefix.append((m, x, y))
        init = tuple(s)
    a = R.randrange(n_vars); bad = R.choice([v for v in range(D) if v != init[a]])
    f = list(init); f[a] = bad; c = list(init); ev = []; us = []; who = []
    def out(m, s, r, u):
        y = fns[m](tuple(s[i] for i in r), u)
        return clip(y+s[hidden[m]]) if m in hidden else y
    for j in range(n):
        v = R.randrange(n_vars)
        if R.random() < literal: m, y, yc, u, r = None, *(R.randrange(D),)*2, 0, ()
        else:
            m = R.randrange(n_mech); u = draw(m)
            # a mechanism is bound to its own inputs half of the time, otherwise to fresh ones (same code, other object)
            r = pick(m)
            y, yc = out(m, f, r, u), out(m, c, r, u)
        if m is not None and R.random() < unattributed:
            o = R.choice([None]+[q for q in range(n_mech) if q != m]); r2 = () if o is None else tuple(R.sample(range(n_vars), FAM[mechs[o]][0]))
            cands = [(m, r), (o, r2)]
        elif m is None and R.random() < unattributed: o = R.randrange(n_mech); cands = [(None, ()), (o, tuple(R.sample(range(n_vars), FAM[mechs[o]][0])))]
        else: cands = [(m, r)]
        R.shuffle(cands); ev.append(Event(v, tuple(cands), y)); us.append(u); who.append(m); f[v] = y; c[v] = yc
    hist = []
    for m, k in enumerate(mechs):
        for _ in range(episodes):
            x = tuple(R.randrange(D) for _ in range(FAM[k][0])); u = draw(m)
            if how == 'stale' and m in bad_m: y = FAM[k][1](old[m], x, u)
            elif m in hidden: y = clip(fns[m](x, u)+R.randrange(D))
            else: y = fns[m](x, u)
            hist.append((m, x, y))
    return Instance(n_vars, init, a, bad, ev, mechs, hist, det, prefix), Truth(th, us, who, tuple(c), bad_m, how if violate else '')
