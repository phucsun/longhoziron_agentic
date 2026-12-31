from c5 import *
from mutate import QD
def traced(src):
    h=model(QD.do(src))
    seen=set()
    def probe(i,v):
        seen.add((i,int(bool(v))))
        return v
    def extrem(i,n,*a):
        v=(min if n=='min' else max)(a)
        seen.add((i,1000+a.index(v)))
        return v
    h.update(_p=probe,_m=extrem)
    def invoke(s,e):
        seen.clear()
        v=call(h,s,e)
        return tuple(sorted(v)),frozenset(seen)
    return invoke

def atoms(a,b):return frozenset((n,*k) for n,t in enumerate([a,b]) for k in t)
def guard(target,forbidden):
    # Literal sets that distinguish the target execution from every conflict.
    if not forbidden:return ()
    if target in forbidden:return None
    literals=sorted(set().union(target,*forbidden))
    diff=[(x,x in target,{i for i,t in enumerate(forbidden) if (x in t)!=(x in target)}) for x in literals]
    for x,b,d in diff:
        if len(d)==len(forbidden):return ((x,b),)
    for j,(x,b,d) in enumerate(diff):
        for y,c,e in diff[j+1:]:
            if len(d|e)==len(forbidden):return ((x,b),(y,c))
    return None

def switch(h0,a,b,cond,w):
    def f(s,e):
        u,t=a(s,e)
        v,p=b(s,e)
        keys=atoms(t,p)
        return v if all((x in keys)==bit for x,bit in cond) else u
    return dict(h0,**{w:f})

def synth(s,logs,lib,conditional=True):
    w=logs[0];h=model(source(s));base=Cube(w,[h])
    a=lib[s]
    cases={k:[] for k in names}
    pivots={k:[] for k in names}
    for z in logs:
        for x,e,y in obs(z):
            u,t=a(x,e)
            assert list(u)==y
            cases[e['writer']].append((x,e,y,t))
    for q,xid in base.pre.items():
        e=base.E[base.labels[q]];x=base.states[xid];u,t=a(x,e)
        pivots[e['writer']].append((x,e,u,t))
    out=[h];meta=[None]
    for d,b in lib.items():
        if d==s:continue
        for k in names:
            bad=set()
            for x,e,y,t in cases[k]:
                y1,p=b(x,e)
                if list(y1)!=y:bad.add(atoms(t,p))
            if bad and not conditional:continue
            seen=set()
            for x,e,y,t in pivots[k]:
                y1,p=b(x,e)
                if y1==y:continue
                cond=guard(atoms(t,p),sorted(bad,key=lambda v:sorted(v)))
                if cond is None or cond in seen:continue
                seen.add(cond)
                alt=switch(h,a,b,cond,k)
                for z in logs:assert check(alt,z['s0'],z['E'])==z['st']
                out.append(alt);meta.append((k,d,cond))
    return out,meta

def reduce(w,models):
    g=Cube(w,models)
    seen=set();ix=[]
    for i,t in enumerate(g.targets):
        sig=t,tuple(g.edge(i,g.labels[q],u)[1] for q,u in g.pre.items())
        if sig not in seen:ix.append(i);seen.add(sig)
    return ix

def confidence(g,w):
    states=[g.states[t] for t in g.targets]
    cur,ref,truth=map(flat,(w['st'],states[0],w['rt']))
    votes=[flat(x) for x in states]
    return [(ref.get(k)!=truth.get(k),sum(x.get(k)==ref.get(k) for x in votes)/len(votes)) for k in sorted(cur.keys()|ref.keys()) if cur.get(k)!=ref.get(k)]
def medoid(g):
    return min(g.targets,key=lambda u:sum(g.dist(u,v) for v in g.targets))
def run6(s,w,arms,lib):
    r=dict(seed=s,damage=loss(w['st'],w['rt']),arms={})
    tic=time.perf_counter()
    models,meta=synth(s,[w],lib)
    built=time.perf_counter()-tic
    cache={}
    for name in ['plain','guard']:
        tic=time.perf_counter()
        ix=[i for i,z in enumerate(meta) if not z or not z[2] or name=='guard']
        keys=[ix[i] for i in reduce(w,[models[i] for i in ix])]
        g=Cube(w,[models[i] for i in keys])
        p=choose(g,s)
        cache[name]=g
        r['arms'][name]=dict(keys=keys,plans=p,raw=len(ix),worlds=len(keys),targets=len(set(g.targets)),effects={q:g.effect(q) for q in g.ids},seconds=time.perf_counter()-tic,build= built)
    lab=Cube(w,[models[0],I.M.rules(s)[0]])
    assert lab.states[lab.targets[1]]==w['rt']
    for n,a in r['arms'].items():
        g=cache[n]
        a['metrics']=audit(lab,w,a['plans'])
        a['risk']=confidence(g,w)
        a['mbr']=report(0,g.states[medoid(g)],w)
    r['meta']=meta
    r['consistent']=[]
    for j in range(2):
        more=world(s,30000+j)
        def matches(h):return all(sorted(call(h,x,e))==y for x,e,y in obs(more))
        models=[h for h in models if matches(h)]
        r['consistent'].append(len(models))
    return r
if __name__=='__main__':
    lib={s:traced(source(s)) for s in range(1300,1312)}
    for args in load():print(json.dumps(run6(*args,lib)),flush=True)
