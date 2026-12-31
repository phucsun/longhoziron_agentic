"""#0060 minimum extra-log selection to make an action's safety DECIDED (non-adaptive): find min |S|, S subset of hidden
nodes, such that any two consistent worlds agreeing on factual values of S have the same Safe_a label.
IHS (implicit hitting set): SAT finds a pair (w safe, u unsafe) agreeing on S -> distinguishing set D = {h: y^w_h != y^u_h};
S must hit D; recompute a minimum hitting set over all D found (exact, by increasing size); stop when no pair exists."""
import itertools, random, sys, os, time
from collections import Counter
from pysat.solvers import Cadical153
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async58'))
from dich58 import ev, rand_circuit, FAM
from hid58 import intervene, run
def encode(C, Cp, obs, base, nxt):
    n = len(C); Y = lambda j: base + j + 1; Z = lambda j: base + n + j + 1; cl = []
    def new(): nxt[0] += 1; return nxt[0]
    for j in range(n):
        cs = [new() for _ in C[j]]; cl.append(cs)
        for a, b in itertools.combinations(cs, 2): cl.append([-a, -b])
        for CC, V in ((C, Y), (Cp, Z)):
            for ci, (f, args) in zip(cs, CC[j]):
                ps = sorted({a[1] for a in args if not isinstance(a, int)})
                for pv in itertools.product((0, 1), repeat=len(ps)):
                    m = dict(zip(ps, pv)); v = ev(f, [a if isinstance(a, int) else m[a[1]] for a in args])
                    cl.append([-ci] + [(-V(p) if m[p] else V(p)) for p in ps] + [V(j) if v else -V(j)])
    for j, v in obs.items(): cl.append([Y(j) if v else -Y(j)])
    return cl, Y, Z
def safe_lit(req, Z, nxt, cl, want):
    """returns clauses forcing Safe (want=True) or not Safe (want=False); Safe = AND_t z_t in allow_t (allow singletons)."""
    assert all(len(ok) == 1 for ok in req.values()), "allow must be a singleton (Codex turn 2)"
    if want:
        for t, ok in req.items(): (v,) = ok; cl.append([Z(t) if v else -Z(t)])
    else: cl.append([(-Z(t) if next(iter(ok)) else Z(t)) for t, ok in req.items()])
def ihs(C, Cp, obs, req, cand):
    n = len(C); nxt = [4 * n]; c1, Y1, Z1 = encode(C, Cp, obs, 0, nxt); c2, Y2, Z2 = encode(C, Cp, obs, 2 * n, nxt)
    cl = c1 + c2; safe_lit(req, Z1, nxt, cl, True); safe_lit(req, Z2, nxt, cl, False)
    eq = {}
    for h in cand:                                  # selector e_h -> y1_h == y2_h
        e = nxt[0] = nxt[0] + 1; eq[h] = e
        cl += [[-e, -Y1(h), Y2(h)], [-e, Y1(h), -Y2(h)]]
    s = Cadical153(bootstrap_with=cl); Ds = []; S = (); calls = 0
    while True:
        calls += 1
        if not s.solve(assumptions=[eq[h] for h in S]): s.delete(); return set(S), calls, len(Ds)
        m = set(l for l in s.get_model() if l > 0)
        D = frozenset(h for h in cand if (Y1(h) in m) != (Y2(h) in m))
        if not D: s.delete(); return None, calls, len(Ds)   # undecidable by reading any candidates
        Ds.append(D)
        for k in range(len(cand) + 1):            # exact minimum hitting set by increasing size
            hit = next((T for T in itertools.combinations(sorted(set().union(*Ds)), k) if all(set(T) & d for d in Ds)), None)
            if hit is not None: S = hit; break
def worlds(C, Cp, obs):
    W = []
    for ch in itertools.product(*[range(len(a)) for a in C]):
        y = run(C, ch)
        if all(y[j] == v for j, v in obs.items()): W.append((tuple(y), tuple(run(Cp, ch))))
    return W
def brute_min(C, Cp, obs, req, cand):
    W = worlds(C, Cp, obs)
    if not W: return 'NO_WORLD'
    lab = [all(z[t] in ok for t, ok in req.items()) for y, z in W]
    for k in range(len(cand) + 1):
        for S in itertools.combinations(cand, k):
            seen = {}
            if all(seen.setdefault(tuple(y[h] for h in S), l) == l for (y, z), l in zip(W, lab)): return k
    return None
if __name__ == '__main__':
    R = random.Random(sys.argv[1]); T = float(sys.argv[2]); C_ = Counter(); t0 = time.time()
    while time.time() - t0 < T:
        fam = R.choice(['affine', 'monotone', 'andor_xor']); n = R.randint(4, 9)
        C = rand_circuit(R, n, FAM[fam], alts=R.choice([(1, 2), (1, 3)]), dup=.4); Cp = intervene(R, C)
        y = run(C, [R.randrange(len(a)) for a in C]); obs = {j: y[j] for j in range(n) if R.random() < .4}
        if not worlds(C, Cp, obs): continue
        cand = [j for j in range(n) if j not in obs]; yc = run(Cp, [R.randrange(len(a)) for a in C])
        req = {t: {yc[t]} for t in R.sample(range(n), R.randint(1, 2))}
        S, calls, nD = ihs(C, Cp, obs, req, cand); b = brute_min(C, Cp, obs, req, cand)
        C_['inst'] += 1; C_['wrong'] += (None if S is None else len(S)) != b; C_['undecidable'] += b is None
        C_['need>0'] += bool(b); C_['calls'] += calls; C_['sum |S|'] += b or 0
    print(sys.argv[1], dict(C_))
