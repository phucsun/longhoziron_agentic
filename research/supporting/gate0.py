# Gate 0: S source tasks, each with T own target tasks, n runs/arm; arms H (hand-picked) vs R (matched random) vs none.
import numpy as np
rng=np.random.default_rng(11)
def sim(S,T,n,eff,sd=.4,R=20000):
    p=rng.beta(1,1,(R,S,T)).clip(.02,.98); L=np.log(p/(1-p))
    arm=lambda m:1/(1+np.exp(-(L+rng.normal(m,sd,(R,S,1))+rng.normal(0,.5,(R,S,T)))))
    pa,pb=arm(eff),arm(0); d=((rng.binomial(n,pa)-rng.binomial(n,pb))/n).mean(2)
    m=d.mean(1); se=d.std(1,ddof=1)/S**.5; true=(pa-pb).mean()
    return true,(m>=.05).mean(),(m-1.363*se>0).mean() if S==12 else (m-1.319*se>0).mean()
print('S T n | true diff | P(point>=+5pp) | P(one-sided 90% LB>0)')
for S,T,n in((12,6,2),(12,8,2),(24,8,2)):
    for e in(0,.3,.6,1.0,1.5):
        t,a,b=sim(S,T,n,e); print(S,T,n,'| %+.3f | %.2f | %.2f'%(t,a,b),'| episodes 3 arms',S*T*n*3)
# replay stage: is mean Delta_B(H)-Delta_B(R) detectable? sources S, C candidates, r continuations per branch per bank
for S,C,r in((24,4,8),(24,8,8),(16,4,8)):
  for sd in(.05,.15,.25):
    R=4000; p=rng.uniform(.15,.85,(R,S,C)); q=(p+rng.normal(0,sd,(R,S,C))).clip(0,1)
    bank=lambda:(rng.binomial(r,q)-rng.binomial(r,p))/r
    A,B=bank(),bank(); h=A.argmax(2); rr=(h+rng.integers(1,C,(R,S)))%C
    g=lambda X,i:np.take_along_axis(X,i[...,None],2)[...,0]
    d=g(B,h)-g(B,rr); m=d.mean(1); se=d.std(1,ddof=1)/S**.5
    print('replay S%d C%d r%d sd %.2f: bankA H %.2f, bankB H-R %+.3f, P(LB90>0) %.2f, continuations %d'%(S,C,r,sd,g(A,h).mean(),m.mean(),(m-1.33*se>0).mean(),S*C*2*r*2))
