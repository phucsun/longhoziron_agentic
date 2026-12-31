"""Exploratory #24 only. Distinguish certified coordinates and exact luck."""
from causes import cases,F,S
from policy import plan,follow
from partial import certified_edits
from collections import Counter
import json

def test(monotone):
    counts=Counter()
    for p,b,u,r,h in cases():
        t=json.loads(p.with_name(p.name.replace('always','twin')).read_text())[0]
        ws=[(f(1,v),(v,),i) for i,f in enumerate(F) for v in S if all(f(x,v)==y for x,y,_ in r)]
        if monotone:
            # Any monotone additive response g with g(0)=0, integer 0..4.
            from itertools import combinations_with_replacement
            ws=[(min(4,g[0]+v),(v,),g) for g in combinations_with_replacement(range(5),3)
                for v in S if all(min(4,g[x-1]+v)==y for x,y,_ in r)]
        tree=plan(ws,{w:1 for w in ws},1,[0],'uniform')
        query=isinstance(tree,tuple)
        targets=[dict(b,x=1,y=y) for y,(v,),_ in ws if not query or v==u]
        assert targets
        edits=certified_edits(b,targets,b)
        final=b|edits
        cert=follow(tree,lambda q:u) is not None
        counts[cert,final==t]+=1
        assert not any(b[k]==t[k]!=final[k] for k in b)
        counts['reads']+=int(query)
        if not cert and not monotone: print(p.stem,t['y'],b['y'],sorted({v['y'] for v in targets}))
    print(monotone,counts)
test(False)
test(True)
