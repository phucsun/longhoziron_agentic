"""One-measurement recovery with a shared expression and local nuisance variables."""
from collections import defaultdict, Counter
from dataclasses import dataclass
from itertools import product
from functools import lru_cache
from math import log
from pathlib import Path
import sys
root=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(root/'discover29'),str(root/'ident12')]
from induction import library,value
from worlds import drd

GRAMMAR=tuple(library(3))
@dataclass(frozen=True)
class Query:
    x:int
    cost:int=1
    allowed:bool=True
    isolated:bool=True
    matched:bool=True
    error:int=0

    def safe(self,budget):
        return self.allowed and self.isolated and self.matched and 0<self.cost<=budget and self.error>=0

@lru_cache(None)
def curves(e,cap):
    return tuple((a,u,tuple(min(cap,value(e,(x,a,u))) for x in range(cap+1)))
                 for a,u in product(range(cap+1),repeat=2))

def compatible(es,rows,cap,known=None):
    # Each row is (input, observed response, absolute error bound).
    return [(e,a,u,v) for e in es for a,u,v in curves(e,cap)
            if (known is None or u==known)
            and all(abs(v[x]-y)<=err for x,y,err in rows)]

def transfer(es,windows,cap):
    for rows,known in windows:
        fits={e for e,_,_,_ in compatible(es,rows,cap,known)}
        es=tuple(e for e in es if e in fits)
    return es

def outcomes(v,q,cap):
    y=v[q.x]
    return range(max(0,y-q.error),min(cap,y+q.error)+1)

def partition(worlds,q,cap):
    blocks=defaultdict(list)
    for j,(target,v) in enumerate(worlds):
        for z in outcomes(v,q,cap):blocks[z].append(j)
    return blocks

def separating(worlds,q,cap):
    return all(len({worlds[j][0] for j in group})==1
               for group in partition(worlds,q,cap).values())

def score(worlds,q,cap,method):
    # Syntactic assignment counts, with overlaps for bounded observations.
    blocks=partition(worlds,q,cap)
    sizes=Counter(j for group in blocks.values() for j in group)
    n=len(worlds)
    residual=gini=entropy=edges=unresolved=0
    for group in blocks.values():
        c=Counter()
        for j in group:c[worlds[j][0]]+=1/sizes[j]
        mass=sum(c.values())
        entropy-=mass*log(mass/n)
        gini+=mass*mass
        residual+=sum(w*log(mass/w) for w in c.values())
        edges+=mass*(mass*mass-sum(w*w for w in c.values()))
        if len(c)>1:unresolved+=mass
    return dict(IG=entropy,QBC=-gini,MI=-residual,EC2=-edges,
                enum=-unresolved,frequency=-unresolved)[method]

def decide(worlds,menu,observe,method,cap,rng,budget=1,allow_reference=False,ref=None):
    """worlds contains only (required action, candidate response vector), never real outputs."""
    queries=[q for q in menu if q.safe(budget) and (allow_reference or q.x!=ref)]
    log=dict(worlds=len(worlds),actions=sorted(set(t for t,_ in worlds)),q=None,cost=0,
             drd=False,answer=None,remaining=len(worlds),separators=[])
    def end(rows):
        targets={t for t,v in rows}
        log['remaining']=len(rows)
        log['end']=sorted(targets)
        log['state']='conflict' if not rows else 'act' if len(targets)==1 else 'ambiguous'
        return next(iter(targets)) if len(targets)==1 else None,log
    if len(log['actions'])<=1 or not queries or method=='passive':
        return end(worlds)
    def measure(q):
        assert q in queries and log['q'] is None
        log.update(q=q.x,cost=q.cost)
        z=observe(q.x)
        log['answer']=z
        return z
    sure=[]
    if method=='B':
        sure=[q for q in queries if separating(worlds,q,cap)]
        log['separators']=[q.x for q in sure]
    if sure:
        q=min(sure,key=lambda q:q.cost)
    elif method in ('B','DRD') and all(not q.error and q.cost==queries[0].cost for q in queries):
        belief=Counter(((target,),tuple(v[q.x] for q in queries)) for target,v in worlds)
        log['drd']=True
        plan,_,_=drd(belief,(-1,),lambda j:measure(queries[j]),budget=1,cap=1)
        if log['q'] is None:return end(worlds)
        result=end([(t,v) for t,v in worlds if v[log['q']]==log['answer']])
        assert result[0]==(plan[0] if plan else None)
        return result
    elif method=='random':
        q=rng.choice(queries)
    elif method=='direct':
        # Functional Direct after program induction: first informative eligible input.
        q=next((q for q in queries if len({v[q.x] for t,v in worlds})>1),None)
        if q is None:return end(worlds)
    else:
        rule='enum' if method in ('B','DRD') else method
        q=max(queries,key=lambda q:(score(worlds,q,cap,rule),-q.cost))
        if rule in ('enum','frequency') and not any(
                len({worlds[j][0] for j in ids})==1 for ids in partition(worlds,q,cap).values()):
            return end(worlds)
    z=measure(q)
    return end([(t,v) for t,v in worlds if z in outcomes(v,q,cap)])

def scalar(es,rows,r,cap,known=None):
    return [(v[r],v) for e,a,u,v in compatible(es,rows,cap,known)]
