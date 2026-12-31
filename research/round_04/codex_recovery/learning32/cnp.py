"""Categorical CNP. Relative variants change inputs or decoder support only."""
import numpy as np
from itertools import combinations
from math import comb

def episodes(train):
    for w in train:
        n=len(w)
        for k in range(1,n+1):
            for ctx in combinations(w,k):
                for x,y in w:yield ctx,x,y,1/(n*n*comb(n,k)*len(train))

def pack(samples,relative,residual):
    samples=list(samples)
    n=len(samples)
    obs=np.zeros((n,2,2))
    mass=np.zeros((n,2,1))
    target=np.zeros((n,1))
    labels=np.zeros(n,int)
    weight=np.zeros(n)
    action=np.zeros((n,9 if residual else 5,5))
    for i,(C,t,y,w) in enumerate(samples):
        a,b=min(C,key=lambda z:(abs(z[0]-t),z))
        for j,(x,v) in enumerate(C):
            obs[i,j]=[(x-a if relative else x)/4,v/4]
            mass[i,j]=1/len(C)
        target[i]=(t-a if relative else t)/4
        labels[i]=y
        weight[i]=w
        for j in range(action.shape[1]):
            action[i,j,np.clip(b+j-4,0,4) if residual else j]=1
    return obs,mass,target,labels,weight,action

def init(seed,size):
    rng=np.random.default_rng(seed)
    return [a for m,n in [(2,24),(24,24),(25,24),(24,size)]
            for a in (rng.normal(size=(m,n))*np.sqrt(2/(m+n)),np.zeros(n))]
def objective(p,data):
    X,M,t,y,w,A=data
    n=len(y)
    W,b,V,c,U,d,T,e=p
    h=np.maximum(0,X@W+b)
    r=((h@V+c)*M).sum(1)
    z=np.column_stack([r,t])
    k=np.maximum(0,z@U+d)
    logits=k@T+e
    exp=np.exp(logits-logits.max(1,keepdims=True))
    q=exp/exp.sum(1,keepdims=True)
    pred=np.einsum('ij,ijk->ik',q,A)
    chosen=pred[np.arange(n),y,None]
    loss=-np.dot(w,np.log(chosen[:,0]))
    dl=w[:,None]*q*(1-A[np.arange(n),:,y]/chosen)
    dk=(dl@T.T)*(k>0)
    dr=(dk@U.T)[:,:-1][:,None,:]*M
    dh=(dr@V.T)*(h>0)
    return loss,pred,[X.reshape(-1,2).T@dh.reshape(-1,24),dh.sum((0,1)),
                      h.reshape(-1,24).T@dr.reshape(-1,24),dr.sum((0,1)),
                      z.T@dk,dk.sum(0),k.T@dl,dl.sum(0)]

def train_model(data,seed,steps=300):
    p=init(seed,data[-1].shape[1])
    m=[0]*len(p)
    v=m.copy()
    for s in range(1,steps+1):
        loss,_,grad=objective(p,data)
        for i,g in enumerate(grad):
            m[i]=.9*m[i]+.1*g
            v[i]=.999*v[i]+.001*g*g
            p[i]-=.005*m[i]/(1-.9**s)/(np.sqrt(v[i]/(1-.999**s))+1e-8)
    return p
