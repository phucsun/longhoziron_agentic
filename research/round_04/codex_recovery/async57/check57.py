"""check57.py SEED SECS: ve57 against solve56 (SAT, #0056) and oracle_codex (exhaustive, written by Codex from the spec only)."""
import sys, os, time, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async56'))
from collections import Counter
from asim import generate; import ve57, solve56; from oracle_codex import oracle
R = random.Random(sys.argv[1]); T = float(sys.argv[2]); C = Counter(); t0 = time.time(); bad = []
while time.time()-t0 < T:
    small = R.random() < .4
    kw = dict(T=R.randint(10, 20), nsrc=R.randint(2, 3), nlat=R.randint(1, 5), nlev=R.randint(0, 2), nmech=R.randint(1, 3), delta=R.randint(0, 3), Lam=R.randint(3, 8)) if small else dict(T=R.randint(20, 60), nlat=R.randint(3, 15), nlev=R.randint(0, 3), nmech=R.randint(1, 4), delta=R.randint(0, 8))
    I, t = generate(R, ext=R.choice([0, .3, .6]), known=R.random() < .3, triggered=(trg := R.choice([0, 0, .5])), **kw); tr = R.random() < .5
    a = ve57.certify(I, trig=tr); b = solve56.certify(I, trig=tr)[0]; C['cases'] += 1; C['latches'] += len(b); C['ve != sat'] += a != b
    if a != b: bad.append(('sat', I, a, b))
    if small and not tr and not trg:
        try: o = oracle(I, cap=300000)
        except OverflowError: C['oracle too big'] += 1; continue
        s = ve57.sets(I); o = None if o is None else {k: set(v) for k, v in o.items()}; C['oracle cases'] += 1; C['ve sets != oracle'] += s != o
        if s != o: bad.append(('oracle', I, s, o))
print(sys.argv[1], dict(C)); [print(x) for x in bad[:1]]
