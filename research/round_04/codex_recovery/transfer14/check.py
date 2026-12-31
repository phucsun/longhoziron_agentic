from model import *
# Independent exhaustive policy tree enumeration, validation on all reachable answer paths.
def opt(rows,b,c):
    if len({t for t,y in rows})==1 and sum(next(iter(rows))[0])<=c:return (sum(rows.values()),0)
    if not b:return (0,0)
    best=(0,0)
    for i in range(3):
        children=[opt({k:v for k,v in rows.items() if k[1][i]==a},b-1,c) for a in range(2) if any(y[i]==a for t,y in rows)]
        best=max(best,(sum(x for x,y in children),sum(y for x,y in children)-sum(rows.values())))
    return best
g=random.Random(15)
for _ in range(150):
    B={(tuple(g.choices(range(2),k=2)),tuple(g.choices(range(2),k=3))):g.randint(1,4) for i in range(8)}
    for c in [1,2]:
        score=cost=0
        for (t,y),w in B.items():
            p,q=decide(B,(0,0),y.__getitem__,2,c)
            if p!=None:
                assert p=={i:1 for i,x in enumerate(t) if x}
                score+=w
            cost-=w*len(q)
        assert (score,cost)==opt(B,2,c)
for i in range(14000,14010):
 lib,h=build(i)
 A=arms(h)
 for m in ['latest','mixed','recur']:
    args,l,Y,T=episode(lib,i*10,m)
    D,pre,e,Q=args
    # independent table reconstruction from observed local row values
    spec={'latest':lib[1],'recur':lib[0],'mixed':[lib[0][0],lib[1][1],lib[0][2]]}[m]
    for j,z in enumerate(D):
        assert z[0]==((z[0][0][0],*l[:j],*e),l[j])
    G=bind(A['joint'],[1,2,1] if m=='mixed' else [1]*3)
    assert (T,tuple(Y)) in belief(G,*args)
    assert (T,tuple(Y)) in belief(A['independent'],*args)
    assert sum(map(len,Q))==len(Y)==5
assert len(signature([(x,sum(x)%4) for x in product(range(3),repeat=3)])[0][0])==3
print('300 exhaustive weighted policy tests, 30 support checks, 3-variable 4-class test passed')
