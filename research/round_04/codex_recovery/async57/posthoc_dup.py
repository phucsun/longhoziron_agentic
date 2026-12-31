"""POST HOC (after lock, Codex round 3): latches whose arguments may read the same variable twice; ve57.sets vs oracle_codex, ve57 vs solve56; and the corrected T4 counterexample."""
import sys, os, time, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async56'))
from collections import Counter
import gen57, ve57, solve56; from oracle_codex import oracle
class Dup(random.Random):
    def sample(self, pop, k):
        pop = list(pop)
        if pop and isinstance(pop[0], str) and k == 2 and self.random() < .5: x = self.choice(pop); return [x, x]
        return super().sample(pop, k)
R = Dup(sys.argv[1]); C = Counter(); t0 = time.time(); bad = []
while time.time()-t0 < float(sys.argv[2]):
    I, t = gen57.generate(R, T=R.randint(10, 20), nsrc=R.randint(2, 3), nlat=R.randint(1, 5), nlev=R.randint(0, 2), nmech=R.randint(1, 3), delta=R.randint(0, 3), Lam=R.randint(3, 8), ext=R.choice([0, .3, .6]), known=R.random() < .3)
    C['dup reads'] += sum(len(set(L['reads'])) < len(L['reads']) for L in I['latches'])
    a = ve57.certify(I); b = solve56.certify(I)[0]; C['cases'] += 1; C['ve != sat'] += a != b
    try: o = oracle(I, cap=300000)
    except OverflowError: C['oracle too big'] += 1; continue
    s = ve57.sets(I); o = None if o is None else {k: set(v) for k, v in o.items()}; C['oracle cases'] += 1; C['ve sets != oracle'] += s != o; C['truth outside'] += bool(s) and any(t['cf'][v] not in s[v] for v in s)
    if s != o: bad.append((I, s, o))
print(sys.argv[1], dict(C)); [print(x) for x in bad[:1]]
