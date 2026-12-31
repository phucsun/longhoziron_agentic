"""Independent two-level policy search via intersections of explicit action regions."""
from bench import *
from decision import answer
def regions(root,v,u,Q,read,w):
    H,T,*_=build(root,v,u,Q)
    M=(1<<len(H))-1
    regions=Counter();answers=[Counter() for q in Q]
    for i,h in enumerate(H):
        a=tuple((j,x) for j,x in enumerate(T[i]) if v[j]!=x)
        if len(a)<=w:regions[a]|=1<<i
        for j,q in enumerate(Q):answers[j][answer(h,q)]|=1<<i
    def membership(mask):
        return next((a for a,S in regions.items() if mask & S==mask),None)
    def splits(mask,j):return [mask&r for r in answers[j].values() if mask&r]
    @lru_cache(None)
    def last(mask):
        n=mask.bit_count()
        if membership(mask):return (n,0,None)
        best=(0,0,None)
        for j in range(len(Q)):
            ok=sum(k.bit_count() for k in splits(mask,j) if membership(k))
            if ok>best[0]:best=ok,n,j
        return best
    full=membership(M)
    if full:return full,[]
    best=0,0,None
    for j in range(len(Q)):
        subs=[last(k) for k in splits(M,j)]
        key=sum(a for a,b,c in subs),-len(H)-sum(b for a,b,c in subs)
        if key>best[:2]:best=(*key,j)
    j=best[2];a=[]
    if j is not None:
        a.append(j);M&=answers[j][read(j)]
        j=last(M)[2]
        if j is not None:a.append(j);M&=answers[j][read(j)]
    return membership(M),a
if __name__=='__main__':
 D=list(map(json.loads,open('trials.jsonl')))
 for w in (1,2,3):
    cnt=Counter()
    for row in D:
        root,v,u,Q,read,h,t=generate(row['i'])
        p,a=regions(root,v,u,Q,read,w)
        if p:assert score(dict(p),v,h,u,t)[:2]==[0,0]
        c=row['out'][f'robust{w}2']
        cnt['reads']+=len(a);cnt['writes']+=len(p or ())
        cnt['success']+=bool(p);cnt[('win' if p else 'loss') if bool(p)!=c[0] else 'tie']+=1
    print(w,cnt)
