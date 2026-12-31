from choose import *
from policy import select,value
from itertools import permutations
from collections import Counter
def clean(d):
    def project(r):
        tag,verb,path,payload,code,obj,_=r
        # drop dynamic route tokens, messages, timestamps and object metadata
        content=[obj.get('data'),obj.get('spec'),obj.get('status'),obj.get('reason')]
        if path=='configmaps' and verb=='GET':
            content=sorted((o['metadata']['name'],o.get('data')) for o in obj['items'] if o['metadata']['name']!='kube-root-ca.crt')
        return [verb,path,payload,code,content]
    return [project(r) for r in split(d)+of(d,'late')]
def stats(keys):
    cells=defaultdict(Counter)
    for (obs,k),v in keys:cells[obs,k][v]+=1
    return len(cells),sum(len(z)>1 for z in cells.values()),sum(max(z.values()) for z in cells.values()),sum(sum(z.values()) for z in cells.values() if len(z)==1)
for x in (2,3):
    rows=[(d,g) for a,d,g in examples() if a==x]
    for mask in [(),(0,),(1,),(0,1)]:
        print(x,mask,stats([((pack([clean(d),[old(of(d,'before')[j]) for j in mask]]),k),pack(t)) for d,g in rows for k,t in g.items()]))
print('exposure',Counter(len(split(d)) for _,d,g in examples()))
print('cost',statistics.mean(sum(r[-1] for r in split(d)) for x,d,g in examples() if x==3))
