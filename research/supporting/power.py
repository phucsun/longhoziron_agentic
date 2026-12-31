# power of "regression rate > A/A floor" and false alarm; cost planning for D1 pilot
import numpy as np
rng=np.random.default_rng(3)
def one(T,n,h,d,R=1500,B=300):
    hit=0
    P0=rng.beta(.6,.8,(R,T)); harmed=(rng.random((R,T))<h)
    P1=np.where(harmed,np.maximum(P0-d,0),np.minimum(P0+.1,1))
    c0=rng.binomial(n,P0);c1=rng.binomial(n,P1)
    D=c0/n*(1-c1/n)-c0*(n-c0)/(n*(n-1))
    t=D.mean(1)/(D.std(1,ddof=1)/T**.5+1e-12)
    return (t>1.645).mean(), D.mean()
for T in(40,86,300):
    for n in(3,5,10): print(T,n,'none %.2f'%one(T,n,0,0)[0],' '.join('h=%.1f,d=%.1f: %.2f(D=%+.3f)'%(h,d,*one(T,n,h,d)) for h,d in((.2,.3),(.3,.5),(.5,.5))))
