# Exact check of the identity and of splitting efficiency on a synthetic agent chain with KNOWN value function.
# State = hidden "damage level" d in {0..D}; few decisive steps change d; success prob is a function of final d.
import numpy as np
rng=np.random.default_rng(3)
def make(T=30,D=4,decisive=4,sharp=.35,back=.05):
    P=np.zeros((T,D+1,D+1)); dec=set(rng.choice(T,decisive,replace=False))
    for t in range(T):
        up=sharp if t in dec else .004
        for d in range(D+1):
            u=up if d<D else 0; b=back if d>0 else 0; P[t,d]=0; P[t,d,min(d+1,D)]+=u; P[t,d,max(d-1,0)]+=b; P[t,d,d]+=1-u-b
    return P
def values(P,g):
    T=len(P); V=[None]*(T+1); V[T]=g
    for t in range(T-1,-1,-1): V[t]=P[t]@V[t+1]
    return V
def occ(P):
    m=np.zeros(P.shape[1]); m[0]=1; O=[m]
    for t in range(len(P)): m=m@P[t]; O.append(m)
    return O
step=lambda P,t,d:(rng.random(len(d))[:,None]>P[t][d].cumsum(1)).sum(1)
def mc(P,g,n):
    d=np.zeros(n,int)
    for t in range(len(P)): d=step(P,t,d)
    return (rng.random(n)<g[d]).mean()
def split(P,g,V,O,n,R,noisy=0):
    # unbiased expected-value-free splitting: resample with weights ~ importance score^0.5 at chosen times (SMC with unbiased weights)
    T=len(P); inc=np.array([(O[t]*((P[t]*(V[t+1][None]-V[t][:,None])**2).sum(1))).sum() for t in range(T)])
    pts=set(np.sort(np.argsort(-inc)[:R])+1); d=np.zeros(n,int); w=np.ones(n)
    for t in range(T):
        d=step(P,t,d)
        if t+1 in pts:
            f=1-V[t+1][d] if TARGET=='fail' else V[t+1][d]
            f=np.clip(f,1e-6,1)*np.exp(rng.normal(0,noisy,P.shape[1])[d]); q=w*f; Z=q.sum(); idx=(np.searchsorted(np.cumsum(q)/Z,(np.arange(n)+rng.random())/n)).clip(0,n-1)
            d=d[idx]; w=(Z/n)/f[idx]
    y=(rng.random(n)<(1-g[d] if TARGET=='fail' else g[d])); return (w*y).mean()

def split2(P,g,V,O,n,mode,noisy=0,R=5):
    T=len(P); inc=np.array([(O[t]*((P[t]*(V[t+1][None]-V[t][:,None])**2).sum(1))).sum() for t in range(T)])
    pts=set(np.sort(np.argsort(-inc)[:R])+1) if mode=='top' else set(np.linspace(1,T-1,R).astype(int)) if mode=='uniform' else set(np.sort(np.argsort(inc)[:R])+1)
    d=np.zeros(n,int); w=np.ones(n); fp=np.exp(rng.normal(0,noisy,(T+1,P.shape[1])))
    for t in range(T):
        d=step(P,t,d)
        if t+1 in pts:
            v=1-V[t+1][d] if TARGET=='fail' else V[t+1][d]
            f=(v+.02*tgt+1e-9)**.7*fp[t+1][d]; q=w*f; idx=(np.searchsorted(np.cumsum(q)/q.sum(),(np.arange(n)+rng.random())/n)).clip(0,n-1); w=(q.sum()/n)/f[idx]; d=d[idx]
    return (w*(rng.random(n)<(1-g[d] if TARGET=='fail' else g[d]))).mean()
for name,TARGET,g,kw in(('rare failure, outcome committed gradually','fail',np.array([1,1,1,1,0.]),dict(sharp=.25,back=.03,decisive=8)),('rare success, gradual','succ',np.array([0,0,0,0,1.]),dict(sharp=.25,back=.03,decisive=8)),('mid p, gradual','succ',np.array([1,1,0,0,0.]),dict(sharp=.4,back=.02))):
    P=make(**kw); V=values(P,g); O=occ(P); p=V[0][0]; tgt=1-p if TARGET=='fail' else p
    print(f'{name}: target {tgt:.6f}')
    for noisy in(0,.7,1.5):
        r=[]
        for mode in('top','uniform','bottom'):
            e=np.array([split2(P,g,V,O,200,mode,noisy) for _ in range(3000)]); r.append(f'{mode}: bias {e.mean()/tgt-1:+.2f}, VR {tgt*(1-tgt)/200/e.var():.1f}x')
        print('   noise',noisy,' | '.join(r))
