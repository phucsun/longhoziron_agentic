import sys, time, random
from collections import Counter
from asim import *; import solve56 as S; from oracle_codex import oracle
seed, secs, mode = sys.argv[1], float(sys.argv[2]), sys.argv[3]; R = random.Random(seed); C = Counter(); t0 = time.time(); bad = []
from reduce54 import solve54
while time.time()-t0 < secs:
    if mode == 'oracle':
        I, t = generate(R, T=R.randint(10, 20), nsrc=R.randint(1, 3) if 0 else R.randint(2, 3), nlat=R.randint(1, 5), nlev=R.randint(0, 2), nmech=R.randint(1, 3), delta=R.randint(0, 3), Lam=R.randint(3, 8), ext=R.choice([0, .3, .6]), known=R.random() < .3)
        try: o = oracle(I, cap=600000)
        except OverflowError: C['too big'] += 1; continue
        a, _ = S.sets(I); C['cases'] += 1; o = None if o is None else {k: set(v) for k, v in o.items()}
        if a != o: C['MISMATCH'] += 1; bad.append((I, a, o))
        b, _ = S.sets(I, collapse=False); C['collapse changes result'] += a != b; c, _ = S.certify(I); C['latches'] += len(c)
        if a: C['certify differs from sets'] += any((c[v] is not None) != (len(a[v]) == 1) for v in a); C['truth outside set'] += any(t['cf'][v] not in a[v] for v in a); C['certified'] += sum(len(x) == 1 for x in a.values())
        else: C['no world'] += 1
    else:
        I, t = generate(R, T=R.randint(10, 40), nsrc=R.randint(2, 4), nlat=R.randint(1, 10), nlev=0, nmech=R.randint(1, 4), delta=R.randint(0, 4), ext=R.choice([0, .3, .6]), known=R.random() < .3)
        a, _ = S.certify(I); b = solve54(I); C['cases'] += 1; C['latches'] += len(a); C['MISMATCH with graph54'] += a != b
        if a != b: bad.append((I, a, b))
print(seed, mode, dict(C)); [print(x) for x in bad[:1]]
