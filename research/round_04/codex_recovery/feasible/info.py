"""Oracle grammar diagnostic. No learner sees these outputs."""
from independent import tran
from common import *
import math
def constraints(w,D=None):return tran.rows(w['s0'],w['E'],D)
def mass(P):return math.prod(sum(v for k,v in entries) for entries in P.values())
def one(s):
    w=I.ca(s,'sau')
    T=[world(s,j) for j in range(30000,30020)]
    fitted=[]
    D=constraints(w)
    for n in (0,1,2,5):
        if n:D=constraints(T[n-1],D) if n<3 else constraints(T[4],constraints(T[3],constraints(T[2],D)))
        p=tran.post(D)
        z=mass(p)
        assert z>0
        probs=[mass(tran.post(constraints(t,I.X.copy.deepcopy(D))))/z for t in T[5:]]
        assert all(-1e-9<=x<=1+1e-9 for x in probs)
        rng=random.Random(s)
        samples=[flat(tran.sim(w['s0'],w['E'],tran.draw(p,rng))) for _ in range(256)]
        disagree={k for k in set().union(*samples) if len({u.get(k) for u in samples})>1}
        fitted.append(dict(extra=n,meanmatch=statistics.mean(probs),ambiguous=len(disagree),classes=len(set(tuple(sorted(m.items())) for m in samples))))
    return dict(seed=s,info=fitted)
if __name__=='__main__':
    for s in range(1300,1312):print(json.dumps(one(s)),flush=True)
