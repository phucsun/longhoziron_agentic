import runpy
globals().update({k:v for k,v in runpy.run_path('worlds.py').items() if not k.startswith('_')})
def features(V):
    return np.stack([-abs(np.diff(V,n=i)).sum(1)/4 for i in (1,2)],1)
def fitshape(V,F,t,conditional=True):
    full=[]; context=[]
    for w in t:
        for i in range(len(w) if conditional and len(w)>1 else 0):
            full.append(mask(V,w))
            context.append(mask(V,w[:i]+w[i+1:]))
    if not conditional:
        full=[mask(V,w) for w in t]
        context=np.ones_like(full)
    a=np.zeros(F.shape[1])
    def grad(Z,p):
        r=Z*p
        return (r/r.sum(1,keepdims=True)).mean(0)@F
    for _ in range(100):
        p=np.exp(F@a)
        a+=.5*(grad(full,p)-grad(context,p)-.01*a)
    print(a,end=' ')
    return norm(np.exp(F@a))
def shape(V,c,t):
    F=features(V)
    return dict(masked=fitshape(V,F,t),joint=fitshape(V,F,t,False),
        variation=fitshape(V,F[:,:1],t),bend=fitshape(V,F[:,1:],t),fixed=norm(np.exp(F.sum(1))))
if __name__=='__main__':run('r4',shape)
