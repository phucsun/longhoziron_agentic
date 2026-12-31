import sys,random,json,time
from pathlib import Path
from collections import Counter
from functools import lru_cache
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'validation16/replay/codex_recovery/c16_decision'))
from decision import build,end
from acquire import evalfn
from robust import choose
from math import log
def generate(i):
    g=random.Random(i)
    root,wrong=g.sample(range(1,5),2)
    u=[g.randint(1,4) for _ in range(g.randint(1,2))]
    h=tuple((g.randrange(8),g.choice([1,2,99])) for _ in u)
    g=random.Random(i+123456)
    Q=[(j,*g.sample(range(1,5),2),g.randint(1,4),g.randint(1,2)) for j in range(len(u)) for _ in range(6//len(u))]
    g.shuffle(Q)
    v=[wrong];truth=[root]
    for j,(k,d) in enumerate(h):
        v.append(evalfn(k,v[-1],u[j]));truth.append(evalfn(k,truth[-1],u[j]))
    def read(q):
        j,x,z,b,t=Q[q];k,d=h[j]
        return evalfn(k,x if t<d else z,b)
    return root,v,u,Q,read,h,truth

def model(root,v,u,Q,w):
    H,T,N,_,parts,_=build(root,v,u,Q)
    initial=tuple(range(len(H)))
    # For each world, the all-stalled scenario forces a unique minimal patch.
    A=[tuple((j,x) for j,x in enumerate(t) if x!=v[j]) for t in T]
    R=[a if len(a)<=w else None for a in A]
    @lru_cache(None)
    def cert(I):
        a=R[I[0]]
        return a if a and all(R[i]==a for i in I) else None
    @lru_cache(None)
    def options(I):
        return {q:list(parts(I,q).values()) for q in range(len(Q)) if len(parts(I,q))>1}
    @lru_cache(None)
    def possible(I,b):
        if cert(I):return True
        if not b or all(R[i] is None for i in I):return False
        return any(possible(J,b-1) for G in options(I).values() for J in G)
    @lru_cache(None)
    def dp(I,b):
        if cert(I):return len(I),None
        best=(0,None)
        if b:
            for q,G in options(I).items():
                value=sum(dp(J,b-1)[0] for J in G)
                if value>best[0]:best=value,q
        return best
    def choice(I,b,m):
        if not b or cert(I):return None
        if m=='robust':return dp(I,b)[1]
        if m!='ecNatural' and not possible(I,b):return None
        def cost(q):
            G=options(I)[q]
            if m=='entropy':return sum(len(J)*log(len(J)) for J in G)
            if m=='greedy':return -sum(len(J) for J in G if cert(J))
            C=R if m=='drd' else A
            return sum(len(J)*(len(J)**2-sum(n*n for n in Counter(C[i] for i in J).values())) for J in G)
        return min(options(I),key=cost,default=None)
    def policy(m,b,read):
        I=initial;queries=[]
        while b:
            q=choice(I,b,m)
            if q is None:break
            queries.append(q);I=parts(I,q)[read(q)];b-=1
        exact=cert(I)
        # Optimize a partial action under the same cost cap. No changes to
        # ambiguous cells; each unanimous mismatch yields a unit loss decrease.
        p={}
        for j in range(len(v)):
            vals={T[i][j] for i in I}
            if len(vals)==1 and v[j] not in vals and len(p)<w:p[j]=next(iter(vals))
        if exact:assert p==dict(exact)
        return queries,p,bool(exact)
    return policy
def score(p,v,h,u,t):
    y=[p.get(i,x) for i,x in enumerate(v)]
    loss=lambda:sum(a!=b for a,b in zip(y,t))
    mid=loss();writes=len(p)
    for j,(k,d) in enumerate(h):
        if d<=2:
            z=evalfn(k,y[j],u[j]);writes+=z!=y[j+1];y[j+1]=z
    return [mid,loss(),writes]
def row(i):
    root,v,u,Q,read,h,t=generate(i)
    out={}
    for w in (1,2,3):
        policy=model(root,v,u,Q,w)
        for b in range(3):
            for m in ('robust','ec','drd','entropy','greedy','ecNatural'):
                a,p,c=policy(m,b,read)
                assert len(p)<=w and len(set(a))==len(a)<=b
                part=score(p,v,h,u,t);strict=score(p if c else {},v,h,u,t)
                assert not c or strict[:2]==[0,0]
                if m=='robust' and w==3:
                    P,C,A=choose(root,v,u,Q,b,read)
                    assert (a,p,c)==(A,P,C)
                z=[int(c),len(a),len(p),*part,*strict]
                if w==3 and m=='drd':assert z==out[f'ec{w}{b}']
                out[f'{m}{w}{b}']=z
    return dict(i=i,h=h,base=score({0:root},v,h,u,t),v=v,t=t,out=out)
if __name__=='__main__':
 for i in range(980000,980960):print(json.dumps(row(i)))
