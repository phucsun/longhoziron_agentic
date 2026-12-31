"""Agreement of four independent exact solvers, soundness of the local bound, special cases."""
import random, sys, time
from collections import Counter
from solve import *
def run(seed, n, **kw):
    R = random.Random(seed); C = Counter(); bad = []
    for i in range(n):
        g = dict(n=R.randrange(2, 9), n_vars=R.randrange(3, 6), n_mech=R.randrange(1, 4), unattributed=R.choice([0, .3]), episodes=R.randrange(0, 3), n_pre=R.choice([0, 6])); I, T = generate(R, **g)
        P = Prob(I, **kw); a = solve(P); res = dict(plain=solve(P, False, False), cuts=solve(P, True, False), quot=solve(P, False, True), sat=sat(P), cutsat=sat(P, cut=True), hybrid=cut_exact(P, limit=200))
        for nm, fn in (('enum', lambda: enumerate_worlds(P, 2e4)), ('state', lambda: stateset(P, True, 20000))):
            try: res[nm] = fn(); C[nm] += 1
            except TooBig: C[nm+' skipped'] += 1
        for nm, r in res.items():
            if r != a: bad.append((seed, i, nm)); C['DISAGREE '+nm] += 1
        if kw.get('arbitrary'):
            cc = sat(P, coupled=True); C['coupled commits'] += sum(v is not None for v in cc.values()); C['RELAX UNSOUND'] += sum(a[v] is not None and cc[v] != a[v] for v in a)
        l = local_only(P); C['instances'] += 1; C['coords'] += len(a)
        for v in a:
            if l[v] is not None and l[v] != a[v]: C['LOCAL UNSOUND'] += 1
            C['exact committed'] += a[v] is not None; C['local committed'] += l[v] is not None
            if a[v] is not None and a[v] != T.target[v]: C['WRONG'] += 1
    return C, bad
if __name__ == '__main__':
    t = time.time(); kw = [dict(k=0), dict(k=1, extended=1), dict(k=1, arbitrary=1), dict(k=2, arbitrary=1)][int(sys.argv[2])]
    C, bad = run(int(sys.argv[1]), int(sys.argv[3]), **kw); print(kw, dict(C), bad[:5], f'{time.time()-t:.0f}s')
