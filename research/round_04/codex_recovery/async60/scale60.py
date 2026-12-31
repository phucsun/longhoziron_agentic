"""Scaled comparison (no brute): SCR vs S' enumeration vs direct SAT; correctness cross-checked SCR == SAT (== S' when run)."""
import random, sys, time, os, signal
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async58'))
from dich58 import rand_circuit, FAM, karr, bounds
from hid58 import intervene, run
from act60 import scr, prep
from sat60 import solve
R = random.Random(sys.argv[1]); N = int(sys.argv[2]); n = int(sys.argv[3]); po = float(sys.argv[4]); C_ = Counter(); tm = Counter()
for it in range(N):
    fam = R.choice(['affine', 'monotone']); C = rand_circuit(R, n, FAM[fam], alts=(1, 3), dup=.3); Cp = intervene(R, C)
    y = run(C, [R.randrange(len(a)) for a in C]); obs = {j: y[j] for j in range(n) if R.random() < po}
    yc = run(Cp, [R.randrange(len(a)) for a in C]); T_ = R.sample(range(n // 2, n), 2); req = {t: {yc[t]} for t in T_}
    inner = karr if fam == 'affine' else bounds
    t = time.time(); s_sat = solve(C, Cp, obs, req); tm['sat'] += time.time() - t
    t = time.time(); ok, solves, maxU, kc = scr(C, Cp, obs, req, inner); tm['scr'] += time.time() - t
    C_['inst'] += 1; C_['safe'] += s_sat; C_['scr!=sat'] += ok != s_sat; C_['kc'] += kc; C_['kc max'] = max(C_['kc max'], kc)
    C_['solves'] += solves; C_['maxU'] += maxU; C_['log2 enum S\' sum'] += kc
    C_['safe&U=0'] += s_sat and maxU == 0
print(sys.argv[1:], dict(C_), {k: round(v, 2) for k, v in tm.items()})
