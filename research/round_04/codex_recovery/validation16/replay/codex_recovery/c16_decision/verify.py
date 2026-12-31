from decision import *
from acquire import evalfn
from math import comb
import json,collections
D=list(map(json.loads,open('evidence.jsonl')))
for split in ['dev','fresh']:
 A=[x for x in D if x['split']==split]
 for m in ('model2','random2','necessity2','none0'):
    w,l=[sum((x['arms']['decision2']['loss']==0)==b and (x['arms'][m]['loss']==0)!=b for x in A) for b in (True,False)]
    print(split,m,w,l,min(1,2*sum(comb(w+l,i) for i in range(min(w,l)+1))/2**(w+l)))
 print('cert without state',sum(x['arms']['decision2']['cert'] and not x['arms']['decision2']['state'] for x in A))
 print('b answers',collections.Counter(len(x['arms']['decision2']['asked']) for x in A))
 print('cert without exact',sum(x['arms']['decision2']['cert'] and not x['arms']['decision2']['exact'] for x in A))
 print('new damage',sum(x['arms']['decision2']['loss']>x['rootloss'] for x in A))
# Independently enumerate all final patches for path worlds. Only root compulsory.
cnt=0
for a in D:
 v=a['v'];u=a['u'];root=a['root']
 H,T,N,leaf,parts,search=build(root,v,u,a['archive'])
 I=tuple(range(len(H)))
 for q in a['arms']['decision2']['asked']:
    I=parts(I,q)[a['answers'][q]]
 p,risk=leaf(I)
 assert risk[0] or a['arms']['decision2']['cert']
 best=99
 for values in product(range(1,5),repeat=len(u)):
    cost=1+sum(v[j+1]!=b for j,b in enumerate(values))
    if cost>=best:continue
    for i in I:
        y=z=root
        for j,(k,d) in enumerate(H[i]):
            z=evalfn(k,z,u[j])
            y=values[j] if d>2 else evalfn(k,y,u[j])
            if y!=z:break
        else:continue
        break
    else:best=cost
 assert (best==99)==bool(risk[0])
 if best!=99:assert len(p)==best
 cnt+=1
print('brute',cnt)
