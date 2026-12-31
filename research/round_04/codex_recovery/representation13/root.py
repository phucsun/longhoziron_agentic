from eval13 import *
from collections import Counter
def audit(x):
 train,D,pre,extra,Q,live,Y,t,true=create(x['i'],6)
 spaces=[lookup(infer(z),d[:3]) for z,d in zip(train,D)]
 known=compile_belief(spaces,pre,extra,Q)
 # Only know the logged erroneous input and that it differed from the old value.
 B=Counter()
 for a in range(3):
    if a!=x['wrong']:B.update(compile_belief(spaces,a,extra,Q))
 assert all(sig in B for sig in known)
 for k,b in [('known',known),('unknown',B)]:
    p,q,_=drd(b,live,Y.__getitem__,cap=3)
    filt={z for z,ans in b if all(ans[j]==Y[j] for j in q)}
    assert t in filt
    ok=len({z[0] for z in filt})==1
    if k=='known':assert (p is not None)==x['R']['all']['cert']
    print(json.dumps(dict(i=x['i'],k=k,cert=p is not None,root=ok,needed=t[0]!=live[0],did=p is not None and 0 in p,n=len(filt))))
for x in map(json.loads,open('fresh.jsonl')):
 if x['regime']=='normal':audit(x)
