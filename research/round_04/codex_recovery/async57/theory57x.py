"""Gadget of T2, importable (same code as theory57.py)."""

import sys, os, time, random, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async56'))
from collections import Counter
import asim, ve57, solve56
from pysat.solvers import Solver
def custom(fams):                                      # replace the mechanism families (asim.f looks them up at call time)
    asim.FAM.clear(); asim.FAM.update({k: (a, fn) for k, (a, fn, _) in fams.items()}); asim.NOMINAL.clear(); asim.NOMINAL.update({k: th for k, (_, _, th) in fams.items()}); asim.QUIET.update({k: 0 for k in fams})
G = dict(id=(1, lambda t, x, u: x[0], [0]), nott=(1, lambda t, x, u: int(x[0] == 0), [0]), andd=(2, lambda t, x, u: int(bool(x[0] and x[1])), [0]), orr=(2, lambda t, x, u: int(bool(x[0] or x[1])), [0]))
def gadget(n, phi):
    """Free bits r_i: q_i copies s0 (factual 0, counterfactual 1 for sure); r_i copies q_i one slot later, so it read q_i before or after its write:
    factual 0 either way, counterfactual 0 or 1. Gates are spaced 3 slots apart so each reads its parents only after they were written."""
    K = list(G); lat = []; slot = 2; fac = {}
    def add(kind, reads, gap):
        nonlocal slot
        slot += gap; v = f'l{len(lat)}'; x = tuple(fac[r] if r in fac else 0 for r in reads); fac[v] = G[kind][1](0, x, 0)
        lat.append(dict(var=v, slot=slot, mech=K.index(kind), reads=reads, y=fac[v])); return v
    fac['s0'] = 0; z = []
    for i in range(n+1): q = add('id', ['s0'], 1); z.append(add('id', [q], 1))
    neg = {i: add('nott', [z[i]], 3) for i in range(1, n+1)}; lit = lambda l: z[l] if l > 0 else neg[-l]
    w = z[0]
    for c in phi: w = add('andd', [w, add('orr', [add('orr', [lit(c[0]), lit(c[1])], 3), lit(c[2])], 3)], 3)
    return dict(D=2, delta=1, Lam=1, kinds=K, thetas=[[0]]*4, nsrc=1, src0=[1], agent=0, T=slot, log=[dict(slot=1, var='s0', value=0, who='agent')], latches=lat, levels=[]), w
custom(G)
