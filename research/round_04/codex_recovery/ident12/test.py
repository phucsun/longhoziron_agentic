from context import *
from bench import sample
import random
n=0
for i in range(1010000,1010240):
    for mode in ['simple','pair','memory']:
        root,old,live,Q,done,Y,t,d=sample(i,mode)
        for b,cap,w in itertools.product([0,1,2],[1,2],[True,False]):
            args=(root,old,live,Q,done,Y.__getitem__,b,cap,w)
            p,a=match(*args);q,z=reference(*args)
            assert p==q,(i,mode,p,q)
            if p is not None and mode!='memory':assert tuple(p.get(j,k) for j,k in enumerate(live))==t
            n+=1
print('paired action tests',n)
