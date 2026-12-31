import json
from statistics import mean
D=list(map(json.loads,open('refined.jsonl')))
for n in (0,2):
 for L in range(1,6):
    A=[d for d in D if d['L']==L and d['n']==n]
    print(n,L,len(A),{m:sum(not d['R'][m]['loss'] for d in A) for m in A[0]['R']})
 for label,p in [('all',lambda a:True),('reconcile',lambda a:all(a)),('persistent',lambda a:not any(a)),('mixed',lambda a:any(a) and not all(a))]:
    A=[d for d in D if d['L']>=4 and d['n']==n and p(d['active'])]
    for m in A[0]['R']:
        B=[d['R'][m] for d in A]
        print(n,label,len(B),m,sum(not b['loss'] for b in B),*[sum(b[k] for b in B) for k in 'loss bad inv down accept kept'.split()],round(mean(b['ns'] for b in B)/1000,2))
