"""A small fixed panel of intervention tests, independent of induction and selection."""
import random
K=6
GROUPS='unseen_parameters new_combinations new_structure drift partial noisy interaction outside'.split()

def response(kind,x,a,u):
    if kind=='sum':y=a*x+u
    elif kind=='peak':y=max(a*x,u)
    elif kind=='reverse':y=x*u+a
    elif kind=='interaction':y=a*x+min(x,u)
    elif kind=='outside':y=u+a*(x>=2)
    else:raise ValueError(kind)
    return min(K,y)

def fixtures(seed):
    rng=random.Random(seed)
    for j in range(12):
        base='sum' if j%2==0 else 'peak'
        # Pair (1,1),(2,3) for earlier invocations. All windows are separate.
        history=[([(x,response(base,x,a,u),0) for x in (0,1,2,4)],u)
                 for a,u in ((1,1),(2,3))]
        for g in GROUPS:
            kind=base
            a,u=rng.choice([(1,3),(2,1)])
            if g=='unseen_parameters':a,u=rng.choice((3,4)),rng.choice((0,2,4,5))
            if g=='new_structure':kind='reverse'
            if g=='drift':kind='peak' if base=='sum' else 'sum'
            if g=='interaction':kind='interaction'
            if g=='outside':kind='outside'
            r=rng.choice([1,2,3,4])
            seq=rng.sample([x for x in range(K+1) if x!=r],1+j%2)
            noise=int(g=='noisy')
            def measure(x):
                exact=response(kind,x,a,u)
                return min(K,max(0,exact+rng.randint(-noise,noise)))
            rows=[(x,measure(x),noise) for x in seq]
            probes={x:measure(x) for x in range(K+1)}
            probes[K+1]=u
            allowed=sorted(set(range(K+2))-set(seq)-{r})
            if g=='partial':allowed=[x for x in allowed if x<=K and x%2==0]
            # Explicit new interpreter identity for a new structure. Drift is unannounced.
            h=[] if g=='new_structure' else history
            yield dict(group=g,block=j,kind=kind,a=a,u=u,history=h,r=r,rows=rows,
                       allowed=allowed,answers=probes,seed=rng.getrandbits(64),error=noise)

def oracle_rows(case):
    # Structure only, no actual nuisance parameters.
    for a in range(K+1):
        for u in range(K+1):
            v=tuple(response(case['kind'],x,a,u) for x in range(K+1))
            if all(abs(v[x]-y)<=e for x,y,e in case['rows']):
                yield None,a,u,v
