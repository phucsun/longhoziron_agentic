"""Executable checks of THEORY.md. theory56.py SEED SECS. Gadgets use known truth tables, so every ambiguity below comes from read positions only."""
import sys, time, random, itertools
from collections import Counter
from pysat.solvers import Solver
import solve56 as S; from asim import generate, f as F
TAB = {}
S.f = lambda k, t, x: TAB[k](*x) if k in TAB else F(k, t, x)
TAB.update(bit=lambda x: int(x == 0), id=lambda x: x, orr=lambda a, b: int(a or b), andd=lambda a, b: int(a and b), ornot=lambda a, b: int(a or not b), nand=lambda a, b: int(not (a and b)), nott=lambda a: int(not a), xq=lambda x, q: int(x == 1 and q == 1))
def inst(delta, src0, log, lat):
    k = sorted({l[1] for l in lat}); return dict(D=5, delta=delta, Lam=1, kinds=k, thetas=[[0]]*len(k), nsrc=len(src0), src0=src0, agent=0, log=[dict(slot=s, var=v, value=x, who=w) for s, v, x, w in log], latches=[dict(var=v, slot=s, mech=k.index(g), reads=r, y=y) for v, g, s, r, y in lat], levels=[])
# --- small examples
one = lambda I, **k: S.sets(I, **k)[0]['l0']
ex = {}
ex['T10 same log, two counterfactuals'] = one(inst(2, [2], [(1, 's0', 0, 'ext'), (2, 's0', 1, 'agent')], [('l0', 'bit', 3, ['s0'], 0)])) == {0, 1}
ex['T10b injective reader: the latched value settles it'] = one(inst(2, [2], [(1, 's0', 0, 'ext'), (2, 's0', 1, 'agent')], [('l0', 'id', 3, ['s0'], 2)])) == {2} and one(inst(2, [2], [(1, 's0', 0, 'ext'), (2, 's0', 1, 'agent')], [('l0', 'id', 3, ['s0'], 1)])) == {0}
ex['T11 factual race, one counterfactual'] = one(inst(1, [0], [(1, 's0', 1, 'agent')], [('l0', 'bit', 2, ['s0'], 1)])) == {1} and one(inst(1, [0], [(1, 's0', 1, 'agent')], [('l0', 'bit', 2, ['s0'], 0)])) == {1}
ex['T11 no factual race, two counterfactuals'] = one(inst(1, [0], [(1, 's0', 1, 'agent'), (3, 's0', 1, 'ext')], [('l0', 'id', 4, ['s0'], 1)])) == {0, 1}
ex['T8 delay invisible to one step of consistency: immediate read is wrong'] = one(inst(0, [0], [(1, 's0', 1, 'agent'), (3, 's0', 1, 'ext')], [('l0', 'id', 4, ['s0'], 1)])) == {1}
for k, v in ex.items(): print('ok ' if v else 'FAIL', k)
# --- T12: phi unsatisfiable iff the last latch has one counterfactual value
def cnf(R, n, m): return [[R.choice([1, -1])*v for v in R.sample(range(1, n+1), 3)] for _ in range(m)]
def reduce_unsat(n, phi):
    d = n+3; log = [(1, 's0', 0, 'ext'), (2, 's0', 1, 'agent')]; lat = []; t = 3; fac = {}
    def add(g, r):
        nonlocal t
        v = f'l{len(lat)}'; fac[v] = TAB[g](*[fac[a] if a in fac else 1 for a in r]); lat.append((v, g, t, r, fac[v])); t += 1; return v
    z = [add('bit', ['s0']) for _ in range(n+1)]                 # each reads version 2 or 1 (same factual output); counterfactually 0 or 1, independently
    def g(op, *r): nonlocal t; t = max(t, max(next(l[2] for l in lat if l[0] == a) for a in r)+d+2); return add(op, list(r))
    nz = [None]+[g('nott', a) for a in z[:n]]; L = lambda q: z[q-1] if q > 0 else nz[-q]; w = z[n]
    for c in phi: w = g('andd', w, g('orr', g('orr', L(c[0]), L(c[1])), L(c[2])))
    return inst(d, [2], log, lat), w
# --- tractable class: known parameters, no latch feeds a value along two paths -> local propagation of value sets is exact; otherwise sound
def propagate(I):
    E = S.Enc(I); P = {}; anc = {}; forest = True
    for l in sorted(I['latches'], key=lambda l: l['slot']):
        kd = I['kinds'][l['mech']]; th = I['thetas'][l['mech']][0]; cl = [E.classes(r, E.window(l['slot'])) for r in l['reads']]; out = set(); up = []
        for r in l['reads']:
            if r in E.lat: up.append({r} | anc[r])
        for combo in itertools.product(*cl):
            if S.f(kd, th, tuple(c[0] for c in combo)) != l['y']: continue
            V = [[c[1]] if not isinstance(c[1], tuple) else P[c[1][1]] if c[1][0] == 'n' else {S.f(I['kinds'][E.lev[c[1][1]]['mech']], I['thetas'][E.lev[c[1][1]]['mech']][0], x) for x in itertools.product(*c[1][2])} for c in combo]
            out |= {S.f(kd, th, x) for x in itertools.product(*V)}
        P[l['var']] = out; anc[l['var']] = set().union(*up); forest &= sum(map(len, up)) == len(anc[l['var']])
    return P, forest
if __name__ == '__main__':
    R = random.Random(sys.argv[1]); C = Counter(); t0 = time.time(); T = float(sys.argv[2])
    while time.time()-t0 < T/2:
        n = R.randint(3, 6); phi = cnf(R, n, R.randint(3*n, 9*n))
        with Solver('cadical153', bootstrap_with=phi) as s: sat = s.solve()
        I, w = reduce_unsat(n, phi); r = S.sets(I)[0][w]; C['T12 cases'] += 1; C['T12 unsat'] += not sat; C['T12 mismatch'] += (len(r) == 1) == sat
        C['T12 immediate read: not unique'] += len(S.sets(I, delta=0)[0][w]) != 1
    while time.time()-t0 < T:
        I, t = generate(R, T=R.randint(15, 40), nlat=R.randint(2, 12), nlev=R.randint(0, 2), nmech=3, delta=R.randint(0, 5), known=True)
        a = S.sets(I)[0]; b, forest = propagate(I)
        if not a: continue
        C['prop cases'] += 1; C['prop unsound'] += any(not a[v] <= b[v] for v in a); C['forest'] += forest; C['forest inexact'] += forest and a != b; C['non-forest inexact'] += (not forest) and a != b
    print(sys.argv[1], dict(C))
