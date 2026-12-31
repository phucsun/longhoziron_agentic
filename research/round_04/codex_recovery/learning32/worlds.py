from public import *
from time import process_time
def bank(train):
    B=active.transfer(active.GRAMMAR,[([(x,y,0) for x,y in w],None) for w in train],4)
    c=Counter(tuple(v) for _,_,_,v in active.compatible(B,[],4))
    return np.array(sorted(c)),norm([c[v] for v in sorted(c)])
def mask(V,w):
    return np.all([V[:,x]==y for x,y in w],axis=0)
def predict(V,p,w):
    return np.bincount(V[:,2],weights=norm(p*mask(V,w)),minlength=5)
def em(V,p,train):
    M=np.stack([mask(V,w) for w in train])
    for _ in range(30):
        z=M*p
        p=(z/z.sum(1,keepdims=True)).mean(0)
    return p
def extremes(V,p):
    _,ix=np.unique(np.delete(V,2,1),axis=0,return_inverse=True)
    for sign in (1,-1):
        q=np.zeros_like(p)
        for k in set(ix):
            j=np.flatnonzero(ix==k)
            q[j[(sign*V[j,2]).argmin()]]=p[j].sum()
        yield q
def mixture(V,c,t):
    u=norm(np.ones(len(V)))
    p=em(V,u,t)
    a,b=extremes(V,p)
    for w in t:
        m=mask(V,w)
        assert np.allclose([m@a,m@b],m@p)
    return dict(unique=u,EM=p,syntaxEM=em(V,c,t),low=a,high=b)
def run(folder,model):
    Path(folder).mkdir()
    for g,t,ids,W in folds():
        for n in [12,36,'all']:
            start=process_time()
            T=t if n=='all' else t[:n]
            V,c=bank(T)
            priors=model(V,c,T)
            rows=[{k:predict(V,p,w).tolist() for k,p in priors.items()} for w in W]
            elapsed=process_time()-start
            Path(f'{folder}/{g}-{n}.json').open('x').write(json.dumps([ids,rows,elapsed]))
            print(g,n,len(V),elapsed)
if __name__=='__main__':run('r3',mixture)
