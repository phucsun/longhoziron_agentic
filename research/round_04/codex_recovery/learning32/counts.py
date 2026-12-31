from evaluate import *
from itertools import product
X,G=prepare()
Y=np.array([target(i) for i in range(120)])
I=np.array([w[-1][1] for w in X])
def matrix(f,m):return np.array([r[m] for r in load(f,'all')])
unit=matrix('r5','unit')
assert np.allclose(unit,matrix('r4','fixed'))
def score(m,A):
    s=A.max(1)
    d=np.argmax(np.where(A==s[:,None],unit,-1),1) if m in ['robust','alias','hull'] else A.argmax(1)
    ok=d==Y
    def counts(w):return '/'.join('%g'%round(float(x),3) for x in [sum(w),w.astype(float)@(~ok),w.astype(float)@((~ok)&(I==Y))])
    def top(k):
        x=sorted(s,reverse=True)[k-1]
        return (s>x)+(s==x)*((k-sum(s>x))/sum(s==x))
    g=np.array([ok[[i for i in G if G[i]==j]].mean() for j in range(3)])
    print(m,*[counts(s>=t-1e-12) for t in (0,.5,.75,.9,.95,1)],counts(top(53)),counts(top(90)),g.round(3))
    return ok
out={}
for f,keys in [('r1','cnp delta nearest Bmap affine'),('r2','hideXD'),('r3valid','unique EM'),('r4','masked bend fixed'),('r5','hull alias robust')]:
    for m in keys.split():out[m]=score(m,matrix(f,m))
for m in ('masked','bend','robust','Bmap','affine'):
    diff=out[m].astype(float)-out['fixed']
    g=np.array([diff[[i for i in G if G[i]==j]].mean() for j in range(3)])
    print(m,'vs fixed',sum(diff>0),sum(diff<0),np.quantile([np.mean(z) for z in product(g,repeat=3)],[.025,.975]),np.mean([abs(g@z)>=abs(sum(g))-1e-10 for z in product([-1,1],repeat=3)]))
