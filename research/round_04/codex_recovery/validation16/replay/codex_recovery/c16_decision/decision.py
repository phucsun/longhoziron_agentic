"""Finite consistent worlds. Only factual samples and archive metadata enter selection."""
from itertools import product
from functools import lru_cache
from collections import defaultdict
from math import log2
def fn(k,x,u):
    return (x,u,max(x,u),min(x,u),1,2,3,4)[k]
def answer(h,q):
    j,x,z,u,t=q
    k,d=h[j]
    return fn(k,z if d<=t else x,u)
def end(h,u,v,p):
    y=[p.get(i,b) for i,b in enumerate(v)]
    for j,(k,d) in enumerate(h):
        if d<=2:y[j+1]=fn(k,y[j],u[j])
    return tuple(y)
def target(h,u,root):
    t=[root]
    for j,(k,d) in enumerate(h):t.append(fn(k,t[-1],u[j]))
    return tuple(t)
def necessary(h,t,v):
    return tuple((i,a) for i,a in enumerate(t) if a!=v[i] and (i==0 or h[i-1][1]>2))
def build(root,v,u,Q,variant='joint'):
    H=tuple(product(*[[(k,d) for k in range(8) if fn(k,v[j],b)==v[j+1] for d in (1,2,99)] for j,b in enumerate(u)]))
    T=[target(h,u,root) for h in H]
    N=[necessary(h,t,v) for h,t in zip(H,T)]
    Y=[[answer(h,q) for h in H] for q in Q]
    @lru_cache(None)
    def leaf(I):
        if not I:raise ValueError('empty support')
        p={0:root}
        for j in range(1,len(v)):
            # A persistent writer imposes a value. A reconciling writer will overwrite.
            needs={T[i][j] for i in I if H[i][j-1][1]>2}
            if variant=='state':needs={T[i][j] for i in I}
            if len(needs)==1 and v[j] not in needs:p[j]=next(iter(needs))
        bad=[sum(a!=b for a,b in zip(end(H[i],u,v,p),T[i])) for i in I]
        return p,(sum(b>0 for b in bad),sum(bad),len(p)*len(I))
    @lru_cache(None)
    def parts(I,q):
        a=defaultdict(list)
        for i in I:a[Y[q][i]].append(i)
        return {b:tuple(w) for b,w in a.items()}
    @lru_cache(None)
    def search(I,b,method):
        risk=leaf(I)[1]
        if not b or (not risk[0] and method=='decision'):return risk,None
        best=None
        for q in range(len(Q)):
            g=parts(I,q)
            if len(g)<2:continue
            if method=='model':key=(sum(len(J)*log2(len(J)) for J in g.values()),)
            elif method=='necessity':
                key=(sum(len(J)*len({N[i] for i in J}) for J in g.values()),)
            else:key=tuple(map(sum,zip(*(search(J,b-1,method)[0] for J in g.values()))))
            if best is None or key<best[0]:best=(key,q)
        if best is None or (method=='decision' and risk<=best[0]):return risk,None
        return best
    return H,T,N,leaf,parts,search
