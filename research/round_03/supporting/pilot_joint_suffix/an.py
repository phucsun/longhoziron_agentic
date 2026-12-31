import json,sys,math,numpy as np
rng=np.random.default_rng(0); G=4;N=6;K=3; lg=lambda p:math.log(p)
def load(f):
    Q=[]
    for l in open(f):
        r=json.loads(l)['r']; rows=[]
        for t in (1,2,3):
            for g in range(G):
                V=lambda t,s: (0 if t==0 else r[f'phi|{g}|{K}'] if t==K else np.mean([r[f'V|{g}|{t}|{i}'] for i in s]))
                a=V(t,range(N))-V(t-1,range(N)); a1=V(t,(0,2,4))-V(t-1,(0,2,4)); a2=V(t,(1,3,5))-V(t-1,(1,3,5))
                him=lg(r[f'hnew|{g}|{t}'])-lg(r[f'hold|{g}|{t}'])
                rows.append((t,g,a,a1,a2,r[f'phi|{g}|{K}'],lg(r[f'myo|{g}|{t}'])-lg(r[f'myo|{g}|{t-1}']),him,him+sum(lg(r[f'pn|{g}|{t}|{j}'])-lg(r[f'po|{g}|{t}|{j}']) for j in range(t+1,K+1)),lg(r[f'phi|{g}|{t}'])-lg(r[f'phi|{g}|{t-1}']),r[f'phi|{g}|{t}']-r[f'phi|{g}|{t-1}']))
        x=np.array(rows); 
        for t in (1,2,3): m=x[:,0]==t; x[m,2:]-=x[m,2:].mean(0)
        Q.append(x)
    return Q
names=['true','h1','h2','broadcast','myopic','himpo','mgpo','fcc','fcc_prob']
def R(X,i,ts): x=X[np.isin(X[:,0],ts)]; a,b=x[:,2],x[:,2+i]; return (a@b)/math.sqrt((a@a)*(b@b)+1e-12)
for f in sys.argv[1:]:
    Q=load(f); print(f,'questions',len(Q))
    for ts in ((1,2),(1,),(2,),(3,)):
        X=np.vstack(Q); x=X[np.isin(X[:,0],ts)]; h=(x[:,3]@x[:,4])/math.sqrt((x[:,3]@x[:,3])*(x[:,4]@x[:,4])+1e-12)
        B=[np.vstack([Q[i] for i in rng.integers(0,len(Q),len(Q))]) for _ in range(2000)]
        e={n:R(X,i,ts) for i,n in enumerate(names) if i>2}
        print(' t',ts,'split-half %.2f'%h,{k:round(float(v),2) for k,v in e.items()})
        for o in ('mgpo','himpo','broadcast'):
            d=[R(b,7,ts)-R(b,names.index(o),ts) for b in B]; print('    fcc-%s %+.2f [%+.2f, %+.2f]'%(o,e['fcc']-e[o],*np.quantile(d,[.025,.975])))
