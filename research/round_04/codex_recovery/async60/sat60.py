"""Direct SAT baseline for COMMON-SAFE with incomplete logs: one call 'exists a consistent world violating Safe_a'.
Vars: y_j (factual), z_j (cf), one-hot choice c_{j,a}. Alternative a of node j: c_{j,a} & parents -> y_j = f_a, z_j = f'_a."""
import itertools
from pysat.solvers import Cadical153
from dich58 import ev
def solve(C, Cp, obs, req):
    n = len(C); Y = lambda j: j + 1; Z = lambda j: n + j + 1; nxt = [2 * n]
    def new(): nxt[0] += 1; return nxt[0]
    cl = []
    for j in range(n):
        cs = [new() for _ in C[j]]; cl.append(cs)
        for a, b in itertools.combinations(cs, 2): cl.append([-a, -b])
        for side, CC, V in ((0, C, Y), (1, Cp, Z)):
            for ci, (f, args) in zip(cs, CC[j]):
                ps = sorted({a[1] for a in args if not isinstance(a, int)})
                for pv in itertools.product((0, 1), repeat=len(ps)):
                    m = dict(zip(ps, pv)); v = ev(f, [a if isinstance(a, int) else m[a[1]] for a in args])
                    cl.append([-ci] + [(-V(p) if m[p] else V(p)) for p in ps] + [V(j) if v else -V(j)])
    for j, v in obs.items(): cl.append([Y(j) if v else -Y(j)])
    bad = []
    for t, ok in req.items():
        b = new(); bad.append(b)
        for v in ok: cl.append([-b, (-Z(t) if v else Z(t))])   # b -> z_t not in allowed
    cl.append(bad)
    s = Cadical153(bootstrap_with=cl); r = s.solve(); s.delete()
    return not r          # UNSAT -> safe
