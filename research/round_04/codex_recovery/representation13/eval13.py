from generate import create
from learn import *
import json
def trial(i,regime,n=6,l=2):
    train,D,pre,extra,Q,live,Y,t,true=create(i,n,regime)
    D=[z[:1+l] for z in D]
    S=[infer(a) for a in train]
    raw=[[(tuple(range(len(z[0][0]))),None)] for z in D]
    arms={'raw':raw,'scope':[[ (s,None) for s in sorted({s for s,p in group})] for group in S],
          'snapshot':[infer(a,False) for a in train],'one':[g[:1] for g in S],
          'all':S,'oracle':[[x] for x in true]}
    R={}
    for tag,classes in arms.items():
        spaces=[lookup(m,z) for m,z in zip(classes,D)]
        p,calls,tot=solve(spaces,pre,extra,Q,live,Y.__getitem__)
        if p is not None:assert all(live[j]!=v for j,v in p.items())
        y=tuple((p or {}).get(j,x) for j,x in enumerate(live))
        if tag=='all' and regime=='normal':assert p is None or y==t
        R[tag]=dict(ok=y==t,cert=p is not None,bad=p is not None and y!=t,loss=sum(x!=z for x,z in zip(y,t)),writes=len(p or {}),calls=calls,options=tot)
    return dict(i=i,regime=regime,pre=pre,wrong=D[0][0][0][0],live=live,t=t,axes=[s for s,p in true],num=[len(g) for g in S],inferred=[sorted({s for s,p in group}) for group in S],R=R)
if __name__=='__main__':
 for r in ['normal','drift','hidden']:
    for i in range(1030000,1030100):print(json.dumps(trial(i,r)))
