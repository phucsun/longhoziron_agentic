from c6 import *
def suffix(g,u,start,ids,b):
    # One stable surrogate per prospective suffix, anchor shared by target and hybrid.
    targets=[]
    for i in range(len(g.h)):
        x=u
        for j in range(start,len(g.E)):x=g.edge(i,j,x)[0]
        targets.append(x)
    def cost(q):
        total=0
        for i,t in enumerate(targets):
            x=u;lo=start
            for j in q:
                x=g.edge(i,j,g.bridges(x,lo,j))[0]
                lo=j+1
            total+=g.dist(g.bridges(x,lo,len(g.E)),t)
        return total
    return min((cost(q),q) for q in itertools.combinations(ids,b))
def execute(g,b,reply):
    ids=[g.labels[i] for i in g.ids];u=start=0;asked=[]
    while b:
        _,q=suffix(g,u,start,ids,b)
        j=q[0]
        u=g.bridges(u,start,j)
        e=g.E[j]
        state=apply(g.states[u],reply(g.states[u],e))
        key=json.dumps(state)
        if key not in g.idx:
            g.idx[key]=len(g.states);g.states.append(state)
        u=g.idx[key]
        start=j+1;ids=[i for i in ids if i>j];b-=1
        asked.append(e['id'])
    return g.states[g.bridges(u,start,len(g.E))],asked
def run9(s,w,lib,r):
    m,_=synth(s,[w],lib)
    assert r['seed']==s
    g=Cube(w,[m[i] for i in r['arms']['guard']['keys']])
    tic=time.perf_counter()
    out=[]
    true=I.M.rules(s)[0]
    for b in (1,2,3):
        y,q=execute(g,b,lambda x,e:call(true,x,e))
        out.append(report(len(q),y,w)|dict(q=q))
    return dict(seed=s,damage=r['damage'],seconds=time.perf_counter()-tic,m=out)
if __name__=='__main__':
    lib={s:traced(source(s)) for s in range(1300,1312)}
    for (s,w,_),r in zip(load(),rows('c6.jsonl'),strict=True):print(json.dumps(run9(s,w,lib,r)),flush=True)
