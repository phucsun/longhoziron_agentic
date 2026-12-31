"""theory57.py MODE SEED SECS. Executable checks of THEORY57.md.
  hard : T2 reduction (delta=1, D=2, one agent write, copy/NOT/AND/OR, arity<=2, no level, fixed schedule): phi UNSAT <=> target certified.
  mono : T4 monotone mechanisms on arbitrary DAGs: two-pass min/max bounds decide uniqueness exactly; non-monotone tables break it.
  struct: T5/T6 separation and equivalence counts on the #0056 generator."""
import sys, os, time, random, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async56'))
from collections import Counter
import asim, ve57, solve56
from pysat.solvers import Solver
mode, seed, T = sys.argv[1], sys.argv[2], float(sys.argv[3]); R = random.Random(seed); C = Counter(); t0 = time.time()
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
if mode == 'hard':
    custom(G)
    while time.time()-t0 < T:
        n = R.randint(3, 7); phi = [[R.choice([1, -1])*v for v in R.sample(range(1, n+1), 3)] for _ in range(R.randint(3*n, 6*n))]
        with Solver('cadical153', bootstrap_with=phi) as s: sat = s.solve()
        I, w = gadget(n, phi); a = ve57.certify(I)[w]; b = solve56.certify(I)[0][w]; C['cases'] += 1; C['unsat'] += not sat
        C['ve wrong'] += (a is None) != sat; C['sat-encoding wrong'] += (b is None) != sat; C['certified value not 0'] += a not in (None, 0)
        C['max delta'] = max(C['max delta'], I['delta']); C['latches'] = max(C['latches'], len(I['latches']))
elif mode == 'mono':
    def table(ar, mono):
        t = {x: R.randrange(5) for x in itertools.product(range(5), repeat=ar)}
        if mono:
            for x in sorted(t, key=sum): t[x] = max([t[x]] + [t[y] for y in t if all(a <= b for a, b in zip(y, x)) and y != x])
        return t
    while time.time()-t0 < T:
        mono = R.random() < .7; tabs = [(table(1, mono), table(2, mono)) for _ in range(3)]
        custom({f'm{i}{a}': (a, (lambda t, x, u, tb=tabs[i][a-1]: tb[tuple(x)]), [0]) for i in range(3) for a in (1, 2)})
        I, _ = asim.generate(R, T=R.randint(20, 60), nlat=R.randint(4, 16), nlev=R.randint(0, 2), nmech=R.randint(1, 4), delta=R.randint(0, 6), known=True, ext=R.choice([0, .3]))
        M = ve57.build(I)
        if any(not t for t in M['TH'].values()): continue
        lo, hi = {}, {}; kd = I['kinds']
        for v in M['order']:                           # two passes in one: min and max of every latch
            L = M['lat'][v]; t = I['thetas'][L['mech']][0]; vals = []
            for combo in itertools.product(*M['C'][v]):
                if asim.f(kd[L['mech']], t, tuple(c[0] for c in combo)) != L['y']: continue
                for B in (lo, hi):
                    x = tuple(c[1][1] if c[1][0] == 'c' else B[c[1][1]] if c[1][0] == 'n' else (min if B is lo else max)(ve57.levset(M, c[1], I['thetas'][M['lev'][c[1][1]]['mech']][0])) for c in combo)
                    vals.append((B is lo, asim.f(kd[L['mech']], t, x)))
            lo[v] = min(y for k, y in vals if k); hi[v] = max(y for k, y in vals if not k)
        ex = ve57.sets(I); key = 'mono' if mono else 'nonmono'; C[key+' cases'] += 1; C[key+' latches'] += len(ex)
        C[key+': bounds decide uniqueness wrongly'] += sum((lo[v] == hi[v]) != (len(ex[v]) == 1) for v in ex)
        C[key+': min/max not attained'] += sum(min(ex[v]) != lo[v] or max(ex[v]) != hi[v] for v in ex if ex[v])
        C[key+': set propagation inexact'] += sum(ex[v] != ve57.propagate(M)[v] for v in ex)
elif mode == 'struct':
    from asim import generate
    while time.time()-t0 < T:
        I, t = generate(R, T=R.randint(20, 60), nlat=R.randint(3, 15), nlev=R.randint(0, 3), nmech=R.randint(1, 4), delta=R.randint(0, 8), ext=R.choice([.3, .6]), known=R.random() < .5)
        M = ve57.build(I)
        if any(not t for t in M['TH'].values()): continue
        S = ve57.propagate(M); ex = ve57.sets(I); known = all(len(x) == 1 for x in I['thetas']); depth1 = all(not r.startswith('l') for L in I['latches'] for r in L['reads'])
        C['cases'] += 1; k = ('known' if known else 'unknown') + ('/depth1' if depth1 else '/deeper')
        C[k+' latches'] += len(ex); C[k+' propagation inexact'] += sum(S[v] != ex[v] for v in ex); C[k+' uniqueness differs'] += sum((len(S[v]) == 1) != (len(ex[v]) == 1) for v in ex)
print(mode, seed, dict(C))
