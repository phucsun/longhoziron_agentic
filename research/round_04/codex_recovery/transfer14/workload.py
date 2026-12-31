"""Separate synthetic temporal stress. Replica counts are abstract, not a K8s emulator."""
from random import Random
from collections import defaultdict
import json
def run(i,n,mode):
    g=Random(i)
    # root desired, delayed replica stages, latched high-water mark, legitimate update
    before=[1]*(n+2)+[0]
    x=before.copy();goal=x.copy()
    x[0]=3
    rev=1
    hidden=[1,1]
    def tick(a,j,which):
        nonlocal rev
        old=a.copy()
        # rate-limited follower with a one-step memory
        a[j]=max(a[j-1],hidden[which]) if j==1 else a[j-1]
        if j==1:hidden[which]=a[0]
        a[-2]=max(a[-2],a[n])
        if which==0 and old!=a:rev+=1
    for u in range(4*n):
        j=g.randint(1,n)
        if u==n:x[-1]=goal[-1]=1;rev+=1
        tick(x,j,0);tick(goal,j,1)
    now=x.copy()
    observed=g.randrange(4)!=0
    permitted=g.randrange(5)!=0
    if mode in ('original','fixed'):p=before.copy()
    elif mode in ('root_wait','three_way'):p=[1]+x[1:]
    elif mode=='version':p=before.copy() if rev==1 else x.copy()
    elif mode=='strict':p=x.copy() # no execution attestation or library
    elif mode=='oracle':p=goal.copy()
    if not permitted or not observed or p[-2]!=x[-2]:p=x.copy()
    writes=sum(a!=b for a,b in zip(x,p))
    x=p.copy()
    for u in range(6*n):
        j=g.randint(1,n)
        tick(x,j,0);tick(goal,j,1)
    return x==goal,x[-1]==goal[-1],x[-2]!=goal[-2],x[0]==goal[0] and x[1:-2]!=goal[1:-2],writes,sum(a!=b for a,b in zip(x,goal))
if __name__=='__main__':
 for n in (2,8,24):
    for a in ('original','fixed','root_wait','three_way','version','strict','oracle'):
        print(n,a,*map(sum,zip(*(run(i,n,a) for i in range(500)))))
