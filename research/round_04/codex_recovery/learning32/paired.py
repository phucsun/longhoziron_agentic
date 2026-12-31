from evaluate import *
from math import comb
def pair(folder,label,a,b):
    data=load(folder,label)
    X,g=prepare()
    truth=np.array([target(i) for i in range(120)])
    ok=lambda m:np.array([v[m] for v in data]).argmax(1)==truth
    diff=ok(a).astype(float)-ok(b)
    # All 3^3 resamples of three held response strata. Descriptive only.
    gaps=[diff[[g[i]==j for i in range(120)]].mean() for j in range(3)]
    boot=[np.mean(vals) for vals in product(gaps,repeat=3)]
    flips=[np.mean(np.array(s)*gaps) for s in product([-1,1],repeat=3)]
    print(a,b,'wins/loss',sum(diff>0),sum(diff<0),'macro',np.round(gaps,3),'interval',np.round(np.percentile(boot,[2.5,97.5]),3),'p',np.mean(np.abs(flips)>=abs(np.mean(gaps))-1e-12))
if __name__=='__main__': 
    for a in ['both','delta']:
        for b in ['cnp','nearest','Bmap','affine']:pair('r1','all',a,b)
