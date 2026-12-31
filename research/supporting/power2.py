# pilot for D2': paired G(high-effect lessons) - G(matched random lessons); and corr(delta_hat,G) attenuation
import numpy as np
rng=np.random.default_rng(7)
def arm(S,T,n,diff,sd_skill,R=3000):
    # S lesson pairs, T target tasks, n runs/task/arm; per-task base p; lesson effect logit var; inference: lesson-pair cluster t
    base=rng.beta(1,1,(R,1,T)); L=np.log(base.clip(.02,.98)/(1-base.clip(.02,.98)))
    g=lambda m: 1/(1+np.exp(-(L+rng.normal(m,sd_skill,(R,S,1))+rng.normal(0,.5,(R,S,T)))))
    a=rng.binomial(n,g(diff))/n; b=rng.binomial(n,g(0))/n
    d=(a-b).mean(2); t=d.mean(1)/(d.std(1,ddof=1)/S**.5); from math import inf
    crit={12:1.796,16:1.753,24:1.714,40:1.685}[S]
    return (t>crit).mean(), d.mean()
for S in(12,24,40):
    for T,n in((20,2),(40,2)):
        print('pairs',S,'targets',T,'runs',n,'episodes',2*S*T*n,' | '.join('logit %.1f -> +%.3f power %.2f'%(x,*arm(S,T,n,x,.4)[::-1]) for x in(0,.2,.4,.6)))
# replay classification: true effect sd .15, r continuations/arm
for r in(4,8,16):
    d=rng.normal(0,.15,200000); p=rng.uniform(.15,.85,200000); q=(p+d).clip(0,1); d=q-p
    h=(rng.binomial(r,q)-rng.binomial(r,p))/r; top=h>=np.quantile(h,.75); rest=~top
    print('r',r,'corr %.2f'%np.corrcoef(d,h)[0,1],'true effect top quartile %.3f vs random %.3f'%(d[top].mean(),d.mean()))
