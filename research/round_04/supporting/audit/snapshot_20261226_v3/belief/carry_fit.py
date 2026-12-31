import math
def logit(X,Y,it=400,lr=1.,l2=.002):
    w=[0]*(len(X[0])+1);n=len(X)
    for _ in range(it):
        g=[0]*len(w)
        for x,y in zip(X,Y):
            d=1/(1+math.exp(-max(-30,min(30,w[0]+sum(a*b for a,b in zip(w[1:],x))))))-y;g[0]+=d
            for i,a in enumerate(x): g[i+1]+=d*a
        w=[a-lr*(b/n+(l2*a if i else 0)) for i,(a,b) in enumerate(zip(w,g))]
    return w
