from common import *
from functools import lru_cache
names=('shop','repricer','reorder')
def compose(models,logs,product=True):
    # A whole writer is an atomic term. Check each call on its observed prefix.
    records=list(itertools.chain.from_iterable(obs(w) for w in logs))
    allowed={k:[j for j,h in enumerate(models) if all(sorted(call(h,x,e))==y for x,e,y in records if e['writer']==k)] for k in names}
    combos=itertools.product(*allowed.values()) if product else [(j,)*len(names) for j in range(len(models)) if all(j in a for a in allowed.values())]
    return [{k:models[j][k] for k,j in zip(names,a)} for a in combos],allowed

class Cube:
    # Exact evaluation of a schedule by transition sharing. Original state iteration order retained.
    def __init__(self,w,models):
        self.h=models
        self.states=[w['s0']]
        self.idx={json.dumps(w['s0']):0}
        self.E=[{k:e[k] for k in ('writer','input','id')} for e in w['E'] if e['writer']!='agent']
        self.labels={e['id']:i for i,e in enumerate(self.E)}
        self.step=lru_cache(None)(self._step)
        self.dist=lru_cache(None)(lambda i,j:loss(self.states[i],self.states[j]))
        self.ids=[]
        self.pre={}
        x=w['s0'];u=0
        for e in w['E']:
            if e['writer']!='agent':
                j=self.labels[e['id']]
                if e['writer']!='user' and any(x[k]!=self.states[u][k] for k in ('item','cat')):
                    self.ids.append(e['id'])
                    self.pre[e['id']]=u
                u=self.edge(0,j,u)[0]
            x=apply(x,e['writes'])
        self.base=u
        self.bridges=lru_cache(None)(self._bridge)
        self.targets=[self.run(i,None)[0] for i in range(len(models))]
    def edge(self,i,j,u):
        k=self.E[j]['writer']
        return self.step(None if k=='user' else self.h[i][k],j,u)
    def _step(self,fn,j,u):
        e=self.E[j]
        W=call({e['writer']:fn},self.states[u],e)
        state=apply(self.states[u],W)
        key=json.dumps(state)
        if key not in self.idx:
            self.idx[key]=len(self.states)
            self.states.append(state)
        return self.idx[key],tuple(sorted(W))
    def _bridge(self,u,start,stop):
        for j in range(start,stop):u=self.edge(0,j,u)[0]
        return u
    def run(self,i,Q):
        if Q is None:return self._full(i),()
        u=start=0;ans=[]
        for q in sorted(Q):
            j=self.labels[q]
            u=self.bridges(u,start,j)
            u,a=self.edge(i,j,u)
            ans.append(a)
            start=j+1
        return self.bridges(u,start,len(self.E)),tuple(ans)
    def _full(self,i):
        u=0
        for j in range(len(self.E)):u=self.edge(i,j,u)[0]
        return u
    def effect(self,q):
        out=[]
        x0,a0=self.run(0,(q,))
        for i,t in enumerate(self.targets):
            x,a=self.run(i,(q,))
            out.append((int(a!=a0),self.dist(x0,x),self.dist(x0,t)-self.dist(x,t)))
        return [statistics.mean(z) for z in zip(*out)]
    def costs(self,Q):
        return sum(self.dist(self.run(i,Q)[0],t) for i,t in enumerate(self.targets))
def orders(ids,s):
    rng=random.Random(s)
    return [{q:1<<j for j,q in enumerate(reversed(rng.sample(ids,len(ids))))} for _ in range(20)]
def pick(values,ranks):
    best=min(values.values())
    ties=[q for q,v in values.items() if v==best]
    return [max(ties,key=lambda Q:sum(p[i] for i in Q)) for p in ranks]
def choose(g,s):
    ranks=orders(g.ids,s)
    return [pick({Q:g.costs(Q) for Q in itertools.combinations(g.ids,b)},ranks) for b in (1,2,3)]
def audit(g,w,plans):
    @lru_cache(None)
    def score(q):
        u,_=g.run(1,q)
        return report(len(q),g.states[u],w)
    return [{k:statistics.mean(score(tuple(q))[k] for q in qq) for k in score(())} for qq in plans]
def run(s,w,arms):
    result=dict(seed=s,damage=loss(w['st'],w['rt']),arms={})
    h=[f for f,r in arms['DIV']]
    for label,prod in [('bundle',False),('product',True)]:
        tic=time.perf_counter()
        models,_=compose(h,[w],prod)
        g=Cube(w,models)
        p=choose(g,s)
        result['arms'][label]=dict(plans=p,effects={q:g.effect(q) for q in g.ids},worlds=len(models),targets=len(set(g.targets)),seconds=time.perf_counter()-tic)
    lab=Cube(w,[h[0],I.M.rules(s)[0]])
    assert lab.states[lab.targets[1]]==w['rt']
    result['truth']={q:[2*x for x in lab.effect(q)] for q in lab.ids}
    for a in result['arms'].values():a['metrics']=audit(lab,w,a['plans'])
    return result
if __name__=='__main__':
    for args in load():print(json.dumps(run(*args)),flush=True)
