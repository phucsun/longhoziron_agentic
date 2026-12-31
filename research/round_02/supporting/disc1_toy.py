import random,math
random.seed(0)
sg=lambda x:1/(1+math.exp(-x))
def kl(a,b):
  a=min(max(a,1e-9),1-1e-9);b=min(max(b,1e-9),1-1e-9)
  return a*math.log(a/b)+(1-a)*math.log((1-a)/(1-b))
q=.75;e=math.log(q/(1-q));N=60000
for p in (.7,.8,.9,.95):
  l=math.log(p/(1-p));hard=l+4;beta=4
  for L in (1,4):
    R=0;t=h=0
    for _ in range(N):
      S=random.random()<p;c=0
      for i in range(L):
        c+=e*(1 if (random.random()<q)==S else -1); R+=kl(sg(beta*(l+c)),sg(beta*(hard+c)))/L
      t+=l+c<0;h+=hard+c<0
    cf=sum(kl(sg(beta*(l-i*e)),sg(beta*(hard-i*e))) for i in range(1,L+1))/L
    print(f"p={p} L={L} realized={R/N:.3f} refuting={cf:.3f} revise true={t/N:.3f} hard={h/N:.3f}")
