import numpy as np
rng=np.random.default_rng(0)
from math import comb
K=5
# RQ2: pick best of M candidates (paired vs base) by G1hat / G5hat(n=5) / EB-smoothed G5; judge true G5 on population
def run(T,n,M,sd,reps=600,rho=.35,mu=.65):
    a,b=mu*(1/rho-1),(1-mu)*(1/rho-1); out={k:[] for k in('G1','G5','EB','oracle','keepG1','keepG5')}; dis=[]
    ub=np.array([comb(c,K)/comb(n,K) for c in range(n+1)])
    for _ in range(reps):
        # each candidate: heterogeneous logit effects; big population approximated with 2000 tasks
        P=rng.beta(a,b,2000).clip(.01,.99); L=np.log(P/(1-P))
        m=rng.normal(0,.25,M)[:,None]; het=rng.normal(0,sd,(M,2000))
        Q=1/(1+np.exp(-(L+m+het)))
        g1=(Q-P).mean(1); g5=(Q**K-P**K).mean(1)
        idx=rng.choice(2000,T,replace=False)
        c0=rng.binomial(n,P[idx]); C=rng.binomial(n,Q[:,idx])
        h1=(C-c0).mean(1)/n; h5=(ub[C]-ub[c0]).mean(1)
        x=C/n; mm=x.mean(1,keepdims=True); v=x.var(1,keepdims=True)
        r=np.clip((v/(mm*(1-mm)+1e-9)-1/n)/(1-1/n),.02,.95); s=1/r-1
        A=mm*s+C; B=(1-mm)*s+n-C; e=np.ones_like(A)
        for j in range(K): e*=(A+j)/(A+B+j)
        he=e.mean(1)
        out['G1'].append(g5[h1.argmax()]);out['G5'].append(g5[h5.argmax()]);out['EB'].append(g5[he.argmax()]);out['oracle'].append(g5.max())
        out['keepG1'].append(((h1>0)==(g5>0)).mean());out['keepG5'].append(((h5>0)==(g5>0)).mean()); dis.append((np.sign(g1)!=np.sign(g5)).mean())
    f=lambda k:'%.4f'%np.mean(out[k])
    print(f'T={T} n={n} M={M} het={sd}: trueG5 of pick G1 {f("G1")} G5 {f("G5")} EB {f("EB")} oracle {f("oracle")} | sign-correct G1 {f("keepG1")} G5 {f("keepG5")} | true sign disagreement {np.mean(dis):.3f}; se~{np.std(out["G5"])/reps**.5:.4f}')
for sd in(.3,1.0,2.0):
    for T in(15,37): run(T,5,10,sd)
# null-skill false retain under SkillForge gate, u>=5, invocation prob q, T tasks x n trials
def gate(T,n,q,corr,reps=20000):
    P=rng.beta(1.2,.65,(reps,T))
    keep=np.zeros(reps);elig=np.zeros(reps); num=np.zeros(reps);u=np.zeros(reps)
    for _ in range(n):
        y=rng.random((reps,T))<P; b=rng.random((reps,T))<P
        pi=np.where(y,min(1,q*(1+corr)),q*(1-corr)); inv=rng.random((reps,T))<pi
        num+=((y*1.-b)*inv).sum(1);u+=inv.sum(1)
    e=u>=5; print(f'null skill T={T} n={n} q={q} corr={corr}: eligible {e.mean():.2f} retain|elig {((num>0)&e).sum()/max(e.sum(),1):.2f} mean delta {np.mean((num/np.maximum(u,1))[e]):+.3f}')
for T,n in((15,1),(15,5),(37,5)):
    for c in(0,.3): gate(T,n,.4,c)
