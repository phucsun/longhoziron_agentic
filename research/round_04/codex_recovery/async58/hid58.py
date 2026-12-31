"""Incomplete factual log (Track B). Factual circuit C, counterfactual circuit Cp with the SAME alternative index per node
(the shared hidden read position), obs: {node: factual value}. Query: set of cf values of each node over choice vectors
whose factual run matches obs.  brute: enumerate choices.  sep: enumerate factual values of the constrained hidden set
Hc (hidden ancestors of observed nodes) restricted to forward-possible values; for each assignment the consistent choice
set is a product (L1), so the cf query is a complete-log choice circuit, solved by `inner` (karr / bounds / brute)."""
import itertools, random, sys, time
from collections import Counter
from dich58 import ev, val, karr, bounds, setprop, rand_circuit, FAM
def run(C, ch):
    y = []
    for j, alts in enumerate(C):
        f, args = alts[ch[j]]; y.append(ev(f, [val(a, y) for a in args]))
    return y
def brute(C, Cp, obs):
    out = [set() for _ in C]; n = 0
    for ch in itertools.product(*[range(len(a)) for a in C]):
        if all(run(C, ch)[j] == v for j, v in obs.items()):
            n += 1
            for j, v in enumerate(run(Cp, ch)): out[j].add(v)
    return out, n
def parents(alts): return {a[1] for f, args in alts for a in args if not isinstance(a, int)}
def sep(C, Cp, obs, inner):
    n = len(C); anc = set()
    stack = [j for j in obs]
    while stack:
        j = stack.pop()
        for p in parents(C[j]):
            if p not in anc: anc.add(p); stack.append(p)
    Hc = sorted(anc - set(obs)); fwd = setprop(C)
    out = [set() for _ in C]; k = sum(len(fwd[h]) > 1 for h in Hc); worlds = 0
    for vals in itertools.product(*[sorted(fwd[h]) for h in Hc]):
        y = dict(obs); y.update(zip(Hc, vals)); keep = []
        for j in range(n):
            if j in y:   # local consistent alternatives given known factual parents (L1)
                A = [i for i, (f, args) in enumerate(C[j]) if ev(f, [a if isinstance(a, int) else y[a[1]] for a in args]) == y[j]]
            else: A = list(range(len(C[j])))
            if not A: break
            keep.append(A)
        else:
            worlds += 1
            R = [[Cp[j][i] for i in A] for j, A in enumerate(keep)]
            for j, s in enumerate(inner(R)): out[j] |= s
    return out, k, worlds
def cbrute(R):
    out = [set() for _ in R]
    for ch in itertools.product(*[range(len(a)) for a in R]):
        for j, v in enumerate(run(R, ch)): out[j].add(v)
    return out
def intervene(R, C, p=.3):   # cf: some alternatives get one argument replaced by a constant (do-intervention on a read)
    Cp = []
    for alts in C:
        A = []
        for f, args in alts:
            args = list(args)
            if args and R.random() < p: args[R.randrange(len(args))] = R.randint(0, 1)
            A.append((f, args))
        Cp.append(A)
    return Cp
def hard_copy(R, nv, ncl):
    """Monotone 3SAT (all-positive or all-negative clauses) -> copy-only circuit, fan-in 1, hidden free bits.
    x_i: free bit (alternatives const 0 / const 1). e: escape bit. clause node: copy of one of its 3 vars or of e
    (positive clause, observed 1) / copy of a var or of 1-e?  -> negative clauses use escape via a constant-1 alternative
    gated by e... kept copy-only: negative clause alternatives = vars or ebar, where ebar is a free bit forced = not e by an
    observed node? Not expressible copy-only; so negative clauses get alternative 'copy e0' with e0 a second escape bit
    observed nowhere, and the query is the pair (e, e0) -> t := both-escapes indicator via two queries."""
    C = [[(('xor', 0), [0]), (('xor', 0), [1])] for _ in range(nv + 2)]   # nodes 0..nv-1 vars, nv = e (pos escape), nv+1 = f (neg escape)
    obs = {}; cls = []
    for _ in range(ncl):
        sgn = R.randint(0, 1); vs = R.sample(range(nv), 3); cls.append((sgn, vs))
        esc = nv if sgn else nv + 1
        C.append([(('xor', 0), [('n', v)]) for v in vs] + [(('xor', 0), [('n', esc)])])
        obs[len(C) - 1] = sgn          # positive clause: chosen copy is 1 (some var true, or e=1); negative: chosen copy 0 (some var false, or f=0)
    return C, obs, cls
def sat(nv, cls):
    return any(all(any(a[v] == s for v in vs) for s, vs in cls) for a in itertools.product((0, 1), repeat=nv))
if __name__ == '__main__':
    mode, R, T = sys.argv[1], random.Random(sys.argv[2]), float(sys.argv[3]); C_ = Counter(); t0 = time.time()
    while time.time() - t0 < T:
        if mode == 'sep':
            fam = R.choice(['affine', 'monotone', 'andor_xor']); C = rand_circuit(R, R.randint(3, 10), FAM[fam]); Cp = intervene(R, C)
            y = run(C, [R.randrange(len(a)) for a in C]); obs = {j: y[j] for j in range(len(C)) if R.random() < R.choice([.3, .6, .9])}
            B, nw = brute(C, Cp, obs)
            inner = karr if fam == 'affine' else bounds if fam == 'monotone' else cbrute
            S, k, w = sep(C, Cp, obs, inner)
            C_[fam, 'nodes'] += len(C); C_[fam, 'k'] += k
            C_[fam, 'wrong'] += sum((len(a) == 1, a) != (len(b) == 1, b) if fam != 'monotone' else (len(a) == 1) != (len(b) == 1) for a, b in zip(S, B))
            Fw = setprop(Cp)   # naive: ignore observations -> sound but loses; and 'complete-log' product with hidden ignored is unsound
            C_[fam, 'setprop_cf loses'] += sum(len(a) > 1 and len(b) == 1 for a, b in zip(Fw, B))
        else:
            nv = 5; C, obs, cls = hard_copy(R, nv, R.randint(4, 20))
            if R.random() < .4:   # pigeonhole core: every triple both signs -> unsat; drop a few clauses at random
                core = [(s_, list(t)) for t in itertools.combinations(range(nv), 3) for s_ in (0, 1)]
                core = R.sample(core, R.randint(17, 20)); C = C[:nv + 2]; obs = {}; cls = core
                for s_, vs in core:
                    C.append([(('xor', 0), [('n', v)]) for v in vs] + [(('xor', 0), [('n', nv if s_ else nv + 1)])]); obs[len(C) - 1] = s_
            pairs = set()   # clause nodes read only free bits and nobody reads them: per-node existence is exact
            for xs in itertools.product((0, 1), repeat=nv + 2):
                y = list(xs)
                if all(any(ev(f, [val(a, y) for a in args]) == obs[j] for f, args in C[j]) for j in obs): pairs.add((y[nv], y[nv + 1]))
            st = sat(nv, cls); C_['inst'] += 1; C_['sat'] += st; C_['wrong'] += ((0, 1) in pairs) != st
    print(mode, sys.argv[2], dict(C_))
