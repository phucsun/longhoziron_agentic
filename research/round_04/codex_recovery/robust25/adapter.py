from policy import plan, follow, simple
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'causal24'))
from core import decide
from itertools import product

def g(m,x):
    return (0,x,2*x,(x+1)//2,max(0,x-2),min(x,2))[m]

def value(m,x,u):
    return min(4,g(m,x)+u)

def prior(history):
    counts=[1]*6
    for pair in history:
        for m in range(6):
            if all(g(m,x)==raw-u for x,u,raw in pair):
                counts[m]+=1
    return counts

methods='owner direct cold24 lookup hard uniform freq simple learned guard fullread'.split()
def recover(method,trigger,ref,x,y,history,sensors,budget,read):
    if not trigger:
        return None
    if method=='owner':
        return y
    if method=='direct':
        return max(0,y-x+ref)
    if method=='cold24':
        fs=[lambda z,u,m=m:value(m,z,u) for m in (0,1)]
        return decide(fs,range(5),[(x,y,None)],ref,(lambda:read(0)) if budget and 0 in sensors else None)[0]
    counts=prior(history) if method in ('lookup','hard','freq','simple','learned','guard') else [1]*6
    best=counts.index(max(counts))
    if method=='lookup':
        if not budget or 0 not in sensors:
            return None
        return value(best,ref,read(0))
    worlds=[(value(m,ref,u),(u,g(m,x)+u),m) for m,u in product(range(6),range(5))
            if value(m,x,u)==y and (method!='hard' or m==best)]
    if method=='simple':
        return simple(worlds,{w:counts[w[2]] for w in worlds},budget,sensors,read)
    if method=='fullread':
        for q in sensors[:budget]:
            z=read(q)
            worlds=[w for w in worlds if w[1][q]==z]
        targets={w[0] for w in worlds}
        return next(iter(targets)) if len(targets)==1 else None
    tree=plan(worlds,{w:counts[w[2]] for w in worlds},budget,sensors,method)
    return follow(tree,read)
