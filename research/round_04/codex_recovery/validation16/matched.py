from data import *
from itertools import combinations
from math import comb
from collections import Counter
D=list(map(json.loads,open('panel.jsonl')))
for m in ('robust','modelGuard','ec22fixed','decision2'):
 B=[x['R'][m] for x in D]
 n=sum(len(a['p'])-1 for a in B)
 for cap in (531,611,625):
    if cap>n+480:continue
    take=cap-480
    Y=[0]*4
    for d,r in zip(D,B):
        p={int(k):z for k,z in r['p'].items()};root=p.pop(0);z=len(p)
        for j in range(z+1):
            prob=comb(n-z,take-j)/comb(n,take) if 0<=take-j<=n-z else 0
            for ix in combinations(p,j):
                mid,fin,_=sim(d['x'],{0:root,**{k:p[k] for k in ix}})
                for t,v in enumerate([fin==0,mid==0,fin,mid]):Y[t]+=prob*v
    print(m,cap,[round(y,3) for y in Y])
A=[d for d in D if all(d['R'][m]['c'] for m in ('robust','modelGuard'))]
print('joint cert',len(A))
for m in ('robust','modelGuard'):
 print(m,'writes joint',sum(len(d['R'][m]['p']) for d in A))
for k in ('stable','late'):
 print(k,Counter((d['R']['robust'][k]==0,d['R']['modelGuard'][k]==0) for d in D if d['R']['robust']['c']!=d['R']['modelGuard']['c']))
for d in D:
 if d['x']['i']==960018:print({k:d['x'][k] for k in ['v','root','u','truth','hidden']},[d['R'][k] for k in ['robust','modelGuard']])
# Entire optional bundles; smallest first, reserve one singleton for odd remainder.
for m in ['robust','modelGuard','ec22fixed','decision2']:
 A=[[],[],[]]
 for d in D:
    p={int(j):v for j,v in d['R'][m]['p'].items()}
    base=sim(d['x'],{0:p[0]});post=sim(d['x'],p)
    A[len(p)-1].append([int(not post[z])-int(not base[z]) for z in (1,0)])
 for b in (51,131):
    if len(A[1])+2*len(A[2])<b:continue
    t=min(b,len(A[1]));t-=(b-t)%2
    print('bundle',m,480+b,t,(b-t)//2,[round(base+sum(q*sum(row[z] for row in a)/len(a) for a,q in zip(A[1:],[t,(b-t)//2]) if q),3) for z,base in enumerate([436,333])])
