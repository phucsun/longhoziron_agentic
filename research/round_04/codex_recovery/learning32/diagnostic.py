"""Evaluator only. Empirical ceilings for deterministic policies."""
from evaluate import *
X,G=prepare()
for i,w in enumerate(X):
    twin=json.loads((source/f'raw/{i:03}-twin.json').read_text())
    u=twin['demand']
    assert all(min(4,x*G[i]+u)==y for x,y in w)
    assert twin['goal']==dict(x=2,y=min(4,2*G[i]+u),tag=1)
    assert w[-1][1]==json.loads((source/f'raw/{i:03}-ours.json').read_text())['initial']['y']
for split in (False,True):
    labels={}
    for i,w in enumerate(X):
        labels.setdefault((G[i] if split else None,tuple(w)),Counter())[target(i)]+=1
    print('fold-aware',split,len(labels),'maximum correct',sum(max(c.values()) for c in labels.values()),'conflicting windows',sum(len(c)>1 for c in labels.values()),'ambiguous records',sum(sum(c.values()) for c in labels.values() if len(c)>1))
    for k,c in labels.items():
        if split and len(c)>1:print(k,dict(c))
