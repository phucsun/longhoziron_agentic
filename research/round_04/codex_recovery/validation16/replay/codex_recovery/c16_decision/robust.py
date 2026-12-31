"""Minimize count of unresolved target vectors with no upper bound on live delay."""
from decision import *
from guard import deadline
import json
def choose(root,v,u,Q,budget,read):
    H,T,N,leaf,parts,_=build(root,v,u,Q)
    @lru_cache(None)
    def dp(I,b):
        if len({T[i] for i in I})==1:return 0,None
        best=len(I),None
        if b:
            for q in range(len(Q)):
                g=parts(I,q)
                if len(g)<=1:continue
                cost=sum(dp(J,b-1)[0] for J in g.values())
                if cost<best[0]:best=cost,q
        return best
    I=tuple(range(len(H)));a=[]
    for b in range(budget,0,-1):
        _,q=dp(I,b)
        if q is None:break
        a.append(q);I=parts(I,q)[read(q)]
    p,c=deadline(T,I,v)
    return p,c,a
if __name__=='__main__':
 for x in map(json.loads,open('evidence.jsonl')):
    p,c,a=choose(x['root'],x['v'],x['u'],x['archive'],2,x['answers'].__getitem__)
    y=end(x['hidden'],x['u'],x['v'],p)
    t=x['truth']
    ok=all(p.get(j,b)==t[j] for j,b in enumerate(x['v']))
    assert not c or ok
    print(json.dumps(dict(split=x['split'],i=x['i'],cert=c,ok=list(y)==t,late=ok,p=p,a=a)))
