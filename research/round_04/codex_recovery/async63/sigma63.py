"""#0063 Sigma2-hardness of MINLOG (value logging), machine check of the reduction from EXISTS-FORALL SAT.
Phi = EXISTS X FORALL Y phi(X,Y), phi a 3-DNF. CC: hidden free bits = one-hot type (G, beta, a_i^+, a_i^-, k^+, k^-),
a (n bits), y (m bits). Observed node 'valid' = 1 forces: exactly one type, beta-worlds need NOT phi(a,y), other types
have a=y=0. Candidates: kappa, z_i, zbar_i (deterministic functions). Label (cf latch, no intervention) per type.
Claim: MINLOG(k=n+1) is YES  <=>  Phi true. Also checks that the minimum is n+1 exactly when YES."""
import itertools, random, sys, os
H = os.path.dirname(os.path.abspath(__file__))
for d in ('async58', 'async60'): sys.path.insert(0, os.path.join(H, '..', d))
from obs60 import ihs, brute_min
def build(n, m, dnf):
    T = 2 * n + 3                                  # 0:G 1:beta 2..n+1: a_i^+  n+2..2n+1: a_i^-  2n+2: k^+  ... wait k^- below
    T = 2 * n + 4; G, BETA, KP, KM = 0, 1, 2 * n + 2, 2 * n + 3
    AP = lambda i: 2 + i; AM = lambda i: 2 + n + i
    free = [(('xor', 0), [0]), (('xor', 0), [1])]
    C = [free for _ in range(T + n + m)]          # nodes 0..T-1 type bits, then a, then y
    tb = list(range(T)); ab = list(range(T, T + n)); yb = list(range(T + n, T + n + m)); allb = tb + ab + yb
    def tab(args, fn):
        return [(('tab', {xs: int(fn(xs)) for xs in itertools.product((0, 1), repeat=len(args))}), [('n', a) for a in args])]
    def typ(xs): return xs.index(1) if sum(xs[:T]) == 1 else None
    def phi(a, y): return any(all((a if v[0] == 'x' else y)[v[1]] == s for v, s in term) for term in dnf)
    def valid(xs):
        t = typ(xs[:T]); a = xs[T:T + n]; y = xs[T + n:]
        if t is None: return 0
        if t == BETA: return int(not phi(a, y))
        return int(not any(a) and not any(y))
    C.append(tab(allb, valid)); V = len(C) - 1
    def coord(kind, i):
        def f(xs):
            t = typ(xs[:T]); a = xs[T:]
            if t is None: return 0
            if kind == 'kappa': return int(t in [AP(j) for j in range(n)] + [AM(j) for j in range(n)] + [KP])
            if t == G: return 0
            if t == BETA: return (1 - a[i]) if kind == 'z' else a[i]
            if t in (KP, KM) or t in [AP(j) for j in range(n)]: return 1
            if t in [AM(j) for j in range(n)]: return 0 if t == AM(i) else 1
        return f
    cand = []
    C.append(tab(tb + ab, coord('kappa', 0))); cand.append(len(C) - 1)
    for i in range(n):
        C.append(tab(tb + ab, coord('z', i))); cand.append(len(C) - 1)
        C.append(tab(tb + ab, coord('zbar', i))); cand.append(len(C) - 1)
    def label(xs):
        t = typ(xs)
        return int(t in [G, KP] + [AP(j) for j in range(n)])
    C.append(tab(tb, label)); L = len(C) - 1
    return C, {V: 1}, {L: {1}}, cand, phi
def truth(n, m, phi):
    return any(all(phi(x, y) for y in itertools.product((0, 1), repeat=m)) for x in itertools.product((0, 1), repeat=n))
def rand_dnf(R, n, m):
    lits = [('x', i) for i in range(n)] + [('y', j) for j in range(m)]
    return [[(v, R.randint(0, 1)) for v in R.sample(lits, R.randint(1, min(3, len(lits))))] for _ in range(R.randint(1, 6))]
if __name__ == '__main__':
    R = random.Random(sys.argv[1]); N = int(sys.argv[2]); cnt = {'inst': 0, 'yes': 0, 'wrong': 0, 'min!=n+1 on yes': 0, 'brute checked': 0, 'brute disagree': 0}
    for it in range(N):
        n, m = R.randint(1, 2), R.randint(1, 2); dnf = rand_dnf(R, n, m)
        C, obs, req, cand, phi = build(n, m, dnf); tv = truth(n, m, phi)
        S, calls, nD = ihs(C, C, obs, req, cand)
        ok = S is not None and len(S) <= n + 1
        cnt['inst'] += 1; cnt['yes'] += tv; cnt['wrong'] += ok != tv; cnt['min!=n+1 on yes'] += tv and (S is None or len(S) != n + 1)
        if n == 1 and m == 1:
            b = brute_min(C, C, obs, req, cand); cnt['brute checked'] += 1
            cnt['brute disagree'] += (None if S is None else len(S)) != b
    print(sys.argv[1], cnt)
