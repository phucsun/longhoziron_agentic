import json,csv
from collections import Counter,defaultdict
import numpy as np
from scipy.stats import binomtest
D=list(map(json.loads,open('trials.jsonl')))
assert len(D)==960
print('root stable/late',sum(not d['base'][1] for d in D),sum(not d['base'][0] for d in D))
data={}
for arm in D[0]['out']:
 B=[d['out'][arm] for d in D]
 val=dict(coverage=sum(r[0] for r in B),reads=sum(r[1] for r in B),direct=sum(r[0]*r[2] for r in B),partial_direct=sum(r[2] for r in B),
          partial_stable=sum(not r[4] for r in B),partial_late=sum(not r[3] for r in B),partial_mid=sum(r[3] for r in B),partial_end=sum(r[4] for r in B),
          partial_total=sum(r[5] for r in B),strict_mid=sum(r[6] for r in B),strict_end=sum(r[7] for r in B),strict_total=sum(r[8] for r in B),
          false_cert=sum(r[0] and r[6]>0 for r in B),latency=sum((r[1]+1)*r[0] for r in B)/max(1,sum(r[0] for r in B)))
 data[arm]=val
def point(v):return (-v['coverage'],v['reads'],v['direct'],v['latency'],v['strict_mid'],v['strict_end'],v['false_cert'])
with open('pareto.csv','w') as f:
 z=csv.writer(f);z.writerow(['arm',*val,'front'])
 for arm,v in data.items():
    front=not any(point(t)!=point(v) and all(a<=b for a,b in zip(point(t),point(v))) for t in data.values())
    z.writerow([arm,*v.values(),int(front)])
for w,b in [(1,2),(2,1),(2,2),(3,1),(3,2)]:
 for m in ['robust','ec','drd','entropy','greedy','ecNatural']:
    a=f'{m}{w}{b}';print(a,*data[a].values())
for key in ['ec32','entropy32','greedy32','ec22','drd22']:
    groups=defaultdict(list)
    for d in D:
        groups[tuple(k for k,t in d['h'])].append(d['out']['robust'+key[-2:]][0]-d['out'][key][0])
    A=np.array([(sum(x),len(x)) for x in groups.values()])
    rng=np.random.default_rng(11)
    B=np.vstack([A[rng.integers(0,len(A),(500,len(A)))].sum(axis=1) for j in range(40)])
    ci=np.percentile(100*B[:,0]/B[:,1],[2.5,97.5])
    dist=Counter({0:1})
    for v in A[:,0]:
        c=Counter()
        for z,n in dist.items():c[z+int(v)]+=n;c[z-int(v)]+=n
        dist=c
    print(key,len(groups),Counter(v for x in groups.values() for v in x),ci,sum(n for z,n in dist.items() if abs(z)>=abs(sum(A[:,0])))/sum(dist.values()))
