"""Independent baselines. Exact DRD called unchanged on projected measurements."""
from collections import Counter,defaultdict
from math import log
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ident12'))
from worlds import drd

def split(m,q):
    children=defaultdict(dict)
    for w,n in m.items():
        children[w[1][q]][w]=n
    return children

def distribution(m):
    c=Counter()
    for (y,_),n in m.items():
        c[y]+=n
    return c

def search(m,sensors,b):
    # Independent finite-horizon decision tree enumeration using Python maps.
    n=sum(m.values())
    if len(distribution(m))==1:
        return n,0,None
    best=(0,0,None)
    if b:
        for q in sensors:
            groups=split(m,q)
            if len(groups)<2:continue
            subs=[search(g,[j for j in sensors if j!=q],b-1) for g in groups.values()]
            score=(sum(x for x,_,_ in subs),sum(y for _,y,_ in subs)-n)
            if score>best[:2]:
                best=(*score,q)
    return best

def greedy(m,sensors,rule,b):
    # Expected residual cross-class edge mass or conditional entropy.
    def residual(g):
        d=distribution(g)
        n=sum(d.values())
        if rule=='ec2':
            return n*(n*n-sum(x*x for x in d.values()))
        if rule=='targetMI':
            return sum(x*log(n/x) for x in d.values())
        if rule=='frequency':
            return n if len(d)>1 else 0
        raise ValueError(rule)
    groups={q:split(m,q) for q in sensors}
    gains={q:sum(residual(g) for g in parts.values()) for q,parts in groups.items()
           if len(parts)>1}
    if not gains:return None
    q=min(gains,key=gains.get)
    if rule=='frequency' and gains[q]==sum(m.values()):
        if b==1:return None
        # Stop if no pair of measurements can identify even one assignment.
        return search(m,sensors,b)[2]
    return q

def solve(rule,m,y,qs,read,b):
    if rule in ('candidate','declared','weighted','fresh'):
        belief=Counter()
        for (t,a),n in m.items():
            belief[((t,),tuple(a[q] for q in qs))]+=n
        plan,_,_=drd(belief,(y,),lambda j:read(qs[j]),budget=b,cap=1)
        return None if plan is None else plan.get(0,y)
    while m:
        d=distribution(m)
        if len(d)==1:return next(iter(d))
        if not b or not qs:return None
        q=search(m,qs,b)[2] if rule=='enum' else greedy(m,qs,rule,b)
        if q is None:return None
        m=split(m,q).get(read(q),{})
        qs=[j for j in qs if j!=q]
        b-=1
    return None

def direct(x,y,ref,cap,vector,qs,read,b):
    if vector is None:
        if 2 not in qs or not b:return None
        vector=read(2)
        b-=1
    diff=vector[ref-1]-vector[x-1]
    if y<cap or diff>=0:return min(cap,y+diff)
    if not b:return None
    return min(cap,read(1)+diff)
