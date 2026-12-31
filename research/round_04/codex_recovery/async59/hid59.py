"""#0059: separator on choice-bearing hidden nodes. Z = hidden ancestors of observed nodes that can choose (two alternatives
disagree on some parent assignment within forward sets) and have |Fwd|>1. Non-choice hidden nodes are functions of their
parents, so conditioning on Z restores the L1 product. Optional backward arc consistency (AC) on the factual CSP prunes Fwd."""
import itertools, random, sys, time, os
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async58'))
from dich58 import ev, val, karr, bounds, setprop, rand_circuit, FAM
from hid58 import brute, sep, intervene, run, cbrute, parents
def argvals(args, S): return [[a] if isinstance(a, int) else sorted(S[a[1]]) for a in args]
def is_choice(alts, S):
    if len(alts) < 2: return False
    ps = sorted(set(a[1] for f, args in alts for a in args if not isinstance(a, int)))
    for pv in itertools.product(*[sorted(S[p]) for p in ps]):
        y = dict(zip(ps, pv)); vs = {ev(f, [a if isinstance(a, int) else y[a[1]] for a in args]) for f, args in alts}
        if len(vs) > 1: return True
    return False
def ac(C, obs, S):
    """Generalised arc consistency on factual CSP (nodes: values; constraint per node over itself + parents, any alternative)."""
    S = [set(s) for s in S]
    for j, v in obs.items(): S[j] &= {v}
    changed = True
    while changed:
        changed = False
        for j, alts in enumerate(C):
            ps = sorted(set(a[1] for f, args in alts for a in args if not isinstance(a, int)))
            sup = {p: set() for p in ps}; sj = set()
            for pv in itertools.product(*[sorted(S[p]) for p in ps]):
                y = dict(zip(ps, pv))
                for f, args in alts:
                    v = ev(f, [a if isinstance(a, int) else y[a[1]] for a in args])
                    if v in S[j]:
                        sj.add(v)
                        for p in ps: sup[p].add(y[p])
            for q, new in [(j, sj)] + list(sup.items()):
                if new != S[q]: S[q] = S[q] & new; changed = True
    return S
def sep2(C, Cp, obs, inner, use_ac=True):
    n = len(C); anc = set(); stack = list(obs)
    while stack:
        j = stack.pop()
        for p in parents(C[j]):
            if p not in anc: anc.add(p); stack.append(p)
    Hc = sorted(anc - set(obs)); F = setprop(C)
    if use_ac: F = ac(C, obs, F)
    else:
        F = [set(x) for x in F]
        for j, v in obs.items(): F[j] &= {v}
    if any(not s for s in F): return [set() for _ in C], 0, 0
    Z = [h for h in Hc if len(F[h]) > 1 and is_choice(C[h], F)]; out = [set() for _ in C]; worlds = 0
    for vals in itertools.product(*[sorted(F[h]) for h in Z]):
        y = dict(obs); y.update(zip(Z, vals)); ok = True
        for h in Hc:                    # topological: non-choice hidden nodes are functions of parents
            if h in y: continue
            v = {ev(f, [a if isinstance(a, int) else y[a[1]] for a in args]) for f, args in C[h]}
            if len(v) != 1:
                if len(F[h]) == 1: v = F[h]
                else: raise AssertionError('non-choice node undetermined')
            y[h] = next(iter(v))
        keep = []
        for j in range(n):
            A = [i for i, (f, args) in enumerate(C[j]) if ev(f, [a if isinstance(a, int) else y[a[1]] for a in args]) == y[j]] if j in y else list(range(len(C[j])))
            if not A: ok = False; break
            keep.append(A)
        if ok:
            worlds += 1
            for j, s in enumerate(inner([[Cp[j][i] for i in A] for j, A in enumerate(keep)])): out[j] |= s
    return out, len(Z), worlds
if __name__ == '__main__':
    R = random.Random(sys.argv[1]); T = float(sys.argv[2]); C_ = Counter(); t0 = time.time()
    while time.time() - t0 < T:
        fam = R.choice(['affine', 'monotone', 'andor_xor', 'nand']); C = rand_circuit(R, R.randint(3, 10), FAM[fam], alts=R.choice([(1, 1), (1, 2), (1, 3)]), dup=.4)
        Cp = intervene(R, C); y = run(C, [R.randrange(len(a)) for a in C]); obs = {j: y[j] for j in range(len(C)) if R.random() < R.choice([.2, .5, .8])}
        if R.random() < .1 and obs: j = R.choice(list(obs)); obs[j] ^= 1
        B, nw = brute(C, Cp, obs)
        inner = karr if fam == 'affine' else bounds if fam == 'monotone' else cbrute
        cmp = lambda a, b: a != b   # full set comparison for every family (lo/hi returns {v} or {0,1})
        S1, k1, w1 = sep(C, Cp, obs, inner); S2, k2, w2 = sep2(C, Cp, obs, inner, False); S3, k3, w3 = sep2(C, Cp, obs, inner, True)
        C_['inst'] += 1; C_['nodes'] += len(C); C_['k (#0058)'] += k1; C_['k_c'] += k2; C_['k_c+AC'] += k3
        for nm, S in (('sep58', S1), ('sep2', S2), ('sep2+AC', S3)): C_[nm + ' wrong'] += sum(cmp(a, b) for a, b in zip(S, B))
        C_['enum 58'] += 2 ** k1; C_['enum c+AC'] += 2 ** k3
    print(sys.argv[1], dict(C_))
