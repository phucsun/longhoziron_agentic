from random import Random
from itertools import product
def create(seed,ntrain=12,regime='normal'):
    g=Random(seed);V=range(3)
    def trit():return g.randrange(3)
    def vector(n):return tuple(trit() for _ in range(n))
    def partition():
        labels=list(V)*3;g.shuffle(labels)
        return dict(zip(product(V,repeat=2),labels))
    def writer(j):
        # Possible inputs: entering value, earlier outputs, three external fields and a lag.
        width=5+j
        axes=sorted(g.sample(range(width),2))
        return tuple(axes),partition()
    specs=[writer(j) for j in range(3)]
    def render(s,params,row):
        axes,d=s
        return params[d[tuple(row[i] for i in axes)]]
    def log(j,s,p,n):
        X=[vector(5+j) for _ in range(n)]
        return [(x,render(s,p,x)) for x in X]
    train=[[log(j,s,vector(3),14) for _ in range(16)] for j,s in enumerate(specs)]
    after=list(specs)
    drift=partition()
    if regime=='drift':after[2]=(specs[2][0],drift)
    params=[vector(3) for _ in specs]
    orig,wrong=g.sample(V,2);extra=vector(4)
    def roll(start):
        path=[];obs=[]
        for j,s in enumerate(after):
            row=(start,*path,*extra)
            val=render(s,params[j],row)
            obs.append((row,val));path.append(val)
        return tuple(path),obs
    live,obs=roll(wrong)
    t,_=roll(orig)
    if regime=='hidden':t=(*t[:2],(t[2]+1)%3)
    # A local archive of complete training transitions plus five gated outputs.
    local=[log(j,s,params[j],6) for j,s in enumerate(after)]
    D=[[obs[j],*local[j]] for j in range(3)]
    Q=[[vector(5+j) for _ in range(n)] for j,n in enumerate([2,1,2])]
    Y=[render(s,params[j],x) for j,s in enumerate(after) for x in Q[j]]
    return [z[:ntrain] for z in train],D,orig,extra,Q,live,Y,t,after
