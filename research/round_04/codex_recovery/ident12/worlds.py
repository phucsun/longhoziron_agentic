"""Factual observations at a fixed context. Never call a simulator writer from planning."""
import itertools,functools
from collections import Counter,defaultdict
V=range(3)
TABLES=list(itertools.product(V,repeat=3))
simple=[(0,1,2)]+[(i,)*3 for i in V]
def project(root,old,live,Q,receipt,kind):
    """Quotient by (target, possible answers) with exact multiplicity."""
    a,b,c=old
    F=simple if kind=='nominal' else TABLES
    G=[(k,f) for k in ([0,1] if kind=='parent' else [1]) for f in F]
    results=Counter()
    for f in F:
        if f[a]!=b or (receipt and f[root]!=live[0]):continue
        for parent,g in G:
            if g[(a,b)[parent]]!=c:continue
            t=(f[root],g[(root,f[root])[parent]])
            ans=tuple(f[x] if j==0 else g[(x,y)[parent]] for j,x,y in Q)
            results[t,ans]+=1
    return results

def drd(belief,live,read,budget=2,cap=2,can_write=True,goal='action',intact=False):
    # bit sets of worlds, regions and answers. Exact two-stage DRD with uniform prior on full tables.
    regions=defaultdict(int);answers=defaultdict(lambda:defaultdict(int));weights=[]
    for i,((t,Y),weight) in enumerate(belief.items()):
        bit=1<<i;weights.append(weight)
        p=tuple((j,v) for j,v in enumerate(t) if live[j]!=v)
        if len(p)<=cap and (can_write or t[0]==live[0]):
            regions[p if goal=='action' else (p,i)]|=bit
        for q,v in enumerate(Y):answers[q][v]|=bit
    @functools.lru_cache(None)
    def mass(m):
        n=0
        while m:
            t=m&-m;m-=t;n+=weights[t.bit_length()-1]
        return n
    def action(m):
        if not m:return None
        return next((p for p,S in regions.items() if m&S==m),None)
    @functools.lru_cache(None)
    def best(m,b):
        if action(m)!=None:return mass(m),0,None
        opt=0,0,None
        if b:
            for q,Y in answers.items():
                sub=[m&S for S in Y.values() if m&S]
                if len(sub)<2:continue
                future=[best(k,b-1) for k in sub]
                val=sum(z[0] for z in future),-mass(m)+sum(z[1] for z in future)
                if val>opt[:2]:opt=(*val,q)
        return opt
    m=(1<<len(weights))-1
    calls=[]
    for b in range(budget,0,-1):
        q=best(m,b)[2]
        if q is None:break
        calls.append(q)
        m&=answers[q][read(q)]
    p=action(m)
    return (dict(p if goal=='action' else p[0]) if p is not None else None),calls,mass(m)
