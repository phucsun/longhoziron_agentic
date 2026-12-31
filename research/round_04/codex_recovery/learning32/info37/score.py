import json,numpy as np
from pathlib import Path
from collections import defaultdict
V,b,f=map(np.array,json.load(open('model.json')))
def pred(x,y,p):
    z=p*(V[:,x]==y)
    return int(np.bincount(V[:,2],weights=z,minlength=5).argmax()) if z.sum() else None
def read(u,x):
    d=json.load(open(f'raw/{u}-{x}.json'))
    codes=d['codes']
    assert codes==[201]*min(4,max(0,x-u))+[403]*(4-min(4,max(0,x-u)))
    return np.cumsum(np.array(codes)==201).tolist()
rows=[]
for u in range(4):
    for x in (1,3):
        for n,y in enumerate(read(u,x),1):
            rows.append([u,x,n,y,y,pred(x,y,b),pred(x,y,f)])
for r in rows:r.append(read(r[0],2)[r[2]-1])
Path('decisions.json').open('x').write(json.dumps(rows))
for j,name in enumerate(['copy','bend','fixed'],4):
    def count(R):return [sum(r[j]==r[-1] for r in R),sum(r[j]!=None for r in R),sum(r[j]!=None and r[j]!=r[-1]==r[3] for r in R)]
    print(name,count(rows),[count([r for r in rows if r[2]==n]) for n in range(1,5)],[count([r for r in rows if r[0]==u]) for u in range(4)])
