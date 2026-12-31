"""Check feasibility after one observed response of the first child, with no promised future writes."""
from collections import defaultdict
from bench import *
from decision import fn,answer
C=Counter()
for i in range(980000,980960):
    root,v,u,Q,read,h,t=generate(i)
    a,p,c=model(root,v,u,Q,3)('robust',2,read)
    if c:continue
    C['unresolved']+=1
    H,T,*_=build(root,v,u,Q)
    I=[j for j,z in enumerate(H) if all(answer(z,Q[q])==read(q) for q in a)]
    # A world may emit no write before the observation, even if earlier histories were fast.
    outcomes=defaultdict(set)
    for j in I:
        outcomes[v[1]].add(T[j]);outcomes[T[j][1]].add(T[j])
    assert len(outcomes[v[1]])>1
    C['exists_informative_success']+=any(len(Y)==1 for Y in outcomes.values())
    C['guaranteed_all_branches']+=all(len(Y)==1 for Y in outcomes.values())
    obs=t[1] if h[0][1]==1 else v[1]
    if len(outcomes[obs])==1:
        val=next(iter(outcomes[obs]))
        assert list(val)==t
        C['identified_stable']+=1
print(C)
