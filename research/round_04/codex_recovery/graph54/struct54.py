"""Structured instances: one controller code applied to W objects, whose outputs meet again.
agent var -> W objects (shared mechanism) -> running aggregate -> guard. Truth and logs as in model.generate."""
from model import *
def fan(R, W, groups=1, layers=1, kinds=('affine', 'step'), agg='sum', episodes=1, unattributed=0., literal=0., p_det=0.5):
    """variables: 0 agent; per layer W outputs; aggregator chain; final guard comparing the two halves."""
    n_vars = 1+W*layers+2; mechs = [R.choice(kinds) for _ in range(groups*layers)]+[agg, 'match']; det = tuple(R.random() < p_det for _ in mechs); draw = lambda m: QUIET[mechs[m]] if det[m] else R.randrange(U); A, G = len(mechs)-2, len(mechs)-1
    th = [R.choice(NOMINAL[k]) for k in mechs]; init = tuple(R.randrange(D) for _ in range(n_vars)); bad = R.choice([v for v in range(D) if v != init[0]])
    f = list(init); f[0] = bad; c = list(init); ev, us, who = [], [], []
    def do(v, m, r):
        if R.random() < literal: y = yc = R.randrange(D); u, m2 = 0, None; cands = ((None, ()),)
        else:
            u = draw(m); fn = FAM[mechs[m]][1]; y, yc, m2 = fn(th[m], [f[i] for i in r], u), fn(th[m], [c[i] for i in r], u), m; cands = ((m, r),)
            if R.random() < unattributed: cands += ((None, ()),)
        ev.append(Event(v, cands, y)); us.append(u); who.append(m2); f[v], c[v] = y, yc
    prev = [0]*W
    for l in range(layers):
        for i in range(W): do(1+l*W+i, l*groups+R.randrange(groups), (prev[i],))
        prev = [1+l*W+i for i in range(W)]
        if l+1 < layers: prev = [R.choice(prev) for _ in range(W)]
    s, s2 = n_vars-2, n_vars-1
    for i in range(W): do(s if i % 2 == 0 else s2, A, (s if i % 2 == 0 else s2, prev[i]))
    do(s, G, (s, s2))
    hist = []
    for m, k in enumerate(mechs):
        for _ in range(episodes): x = tuple(R.randrange(D) for _ in range(FAM[k][0])); hist.append((m, x, FAM[k][1](th[m], x, draw(m))))
    return Instance(n_vars, init, 0, bad, ev, mechs, hist, det), Truth(th, us, who, tuple(c))
