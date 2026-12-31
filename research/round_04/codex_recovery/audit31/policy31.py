"""Finite response policies. Inputs are public observations and an authorized read callback."""
from collections import Counter, defaultdict
from math import log, lcm
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'active30'))
import active

def fit(bank,history):
    # bank indexed by expression, contains total response vectors (last column = meter).
    return [sum(any((u is None or v[-1]==u) and agrees(v,rows) for v in entries)
                for rows,u in history) for entries in bank]

def agrees(v,rows):
    return all(abs(v[x]-y)<=e for x,y,e in rows)

def materialize(bank,counts,length,rows,narrow):
    for entries,h in zip(bank,counts):
        if narrow and h!=length:
            continue
        for v in entries:
            if agrees(v,rows):
                # v, assignment multiplicity, transferred mass, frequency score
                yield (v,1,int(h==length),1+h)

def compress(ws,r,qs):
    # Same endpoint and all authorized outputs, preserving each measure.
    acc={}
    for v,m,p,h in ws:
        key=(v[r],*(v[q] for q in qs))
        g=acc.setdefault(key,[v,0,0,0])
        g[1]+=m
        g[2]+=p
        g[3]+=h
    return list(acc.values())

def answers(y,e,k):
    return range(max(0,y-e),min(k,y+e)+1)

def select(ws,r,qs,err,k,rule):
    """Integer mass for bounded readings. All ties follow menu order."""
    best=None
    top=(0,0) if rule not in ('MI','EC2') else None
    for q in qs:
        cells={}
        e=err[q]
        scale=lcm(*range(1,min(2*e+1,k+1)+1))
        for v,m,p,h in ws:
            zs=answers(v[q],e,k) if e else (v[q],)
            mult=scale//len(zs)
            for z in zs:
                a=cells.setdefault(z,[0,0,0,0])
                a[0]|=1<<v[r]
                a[1]+=mult*m
                a[2]+=mult*p
                a[3]+=mult*h
        pure=[a for a in cells.values() if a[0].bit_count()==1]
        full=sum(a[1] for a in pure)
        if rule=='freq':
            s=(sum(a[3] for a in pure)/scale,0)
        elif rule=='Pfirst':
            s=(sum(a[2] for a in pure)/scale,full/scale)
        elif rule=='Rfirst':
            s=(full/scale,sum(a[2] for a in pure)/scale)
        elif rule in ('MI','EC2'):
            groups=defaultdict(Counter)
            for v,m,p,h in ws:
                zs=answers(v[q],e,k)
                for z in zs:
                    groups[z][v[r]]+=m/len(zs)
            residual=0
            for a in groups.values():
                n=sum(a.values())
                residual+=sum(y*log(n/y) for y in a.values()) if rule=='MI' else n*(n*n-sum(y*y for y in a.values()))
            s=(-residual,0)
        else:
            s=(full/scale,0)
        if top is None or s>top:
            top,best=s,q
    return best

def finite(ws,r,qs,err,k,budget,read,method):
    # Literal #0030 routines are used once per stage. Unit-cost eligibility was checked upstream.
    qs=list(qs)
    for _ in range(budget):
        if not qs or len({v[r] for v,*_ in ws})<=1:
            break
        if method in ('B','enum','MI','EC2'):
            assert all(m==1 for _,m,_,_ in ws)
            menu=[active.Query(x=q,error=err[q]) for q in qs]
            _,d=active.decide([(v[r],v) for v,*_ in ws],menu,read,method,k,None,ref=r)
            q,z=d['q'],d['answer']
        else:
            q=select(ws,r,qs,err,k,method)
            if q is not None:
                z=read(q)
        if q is None:
            break
        qs.remove(q)
        ws=[a for a in ws if abs(a[0][q]-z)<=err[q]]
    return singleton(v[r] for v,*_ in ws)

def singleton(values):
    ts=set(values)
    return next(iter(ts)) if len(ts)==1 else None

def envelope(rows,k):
    """Tight componentwise bounds for a nondecreasing vector, or None if infeasible."""
    lo=[0]*(k+1)
    hi=[k]*(k+1)
    for x,y,e in rows:
        lo[x]=max(lo[x],y-e)
        hi[x]=min(hi[x],y+e)
    for x in range(1,k+1):
        lo[x]=max(lo[x],lo[x-1])
        hi[k-x]=min(hi[k-x],hi[k-x+1])
    return None if any(a>b for a,b in zip(lo,hi)) else (lo,hi)

def counts_at(bounds,q,k):
    # Number of monotone completions per value, using prefix and suffix sums.
    lo,hi=bounds
    def ways(seq,step):
        prev=[1]*(k+1)
        for x in seq:
            running=0
            for y in range(k+1) if step>0 else range(k,-1,-1):
                running+=prev[y] if lo[x]<=y<=hi[x] else 0
                prev[y]=running
        return prev
    left=ways(range(q),1)
    right=ways(range(k,q,-1),-1)
    return {y:left[y]*right[y] for y in range(lo[q],hi[q]+1)}

def nearest(qs,r):
    left=[q for q in qs if q<r]
    right=[q for q in qs if q>r]
    return ([max(left)] if left else [])+([min(right)] if right else [])

def order(rows,ws,r,qs,err,k,budget,read,mode):
    """Transfer guides experiments only. No relation between the meter and response assumed."""
    qs=[q for q in qs if q<=k and q!=r]
    rows=list(rows)
    noisy=any(err[q] for q in qs)
    if not noisy and (mode!='all' or budget>1):
        qs=nearest(qs,r)
    for b in range(budget,0,-1):
        E=envelope(rows,k)
        if not E or E[0][r]==E[1][r] or not qs:
            break
        qs=[q for q in qs if (q<r and E[1][q]>E[0][r]) or (q>r and E[0][q]<E[1][r])]
        # With two exact sensors left, test if either order can ever decide.
        pair=not noisy and b>=2 and len(qs)==2
        if pair and E[1][qs[0]]<E[0][qs[1]]:
            break
        best=None
        top=(-1,-1)
        for q in qs:
            counts=counts_at(E,q,k)
            prior=Counter()
            if mode=='guided':
                for v,_,p,_ in ws:
                    prior[v[q]]+=p
            def done(z):
                if q<r:
                    return z-err[q]>=E[1][r] or (pair and max(z,E[0][r])<E[0][qs[1]])
                return z+err[q]<=E[0][r] or (pair and min(z,E[1][r])>E[1][qs[0]])
            # Rank immediate certification, or early stopping if the pair is available.
            gain={y:sum(map(done,answers(y,err[q],k)))/len(answers(y,err[q],k)) for y in counts}
            ref=sum(n*gain[y] for y,n in counts.items())
            if not pair and not ref:
                continue
            score=(sum(n*gain[y] for y,n in prior.items()),ref) if mode!='fixed' else (0,0)
            if score>top:
                best,top=q,score
        if best is None:
            break
        z=read(best)
        rows.append((best,z,err[best]))
        qs.remove(best)
        ws=[w for w in ws if abs(w[0][best]-z)<=err[best]]
    E=envelope(rows,k)
    return E[0][r] if E and E[0][r]==E[1][r] else None
