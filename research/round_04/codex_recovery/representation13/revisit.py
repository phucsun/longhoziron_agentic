from represent import *
import json
from collections import Counter
D=list(map(json.loads,open('../ident12/dev.jsonl')))
N=[x for x in map(json.loads,open('../ident12/new.jsonl')) if x['mode']=='pair']
def observed(x):
    return [(tuple(x['old'][:2]),x['old'][2])]+[((a,b),y) for (j,a,b),y in zip(x['Q'],x['Y']) if j==1]
for n in [4,8,16,32,240]:
 E=graph([observed(x) for x in D if x['mode']=='pair'][:n],(0,1))
 P=list(partitions(2,E,3));print(n,len(E),len(P))
print(P[:1])
import sys
sys.path.insert(0,'../ident12')
from worlds import drd,TABLES
def belief(x,P):
    r=x['root'];a,b,c=x['old'];Q=x['Q'];B=Counter()
    for f in TABLES:
        if f[a]!=b or x['done'] and f[r]!=x['live'][0]:continue
        for p in P:
            for h in TABLES:
                if h[p[a,b]]!=c:continue
                ans=tuple(f[u] if not k else h[p[u,v]] for k,u,v in Q)
                B[(f[r],h[p[r,f[r]]]),ans]+=1
    return B
with open('legacy.jsonl','w') as out:
 for mode in ['pair','tables','memory']:
    stats=Counter()
    for x in map(json.loads,open('../ident12/new.jsonl')):
        if x['mode']!=mode:continue
        try:p,q,_=drd(belief(x,P),x['live'],x['Y'].__getitem__)
        except KeyError:p=None;q=None
        bad=p is not None and [p.get(j,v) for j,v in enumerate(x['live'])]!=x['target']
        stats['cert']+=p!=None;stats['bad']+=bad;stats['blocked']+=q==None
        stats['reads']+=len(q) if q!=None else 0
        stats['recovered']+=p!=None and not bad and not x['out']['match']['cert']
        print(json.dumps(dict(i=x['i'],mode=mode,cert=p!=None,bad=bad,q=q)),file=out)
    print(mode,stats)
