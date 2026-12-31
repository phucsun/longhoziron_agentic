"""P2 again with the classifier corrected: joint constraints from ambiguous writes are factors too. Fresh seeds c54p-*, prediction gap = 0 on forests."""
import sys; sys.path.insert(0,'.')
import exp54 as X
from exp54 import *
def trees(P):
    base=X_trees(P); ev=[f for f in (evidence(P,j) for j in range(len(P.I.events))) if f]
    if not ev or not base: return base
    par,dirty,last=reach(P); L,_,_=local(P); const={-1}|{j for j,b in enumerate(L) if dirty[j] and len(b)==1}; out={}
    for v,j in enumerate(last):
        if v not in base: continue
        G,st=set(),[j]
        while st:
            q=st.pop()
            if q in G or q in const: continue
            G.add(q); st+=[p for t in par[q] for p in t if p is not None and p not in const]
        up={}; ok=True
        def find(a):
            while up.setdefault(a,a)!=a: a=up[a]
            return a
        F=[(('f',q),{('t',m) for m,_ in P.I.events[q].cands if m is not None}|{p for t in par[q] for p in t if p in G}|{q}) for q in G]+[(('e',i),set(sc)) for i,(sc,_) in enumerate(ev)]
        for f,sc in F:
            for s in sc: a,b=find(f),find(s); ok&=a!=b; up[a]=b
        # any joint constraint on a mechanism used in the cone also counts as shared information outside the local rule
        th={('t',m) for q in G for m,_ in P.I.events[q].cands if m is not None}; out[v]=ok and not any(set(sc)&th for sc,_ in ev)
    return out
X_trees=X.trees; X.trees=trees
X.acyclic(sys.argv[1],int(sys.argv[2]))
