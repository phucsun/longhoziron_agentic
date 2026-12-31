"""#0060 COMMON-SAFE under incomplete factual logs by split-relaxation + counterexample-guided refinement (SCR).
Safe_a := conjunction over required cf latches t in T_a of y'_t in allow_a[t] (preconditions of a recovery action).
relax(U-assignment): known = obs + assigned + values forced by computation; every other factual value is split into a free
copy per reader within its sound domain F -> product of local choice sets (superset of true worlds) -> CC solver on C'.
Certified on a branch if every required latch stays inside allow; otherwise branch on a Z node. At a leaf with all of Z
assigned the relaxation is exact (Theorem S'), so the answer is exact (sound and complete)."""
import itertools, random, sys, os, time
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async58'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async59'))
from dich58 import ev, karr, bounds, setprop, rand_circuit, FAM
from hid58 import brute, intervene, run, cbrute, parents
from hid59 import ac, is_choice
def prep(C, obs):
    anc = set(); st = list(obs)
    while st:
        j = st.pop()
        for p in parents(C[j]):
            if p not in anc: anc.add(p); st.append(p)
    Hc = sorted(anc - set(obs)); F = [set(x) for x in setprop(C)]
    F = ac(C, obs, F)
    Z = [h for h in Hc if len(F[h]) > 1 and is_choice(C[h], F)]
    return Hc, F, Z
def relax(C, Cp, obs, Hc, F, sigma, inner):
    y = dict(obs); y.update(sigma)
    for h in Hc:                                  # forced values: all alternatives agree for every completion of unknown parents
        if h in y: continue
        if len(F[h]) == 1: y[h] = next(iter(F[h])); continue
        vs = set()
        for f, args in C[h]:
            for xs in itertools.product(*[[a] if isinstance(a, int) else ([y[a[1]]] if a[1] in y else sorted(F[a[1]])) for a in args]):
                vs.add(ev(f, list(xs)))
        if len(vs) == 1: y[h] = next(iter(vs))
    keep = []
    for j in range(len(C)):
        if j in y:
            A = [i for i, (f, args) in enumerate(C[j]) if any(ev(f, list(xs)) == y[j] for xs in itertools.product(*[[a] if isinstance(a, int) else ([y[a[1]]] if a[1] in y else sorted(F[a[1]])) for a in args]))]
            if not A: return None                 # branch inconsistent
        else: A = list(range(len(C[j])))
        keep.append(A)
    return inner([[Cp[j][i] for i in A] for j, A in enumerate(keep)]), y
def scr(C, Cp, obs, req, inner, pick='readers'):
    """req: {t: allowed set}. Returns (safe?, relaxed solves, max |U|)."""
    Hc, F, Z = prep(C, obs)
    if any(not s for s in F): return True, 0, 0, len(Z)     # no world: vacuous (reported separately)
    readers = Counter(a[1] for alts in C for f, args in alts for a in args if not isinstance(a, int))
    stats = Counter()
    def rec(sigma):
        stats['solves'] += 1; stats['maxU'] = max(stats['maxU'], len(sigma))
        r = relax(C, Cp, obs, Hc, F, sigma, inner)
        if r is None: return True
        S, y = r
        if all(S[t] <= ok for t, ok in req.items()): return True
        free = [h for h in Z if h not in y]
        if not free: return False                 # exact leaf (S'): a bad world exists
        h = max(free, key=lambda h: (readers[h], -h)) if pick == 'readers' else free[0]
        return all(rec({**sigma, h: v}) for v in sorted(F[h]))
    ok = rec({})
    return ok, stats['solves'], stats['maxU'], len(Z)
if __name__ == '__main__':
    R = random.Random(sys.argv[1]); T = float(sys.argv[2]); C_ = Counter(); t0 = time.time()
    while time.time() - t0 < T:
        fam = R.choice(['affine', 'monotone', 'andor_xor'])
        C = rand_circuit(R, R.randint(4, 11), FAM[fam], alts=R.choice([(1, 2), (1, 3)]), dup=.4); Cp = intervene(R, C)
        y = run(C, [R.randrange(len(a)) for a in C]); obs = {j: y[j] for j in range(len(C)) if R.random() < R.choice([.3, .5, .7])}
        B, nw = brute(C, Cp, obs)
        if nw == 0: continue
        T_ = R.sample(range(len(C)), R.randint(1, 3)); yc = run(Cp, [R.randrange(len(a)) for a in C])
        req = {t: {yc[t]} for t in T_}            # require the value of one random cf world (safe iff identified to it)
        truth = all(B[t] <= ok for t, ok in req.items())
        inner = karr if fam == 'affine' else bounds if fam == 'monotone' else cbrute
        ok, solves, maxU, kc = scr(C, Cp, obs, req, inner)
        C_['inst'] += 1; C_['safe'] += truth; C_['wrong'] += ok != truth
        C_['solves'] += solves; C_['enum S\''] += 2 ** kc; C_['kc'] += kc; C_['maxU'] += maxU
        C_['safe & U=0'] += truth and maxU == 0; C_['safe & kc>0'] += truth and kc > 0; C_['safe & kc>0 & U<kc'] += truth and kc > 0 and maxU < kc
    print(sys.argv[1], dict(C_))
