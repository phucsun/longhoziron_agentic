"""Codex round-1 gadget with the project's own families: OR = max(theta 0,0,0), XOR = match(theta 0,1,1). delta=1, one agent write, arity 2, D=5 (bits used).
x: 0 -> agent 1. e alternates 0,1 by exogenous writes; z_i = OR(x, e) read with one slot of lag: factual 1 always, counterfactual e at the chosen position."""
import sys, os, random, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async56'))
from collections import Counter
from asim import f; import ve57, solve56
from pysat.solvers import Solver
OR, XOR = (0, 0, 0), (0, 1, 1); KD = ['max', 'match']
def build(n, phi):
    log = [dict(slot=1, var='s0', value=1, who='agent')]; lat = []; fac = {'s0': 1, 's1': 0, 's2': 1}; slot = 1
    def add(kind, reads, gap):
        nonlocal slot
        slot += gap; v = f'l{len(lat)}'; m = KD.index(kind); fac[v] = f(kind, (OR, XOR)[m], tuple(fac[r] for r in reads)); lat.append(dict(var=v, slot=slot, mech=m, reads=reads, y=fac[v])); return v
    z = []
    for i in range(n+1):
        slot += 1; log.append(dict(slot=slot, var='s1', value=0, who='ext')); slot += 1; log.append(dict(slot=slot, var='s1', value=1, who='ext')); fac['s1'] = 1
        z.append(add('max', ['s0', 's1'], 1))
        slot += 1; log.append(dict(slot=slot, var='s1', value=0, who='ext')); fac['s1'] = 0   # e back to 0 so the next pair starts fresh
    NOT = lambda a: add('match', [a, 's2'], 3)
    AND = lambda a, b: add('match', [add('match', [a, b], 3), add('max', [a, b], 3)], 3)
    neg = {i: NOT(z[i]) for i in range(1, n+1)}; lit = lambda l: z[l] if l > 0 else neg[-l]
    w = z[0]
    for c in phi: w = AND(w, add('max', [add('max', [lit(c[0]), lit(c[1])], 3), lit(c[2])], 3))
    return dict(D=5, delta=1, Lam=1, kinds=KD, thetas=[[OR], [XOR]], nsrc=3, src0=[0, 0, 1], agent=0, T=slot, log=log, latches=lat, levels=[]), w
R = random.Random(sys.argv[1]); C = Counter(); t0 = time.time()
while time.time()-t0 < float(sys.argv[2]):
    n = R.randint(3, 6); phi = [[R.choice([1, -1])*v for v in R.sample(range(1, n+1), 3)] for _ in range(R.randint(3*n, 6*n))]
    with Solver('cadical153', bootstrap_with=phi) as s: sat = s.solve()
    I, w = build(n, phi); a = ve57.certify(I)[w]; b = solve56.certify(I)[0][w]
    C['cases'] += 1; C['unsat'] += not sat; C['ve wrong'] += (a is None) != sat; C['sat56 wrong'] += (b is None) != sat
print(sys.argv[1], dict(C))
