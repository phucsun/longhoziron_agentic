from c6 import *
class Tree:
    def __init__(self,g):
        self.g=g
        self.ids=set(g.ids)
        self.all=tuple(range(len(g.h)))
        self.dp=lru_cache(None)(self.solve)
    def groups(self,j,u,ix):
        parts=collections.defaultdict(list)
        for i in ix:parts[self.g.edge(i,j,u)].append(i)
        return {k:tuple(v) for k,v in parts.items()}
    def solve(self,j,u,ix,b):
        g=self.g
        if b==0 or j==len(g.E):
            y=g.bridges(u,j,len(g.E))
            return sum(g.dist(y,g.targets[i]) for i in ix),False
        skip=self.dp(j+1,g.edge(0,j,u)[0],ix,b)[0]
        if g.E[j]['id'] not in self.ids:return skip,False
        ask=sum(self.dp(j+1,v,subset,b-1)[0] for (v,a),subset in self.groups(j,u,ix).items())
        return min(skip,ask),ask<=skip
    def static(self,b):
        return min((self.g.costs(q),q) for k in range(b+1) for q in itertools.combinations(self.g.ids,k))
    def execute(self,b,oracle,plan=None,stop=True):
        # policy is frozen; only the requested write is returned
        g=self.g;u=0;ix=self.all;queries=[];outside=False
        for j,e in enumerate(g.E):
            if b and (self.dp(j,u,ix,b)[1] if plan is None else e['id'] in plan):
                queries.append(e['id']);b-=1
                y=oracle(g.states[u],e)
                parts=self.groups(j,u,ix)
                ix=next((p for (v,a),p in parts.items() if a==tuple(sorted(y))),())
                if not ix:
                    outside=True
                    if stop:b=0
                # OOD successor belongs to execution only. Do not plan from it.
                if outside:
                    state=apply(g.states[u],y)
                    for f in g.E[j+1:]:
                        if b and f['id'] in plan:
                            queries.append(f['id']);b-=1
                            state=apply(state,oracle(state,f))
                        else:state=apply(state,call(g.h[0],state,f))
                    return state,queries,outside
                old=g.states[u]
                u=next(v for (v,a) in parts if a==tuple(sorted(y)))
                assert g.states[u]==apply(old,y)
            else:u=g.edge(0,j,u)[0]
        return g.states[u],queries,outside
def run8(s,w,lib,r):
    m,_=synth(s,[w],lib)
    assert r['seed']==s
    g=Cube(w,[m[i] for i in r['arms']['guard']['keys']])
    policy=Tree(g)
    out=dict(seed=s,damage=r['damage'],pred=[],m={k:[] for k in ('adaptive','static-stop','static')})
    tic=time.perf_counter()
    for b in (1,2,3):
        risk=policy.dp(0,0,policy.all,b)[0]
        # static uses exact b like C6; additional <=b diagnostic
        fixed,plan=min((g.costs(q),q) for q in itertools.combinations(g.ids,b))
        atmost=policy.static(b)[0]
        assert risk<=atmost<=fixed
        out['pred'].append([v/len(g.h) for v in (risk,atmost,fixed)])
        for k in out['m']:
            true=I.M.rules(s)[0]
            state,q,ood=policy.execute(b,lambda x,e:call(true,x,e),None if k=='adaptive' else plan,k!='static')
            out['m'][k].append(report(len(q),state,w)|dict(ood=int(ood),q=q))
    out['seconds']=time.perf_counter()-tic
    return out
if __name__=='__main__':
    lib={s:traced(source(s)) for s in range(1300,1312)}
    for (s,w,_),r in zip(load(),rows('c6.jsonl'),strict=True):print(json.dumps(run8(s,w,lib,r)),flush=True)
