"""Finite deterministic writer ensembles. No labels in plan()."""
from itertools import combinations
from functools import lru_cache
from copy import deepcopy
import json, random

def flat(s):
    return {(t,i,k):v for t,rows in s.items() for i,row in rows.items() for k,v in row.items()}

def loss(x,y):
    a,b=flat(x),flat(y)
    return len(a.keys() ^ b.keys())+sum(a[k]!=b[k] for k in a.keys() & b.keys())

def apply(s,writes):
    out=deepcopy(s)
    for t,i,k,v in writes:
        out.setdefault(t,{}).setdefault(i,{})[k]=v
    return out

def call(h,s,e):
    w=e['writer']
    if w in ('agent','user'):
        a=e['input']
        return [(a['table'],a['id'],a['field'],a['value'])]
    return [tuple(x) for x in h[w](deepcopy(s),deepcopy({k:e[k] for k in ('id','input','writer')}))]

def check(h,s,events):
    for e in events:
        assert sorted(call(h,s,e))==sorted(map(tuple,e['writes'])),e['id']
        s=apply(s,e['writes'])
    return s

class Graph:
    """Intern exact states including iteration order. Edge memo is local to one trace."""
    def __init__(self,s,events,models):
        self.models=models
        self.states=[]
        self.index={}
        self.intern(s)
        self.events=[{k:e[k] for k in ('id','writer','input')} for e in events if e['writer']!='agent']
        self.edge=lru_cache(None)(self.step)
        self.distance=lru_cache(None)(lambda a,b:loss(self.states[a],self.states[b]))
        self.ids=[]
        self.writes={}
        x=0
        for e in events:
            if e['writer']!='agent':
                if e['writer']!='user' and any(s.get(k)!=self.states[x].get(k) for k in ('item','cat')):
                    self.ids.append(e['id'])
                    self.writes[e['id']]=[sorted(call(h,self.states[x],e)) for h in models]
                x=self.intern(apply(self.states[x],call(models[0],self.states[x],e)))
            s=apply(s,e['writes'])
        self.base=x
        self.targets=[self.run(i,None) for i in range(len(models))]
    def intern(self,s):
        key=json.dumps(s,separators=(',',':'))
        if key not in self.index:
            self.index[key]=len(self.states)
            self.states.append(s)
        return self.index[key]
    def step(self,j,x,i):
        e=self.events[j]
        return self.intern(apply(self.states[x],call(self.models[i],self.states[x],e)))
    def run(self,i,Q):
        x=0
        for j,e in enumerate(self.events):
            x=self.edge(j,x,i if Q is None or e['id'] in Q else 0)
        return x

def plans(g,seed,B=3,reps=20):
    ids=g.ids
    assert len(ids)>=B
    worlds=list(range(1,len(g.models))) or [0]
    tg=[g.targets[i] for i in worlds]
    D={q:sum(x!=w[0] for x in w[1:]) for q,w in g.writes.items()}
    rng=random.Random(seed)
    perms=[rng.sample(ids,len(ids)) for _ in range(reps)]
    result={}
    for b in range(1,B+1):
        costs={}
        for Q in combinations(ids,b):
            reached=[g.run(i,Q) for i in worlds]
            costs[Q]=tuple(sum(g.distance(x,t) for x,t in zip(reached,targets)) for targets in (tg,tg[1:]+tg[:1]))
        if b==1:
            V={q:-costs[q,][0] for q in ids}
        for name,score in [('random',dict.fromkeys(ids,0)),('D',D),('V',V)]:
            result[name,b]=[tuple(sorted(sorted(p,key=score.get,reverse=True)[:b])) for p in perms]
        for j,name in enumerate(('joint','rotated')):
            best=min(c[j] for c in costs.values())
            ties=[q for q,c in costs.items() if c[j]==best]
            # Lexicographic preference in the same random order as D and V.
            def choose(p):
                rank={i:1<<k for k,i in enumerate(reversed(p))}
                return max(ties,key=lambda Q:sum(rank[i] for i in Q))
            result[name,b]=[choose(p) for p in perms]
    return result
