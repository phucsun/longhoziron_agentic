"""Independent exhaustive search controls. Same weights, first maximum, no charge for abstaining."""
from collections import Counter,defaultdict
from functools import lru_cache
from policy31 import active,singleton

def one_step(ws,r,qs,err,k,b,read):
    """Exact purity scan. Stop scoring as soon as a universal separator is found."""
    from policy31 import select
    qs=list(qs)
    for _ in range(b):
        if not ws or all(w[0][r]==ws[0][0][r] for w in ws):
            break
        if any(err[q] for q in qs):
            q=select(ws,r,qs,err,k,'fast')
        else:
            q=None
            best=0
            for x in qs:
                labels=[-1]*(k+1)
                masses=[0]*(k+1)
                for v,m,_,_ in ws:
                    z=v[x]
                    masses[z]+=m
                    if labels[z]==-1:
                        labels[z]=v[r]
                    elif labels[z]!=v[r]:
                        labels[z]=-2
                if -2 not in labels:
                    q=x
                    break
                gain=sum(n for t,n in zip(labels,masses) if t>=0)
                if gain>best:
                    q,best=x,gain
        if q is None:
            break
        z=read(q)
        qs.remove(q)
        ws=[w for w in ws if abs(w[0][q]-z)<=err[q]]
    return singleton(w[0][r] for w in ws)

def tree(ws,r,qs,b,read,engine):
    belief=Counter()
    for v,m,_,_ in ws:
        belief[((v[r],),tuple(v[q] for q in qs))]+=m
    if engine=='depthDRD':
        plan,_,_=active.drd(belief,(-1,),lambda j:read(qs[j]),budget=b,cap=1)
        return plan[0] if plan else None
    ts,ys=[],[]
    for (t,),y in belief:
        ts.append(t)
        ys.append(y)
    counts=list(belief.values())
    @lru_cache(None)
    def best(ids,d):
        n=sum(counts[j] for j in ids)
        if len({ts[j] for j in ids})==1:
            return n,0,None
        opt=(0,0,None)
        if d:
            for i in range(len(qs)):
                buckets=defaultdict(list)
                for j in ids:
                    buckets[ys[j][i]].append(j)
                if len(buckets)<2:
                    continue
                vals=[best(tuple(block),d-1) for block in buckets.values()]
                score=(sum(m for m,_c,_ in vals),sum(c for _m,c,_ in vals)-n)
                if score>opt[:2]:
                    opt=(*score,i)
                if score==(n,-n):
                    break
        return opt
    ids=tuple(range(len(ts)))
    for d in range(b,0,-1):
        i=best(ids,d)[2]
        if i is None:
            break
        z=read(qs[i])
        ids=tuple(j for j in ids if ys[j][i]==z)
    best.cache_clear()
    return singleton(ts[j] for j in ids)
