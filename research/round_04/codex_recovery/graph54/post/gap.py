"""Post-confirmation diagnosis of random/k0/tree/gap = 2 (locked files untouched)."""
import sys; sys.path.insert(0,'.')
import exp54 as X, solve as S, random
from solve import *
seed=sys.argv[1]; kw=dict(X.BASE,n_pre=0); R=random.Random(f'{seed}/random'); real=S.evidence; tot=dict(tree=0,tree_ev=0,gap=0,gap_with_ev=0,gap_noev=0)
for c in range(150):
    I,t=generate(R,**kw); P=Prob(I,k=0); a,l=solve(P),local_only(P); tr=X.trees(P); ev=[j for j in range(len(I.events)) if real(P,j)]
    for v in a:
        if not tr.get(v,True): continue
        tot['tree']+=1; tot['tree_ev']+=bool(ev)
        if a[v] is not None and l[v] is None:
            tot['gap']+=1; tot['gap_with_ev']+=bool(ev)
            S.evidence=lambda P,j:None; b=solve(P); S.evidence=real
            tot['gap_noev']+=b[v] is not None
            print(seed,'case',c,'var',v,'exact',a[v],'local',l[v],'truth',t.target[v],'solve without evidence',b[v],'enum',enumerate_worlds(P,3e6)[v] if 1 else '', 'ev writes',[(j,I.events[j].cands,I.events[j].y) for j in ev])
print(seed,tot)
