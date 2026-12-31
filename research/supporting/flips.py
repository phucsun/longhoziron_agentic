import csv,sys,numpy as np
from math import comb
from scipy.optimize import linprog
rng=np.random.default_rng(1)
rows=list(csv.DictReader(open(sys.argv[1])))
G=np.linspace(0,1,21); P0,P1=[a.ravel() for a in np.meshgrid(G,G,indexing='ij')]
pm=lambda c,p:comb(3,c)*p**c*(1-p)**(3-c)
A=np.array([pm(a,P0)*pm(b,P1) for a in range(4) for b in range(4)])  # 16 x grid
def em(h,mask=None,it=1500):
    w=np.ones(P0.size) if mask is None else mask.astype(float); w/=w.sum()
    for _ in range(it):
        w*=A.T@(h/np.maximum(A@w,1e-300)); w/=w.sum()
    return w,(h[h>0]*np.log((A@w)[h>0])).sum()
def bounds(cell,eps):
    d=((P1-P0)<-eps-1e-9).astype(float); Aeq=np.vstack([A,np.ones(P0.size)]); b=np.r_[cell,1]
    r=[linprog(s*d,A_eq=Aeq,b_eq=b,bounds=(0,1),method='highs') for s in(1,-1)]
    return r[0].fun,-r[1].fun
for m in('gemini-3.5-flash','minimax-m3'):
    T={}
    for r in rows:
        if r['model']==m and int(r['selected_trials'])==3: T.setdefault(r['task'],{})[r['mode']]=int(r['pass_trials'])
    X=np.array([(v['without'],v['with']) for v in T.values() if len(v)==2]); n=len(X); c0,c1=X.T
    aa=lambda c:c*(3-c)/6           # unbiased p(1-p)
    def stats(X):
        c0,c1=X.T; return np.array([(c0/3*(1-c1/3)).mean(),((1-c0/3)*c1/3).mean(),aa(c0).mean(),aa(c1).mean(),(c1-c0).mean()/3,(c1==3).mean()-(c0==3).mean()])
    s=stats(X); bs=np.array([stats(X[rng.integers(0,n,n)]) for _ in range(4000)])
    print('\n',m,'tasks',n,'pass3',(c0==3).mean().round(3),'->',(c1==3).mean().round(3),'pass1',(c0.mean()/3).round(3),(c1.mean()/3).round(3))
    for k,l in enumerate(['1-run regression rate','1-run gain rate','A/A regression floor (no skill)','A/A floor (skill)','dPass1','dPass3']): print('  %-32s %.3f [%.3f,%.3f]'%(l,s[k],*np.percentile(bs[:,k],[2.5,97.5])))
    d=bs[:,0]-bs[:,2]; print('  regression minus floor %.3f [%.3f,%.3f]'%(s[0]-s[2],*np.percentile(d,[2.5,97.5])))
    print('  naive share c1<c0 %.3f ; c1<=c0-2 %.3f'%((c1<c0).mean(),(c1<=c0-2).mean()), 'table',np.histogram2d(c0,c1,bins=[np.arange(5)-.5]*2)[0].astype(int).tolist())
    h=np.array([((c0==a)&(c1==b)).sum() for a in range(4) for b in range(4)],float)
    w,l=em(h); w0,l0=em(h,P1>=P0-1e-9); cell=A@w
    lr=2*(l-l0); null=[]
    for _ in range(200):
        hb=rng.multinomial(n,(A@w0)/(A@w0).sum()).astype(float); null.append(2*(em(hb,it=300)[1]-em(hb,P1>=P0-1e-9,it=300)[1]))
    print('  LR(no task harmed)=%.2f boot p=%.3f'%(lr,(np.array(null)>=lr).mean()))
    for e in(0,.1,.2): print('  degraded share eps=%.1f identified bounds given fitted cells: [%.3f,%.3f]'%(e,*bounds(cell,e)))
