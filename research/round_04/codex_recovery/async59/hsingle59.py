"""Theorem H, single-latch form with F={id}: one escape e only on positive clauses. e=1 & all x=0 is always a world
(promise holds); a world with e=0 exists iff the monotone 3SAT formula is satisfiable. Per-node existence is exact
because clause nodes read only free bits and nobody reads them."""
import itertools, random, sys
from collections import Counter
R = random.Random(sys.argv[1]); C_ = Counter()
for it in range(int(sys.argv[2])):
    nv = 5
    if R.random() < .4: cls = R.sample([(s, t) for t in itertools.combinations(range(nv), 3) for s in (0, 1)], R.randint(17, 20))
    else: cls = [(R.randint(0, 1), tuple(R.sample(range(nv), 3))) for _ in range(R.randint(4, 20))]
    E = set()
    for xs in itertools.product((0, 1), repeat=nv + 1):
        x, e = xs[:nv], xs[nv]
        if all(any(x[v] == 1 for v in vs) or e == 1 if s else any(x[v] == 0 for v in vs) for s, vs in cls): E.add(e)
    sat = any(all(any(a[v] == s for v in vs) for s, vs in cls) for a in itertools.product((0, 1), repeat=nv))
    C_['inst'] += 1; C_['unsat'] += not sat; C_['promise violated'] += not E; C_['wrong'] += (0 in E) != sat
print(sys.argv[1], dict(C_))
