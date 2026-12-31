"""Finite algebra workloads for cost measurements only. Separate truths from program tables."""
from dataclasses import dataclass,replace
from itertools import product
from random import Random
from pathlib import Path
import json
from policy31 import active
from induction import OPS
from independent import actual

@dataclass(frozen=True)
class Cell:
    label:str='base'
    count:int=63
    ops:int=4
    variables:int=2
    stages:int=1
    history:int=4
    budget:int=1
    domain:int=4

def grid():
    yield Cell()
    for axis,values in [('count',[8,24]),('ops',[2,3]),('variables',[3,4]),('stages',[2,3]),
                        ('history',[0,1,16,64]),('budget',[0,2,3])]:
        for n in values:
            yield replace(Cell(),label=f'{axis}{n}',**{axis:n})
    for n in (2,3):
        yield Cell(f'product{n}',count=63*4**(n-1),stages=n)
    for b in (0,1,2,3):
        yield Cell('archive' if b==1 else f'archive{b}',domain=7,history=-1,budget=b)

ANCHORS=[(0,0,1),(1,0,1),(0,0,(1,1,2)),(0,(1,0,1),2)]
def downstream(j,s):
    return tuple((j+i)%4 for i in range(s-1))

def ok(e,n):
    return isinstance(e,int) or (e[0]<n and ok(e[1],n) and ok(e[2],n))

def programs(c):
    pool=[(e,tail) for e in active.GRAMMAR if ok(e,c.ops) for tail in product(range(c.ops),repeat=c.stages-1)]
    if c.count>=len(pool):
        return pool,len(pool)
    keep=[(e,downstream(j,c.stages)) for j,e in enumerate(ANCHORS)]
    others=[p for p in pool if p not in keep]
    Random(3100).shuffle(others)
    chosen=set(keep+others[:c.count-len(keep)])
    return [p for p in pool if p in chosen],len(pool)

def build(c):
    codes,total=programs(c)
    def col(e,tail,x,a,u):
        y=min(6,active.value(e,(x,a,u)))
        for i,f in enumerate(tail):
            y=min(6,OPS[f](y,(u,a)[i%2]))
        return y
    def vector(e,t,params):
        a,u=sum(params[:-1]),params[-1]
        return tuple(col(e,t,x,a,u) for x in range(7))+(u,)
    return tuple(tuple(vector(e,t,p) for p in product(range(c.domain),repeat=c.variables)) for e,t in codes),total

def workload(c):
    if c.label.startswith('archive'):
        groups={}
        src=Path(__file__).resolve().parent.parent/'active30/confirmation.jsonl'
        for line in src.read_text().splitlines():
            j=json.loads(line)['case']
            h=j['history']
            qs=j['allowed']
            groups.setdefault(str(h),(h,[]))[1].append((j['rows'],j['r'],qs,
                {q:j['error'] if q!=7 else 0 for q in qs},{q:j['answers'][str(q)] for q in qs},
                actual(j['kind'],j['a'],j['u'],j['r'])))
        return list(groups.values())
    result=[]
    for j in range(4):
        def response(x,a,u):
            y=min(6,[x+a,x*a,x+a*u,x*a+u][j])
            if c.stages>=2:
                y=min(6,[y+u,y*u,min(y,u),max(y,u)][j])
            if c.stages>=3:
                y=min(6,[y*a,min(y,a),max(y,a),y+a][j])
            return y
        H=[]
        for t in range(c.history):
            a,u=(t+1)%4,(t//4+1)%4
            H.append(([(x,response(x,a,u),0) for x in (t%3,t%3+2)],u))
        held=[]
        for i,(a,u) in enumerate([(2,1),(1,3),(3,0),(1,2)]):
            x,r=[(0,2),(3,1),(1,3),(4,2)][i]
            qs=[q for q in range(8) if q not in (r,x)]
            held.append(([(x,response(x,a,u),0)],r,qs,{q:0 for q in qs},
                        {q:response(q,a,u) if q!=7 else u for q in qs},response(r,a,u)))
        result.append((H,held))
    return result
