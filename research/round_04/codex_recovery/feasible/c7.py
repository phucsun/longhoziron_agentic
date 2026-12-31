from c6 import *
class Recourse:
    def __init__(self,g):
        self.g=g
        self.decision=lru_cache(None)(self._decide)
    def _decide(self,ids,x):
        g=self.g
        # All worlds in a cell give the same sequence of observed replies.
        T=tuple(g.targets[i] for i in ids)
        choices=dict.fromkeys((x,)+T)
        return min(((sum(g.dist(y,t) for t in T),j,y) for j,y in enumerate(choices)))
    def partition(self,Q):
        cells={}
        for i in range(len(self.g.h)):
            x,a=self.g.run(i,Q)
            cells.setdefault((x,a),[]).append(i)
        return {a:self.decision(tuple(ids),x) for (x,a),ids in cells.items()}
    def choose(self,s):
        g=self.g
        ranks=orders(g.ids,s)
        return [pick({Q:sum(v[0] for v in self.partition(Q).values()) for Q in itertools.combinations(g.ids,b)},ranks) for b in (1,2,3)]
    def answer(self,Q,reply,hybrid):
        d=self.partition(Q).get(reply)
        if d is None:return hybrid,'outside'
        if d[1]==0:
            assert hybrid==self.g.states[d[2]]
            return hybrid,'hybrid'
        return self.g.states[d[2]],'update'
def assess(s,w,arms,lib,previous):
    models,meta=synth(s,[w],lib)
    assert previous['seed']==s and reduce(w,models)==previous['arms']['guard']['keys']
    g=Cube(w,[models[i] for i in previous['arms']['guard']['keys']])
    r=Recourse(g)
    tic=time.perf_counter()
    p=r.choose(s)
    out=dict(seed=s,damage=previous['damage'],plans=p,seconds=time.perf_counter()-tic,arms={})
    lab=Cube(w,[models[0],I.M.rules(s)[0]])
    @lru_cache(None)
    def evaluate(Q):
        x,a=lab.run(1,Q)
        state,tag=r.answer(Q,a,lab.states[x])
        return report(len(Q),state,w)|dict(outside=int(tag=='outside'),update=int(tag=='update'))
    for n,qs in [('old',previous['arms']['guard']['plans']),('new',p)]:
        out['arms'][n+'-hybrid']=audit(lab,w,qs)
        out['arms'][n+'-update']=[{k:statistics.mean(evaluate(tuple(q))[k] for q in group) for k in evaluate(())} for group in qs]
    out['oracle']=[min((evaluate(Q)['loss'],Q) for Q in itertools.combinations(g.ids,b)) for b in (1,2,3)]
    return out
if __name__=='__main__':
    lib={s:traced(source(s)) for s in range(1300,1312)}
    for args,row in zip(load(),rows('c6.jsonl')):print(json.dumps(assess(*args,lib,row)),flush=True)
