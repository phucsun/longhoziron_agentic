from collections import Counter
from itertools import product
from graph import pairs
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'robust25'))
from policy import simple
from compact import compact

def constraints(hist,p,b,x):
    # Each row contains opaque revision keys, input, measured demand,
    # recommendation and an upper bound on additive hidden variation.
    ref=(p,1)
    cur=(p,x)
    bounds=[(b0,(p0,z),raw-u-e,raw-u) for p0,b0,z,u,raw,e in hist]
    for v in {ref,cur,b}|{w for edge in bounds for w in edge[:2]}:
        bounds.append((None,v,0,4) if isinstance(v,tuple) else (None,v,-2,0))
    return bounds,b,ref,cur

def trajectory(v,h):
    return tuple(min(5,v+t%3) for t in range(h))

def action(v,h):
    ys=trajectory(v,h)
    return ys[-1],sum(ys)

def prior(history):
    return Counter((z,raw-u) for _,_,z,u,raw,_ in history)

def solve(method,obs,read,budget=2):
    p,b,x,ys,hist,sensors=obs
    h=len(ys)
    if method=='owner':
        return ys[-1],sum(ys)
    if method=='direct':
        return action(max(0,ys[0]-x+1),h)
    old=method in ('cold','uniform','freq','learned','guard','all','hard')
    rows=[] if old else hist
    if method=='exact':
        rows=[row for row in hist if not row[-1]]
    if method=='key':
        rows=[row for row in hist if tuple(row[:2])==(p,b)]
    counts=prior(hist)
    if method=='lookup':
        prev=[raw-u for _,_,z,u,raw,e in hist if z==1]
        if not prev or 0 not in sensors or not budget:
            return None
        return action(prev[-1]+read(0),h)
    if method=='path':
        options=paths(rows,p,b,x)
    else:
        options=list(pairs(*constraints(rows,p,b,x)))
    if method=='hard':
        options=sorted(options,key=lambda a:-(counts[1,a[0]]+counts[x,a[1]]))[:1]
    worlds=[(action(r+u,h),(u,f+u),(r,f)) for r,f in options for u in range(4)
            if trajectory(f+u,h)==ys]
    weights={w:(1+counts[1,w[2][0]])*(1+counts[x,w[2][1]]) for w in worlds}
    if method in ('uniform','newuniform','cold'):
        weights=dict.fromkeys(worlds,1)
    if method in ('all','key','hard','newall','prob'):
        for q in sensors[:budget]:
            z=read(q)
            worlds=[w for w in worlds if w[1][q]==z]
        targets=Counter()
        for w in worlds:
            targets[w[0]]+=weights[w]
        if method=='prob':
            if not targets:return None,0
            t,n=targets.most_common(1)[0]
            return t,n/sum(targets.values())
        return next(iter(targets)) if len(targets)==1 else None
    if method=='cold':
        for q in sensors[:budget]:
            if len({w[0] for w in worlds})<=1:break
            z=read(q)
            worlds=[w for w in worlds if w[1][q]==z]
        ts={w[0] for w in worlds}
        return next(iter(ts)) if len(ts)==1 else None
    rule=compact if method in ('guard','ours') else simple
    return rule(worlds,weights,budget,sensors,read)

methods='owner direct cold hard lookup uniform freq learned guard all key path exact newuniform newfreq newall ours'.split()

def paths(rows,p,b,x):
    # Simple propagation of measured differences along equality paths.
    edges={}
    for a,c,z,d,y,e in rows:
        if e:continue
        edges.setdefault(c,[]).append(((a,z),y-d))
        edges.setdefault((a,z),[]).append((c,d-y))
    tests=[]
    for src in (b,(p,1)):
        offsets={src:0}
        todo=[src]
        while todo:
            v=todo.pop()
            for j,k in edges.get(v,[]):
                if j in offsets:
                    if offsets[j]!=offsets[v]+k:return []
                else:
                    offsets[j]=offsets[v]+k
                    todo.append(j)
        tests.extend((src,node,offsets[node]) for node in (b,(p,1),(p,x)) if node in offsets)
    result=[]
    for r,f in product(range(7),repeat=2):
        vals={b:0,(p,1):r,(p,x):f}
        if abs(r-f)<=4 and all(vals[j]-vals[i]==k for i,j,k in tests):
            result.append((r,f))
    return result
