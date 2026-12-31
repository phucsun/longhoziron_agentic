from data import *
import numpy as np
from scipy.stats import binomtest
from collections import Counter,defaultdict
D=list(map(json.loads,open('panel.jsonl')))
assert len(D)==480
def pair(vals,keys):
 g=defaultdict(list)
 for k,v in zip(keys,vals):g[k].append(v)
 z=np.array([[sum(a),len(a)] for a in g.values()])
 rng=np.random.default_rng(20261228)
 B=np.vstack([z[rng.integers(0,len(g),(500,len(g)))].sum(axis=1) for _ in range(40)])
 b=np.percentile(B[:,0]/B[:,1],[2.5,97.5])
 dist=Counter({0:1})
 for v in z[:,0]:
    t=Counter()
    for a,n in dist.items():t[a+int(v)]+=n;t[a-int(v)]+=n
    dist=t
 p=sum(n for a,n in dist.items() if abs(a)>=abs(sum(vals)))/sum(dist.values())
 return len(g),np.round(100*b,2).tolist(),round(p,6)
def compare(A,B,k):
 a=[d['R'][A] for d in D];b=[d['R'][B] for d in D]
 def score(x):return int(x['c']) if k=='cert' else int(x[k]==0)
 v=[score(x)-score(y) for x,y in zip(a,b)]
 w,l=v.count(1),v.count(-1)
 print(A,B,k,w,480-w-l,l,round(100*sum(v)/480,3),round(binomtest(w,w+l).pvalue,6) if w+l else 1)
 for timed in (False,True):
    print(pair(v,[tuple(tuple(h) if timed else h[0] for h in d['x']['hidden']) for d in D]))
for m in D[0]['R']:
 A=[d['R'][m] for d in D]
 print(m,*[sum(x[k]==0 for x in A) for k in ('stable','late')],sum(x['c'] for x in A),*[sum(len(x[k]) for x in A) for k in ('a','p')],*[sum(x[k] for x in A) for k in ('mid','stable','ops')])
 if m in ('robust','modelGuard','decision2','guard'):
    for k in ['stable','late']:
        print(k,'cert false, full uncert, partial w reduced damage, unresolved same/worse, strict successes, strict writes',
         sum(x['c'] and x[k]>0 for x in A),sum(not x['c'] and not x[k] for x in A),
         sum(0<x[k]<sim(d['x'],{},k=='late')[1] for d,x in zip(D,A)),
         sum(x[k]>0 and x[k]>=sim(d['x'],{},k=='late')[1] for d,x in zip(D,A)),
         sum(x['c'] and not x[k] for x in A),sum(len(x['p']) for x in A if x['c']))
for m in ('modelGuard','decision2'):
 for k in ('stable','late','cert'):compare('robust',m,k)
for m in ['entropy2fixed','ec22fixed']:compare('robust2fixed',m,'late')
for k in ('stable','late'):
 print('strata',k)
 group=defaultdict(list)
 for d in D:
    a,b=[d['R'][m] for m in ('robust','modelGuard')]
    group[(a[k]==0,b[k]==0)].append((len(a['p'])-len(b['p']),len(d['x']['u']),d['x']['i']))
 for key,vals in group.items():print(key,len(vals),Counter(p for p,n,i in vals),Counter(n for p,n,i in vals),vals[0][-1])
for m in ('robust','modelGuard','decision2','guard','entropy2fixed','robust2fixed','ec22fixed'):
 for cap in (1,2,3):
    Y=[]
    for d in D:
        x=d['x'];r=d['R'][m]
        p=dict(sorted((int(i),b) for i,b in r['p'].items())[:cap])
        mid,fin,ops=sim(x,p)
        Y.append((len(p),mid==0,fin==0,mid,fin,ops))
    print('cap',m,cap,*map(sum,zip(*Y)))
for d in D:
 for m in ['robust','decision2']:
    q=d['R'][m];q['safe']=int(q['c'] and q['late']>0)
compare('robust','decision2','safe')
