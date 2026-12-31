import sys,random,json,time,resource
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'representation13'))
from learn import *
class Sparse(dict):
    def __missing__(self,k):return k

def signature(log):
    # All minimum-cardinality deterministic keys, with an independent class for each hole.
    for k in range(len(log[0][0])+1):
        choices=[]
        for s in combinations(range(len(log[0][0])),k):
            t={}
            if all(t.setdefault(key(s,x),y)==y for x,y in log):
                choices.append((s,Sparse(t)))
        if choices:return choices

def belief(groups,D,start,extra,Q):
    total=Counter()
    for group in groups:
        spaces=[lookup(pool,z) for pool,z in zip(group,D)]
        if all(spaces):total.update(compile_belief(spaces,start,extra,Q))
    return total

def arms(hist):
    latest=[infer([w]) for w in hist[-1]]
    linked=[[signature(w) for w in epoch] for epoch in hist]
    independent=[sum(items,[]) for items in zip(*linked)]
    return dict(scope=[[[ (s,None) for s in sorted({s for s,t in pool})] for pool in independent]],
                first=[[z[:1] for z in latest]],v13=[latest],
                pooled=[[infer(list(ws)) for ws in zip(*hist)]],
                joint=linked,independent=[independent])

def bind(linked,labels):
    # No release name, no ordering between observed labels.
    blocks=list(dict.fromkeys(labels))
    return [[linked[choice[blocks.index(k)]][j] for j,k in enumerate(labels)]
            for choice in product(range(len(linked)),repeat=len(blocks))]

def decide(B,live,read,b,cap):
    p,qs,_=drd(B,live,read,budget=b,cap=cap)
    return p,qs

def build(seed):
    g=random.Random(seed)
    def epoch():
        out=[]
        for j in range(3):
            axes=tuple(sorted(g.sample(range(5+j),2)))
            while True:
                v=list(range(3))*3
                g.shuffle(v)
                if seed<15000:v=[(x+2*y)%3 for x,y in product(range(3),repeat=2)]
                t=dict(zip(product(range(3),repeat=2),v))
                if seed<15000 or (all(len({k[i] for k in t if t[k]==0})>1 for i in (0,1)) and not any(all((a*x+b*y+c)%3==t[x,y] for x,y in t) for a,b,c in product(range(3),repeat=3))):break
            out.append((axes,t))
        return out
    lib=[epoch() for _ in range(3)]
    def log(j,m):
        xs=[tuple(g.choices(range(3),k=5+j)) for _ in range(100)]
        return [(x,token(m,x)) for x in xs]
    return lib,[[log(j,m) for j,m in enumerate(version)] for version in lib[:2]]

def episode(lib,seed,mode):
    g=random.Random(seed)
    spec=dict(latest=lib[1],recur=lib[0],mixed=[lib[0][0],lib[1][1],lib[0][2]],novel=lib[2],hidden=lib[1])[mode]
    pre,wrong=g.sample(range(3),2)
    vec=lambda n:tuple(g.choices(range(3),k=n))
    extra=vec(4)
    theta=[vec(3) for m in spec]
    def f(j,x):return theta[j][token(spec[j],x)]
    D=[];Q=[];Y=[];live=[]
    for j,n in enumerate((2,1,2)):
        row=(wrong,*live,*extra)
        live.append(f(j,row))
        D.append([(x,f(j,x)) for x in [row,vec(j+5),vec(j+5)]])
        q=[vec(j+5) for _ in range(n)]
        Q.append(q);Y.extend(f(j,x) for x in q)
    target=[]
    for j,(s,t) in enumerate(spec):
        row=(pre,*target,*extra)
        target.append(theta[j][t[tuple(row[i] for i in s)]])
    if mode=='hidden':target[-1]=(target[-1]+1)%3
    return (D,pre,extra,Q),tuple(live),Y,tuple(target)

def run(seed,modes):
    lib,hist=build(seed)
    t=time.perf_counter()
    options=arms(hist)
    fit=time.perf_counter()-t
    for mode in modes:
      for k in range(4):
        args,l,Y,T=episode(lib,seed*10+k,mode)
        labels=(0,1,0) if mode=='mixed' else (0,0,0)
        for a,G in (options|{'block':bind(options['joint'],labels)}).items():
            start=time.perf_counter()
            B=belief(G,*args)
            comp=time.perf_counter()-start
            for b,c in [(2,3),(0,3),(2,1)]:
                start=time.perf_counter()
                p,q=decide(B,l,Y.__getitem__,b,c)
                dt=time.perf_counter()-start
                assert len(q)<=b and len(p or {})<=c
                print(json.dumps([seed,k,mode,a,b,c,l,T,p,q,fit,comp,dt,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss]))
        print(json.dumps([seed,k,mode,'oracle',2,3,l,T,{j:x for j,x in enumerate(T) if x!=l[j]},[],0,0,0,0]))
if __name__=='__main__':
 for i in (range(14000,14010) if sys.argv[1]=='dev' else range(15000,15060)):
    run(i,['latest','recur','mixed','novel','hidden'])
