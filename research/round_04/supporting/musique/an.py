import json,sys,random
from arms import *
from main import em,f1
L=[json.loads(l) for l in open(sys.argv[1])];R=random.Random(0);K=[k for k in L[0] if k not in('id','a','gold')]
E={k:[em(o[k][0],o) for o in L] for k in K}; S={k:[int(bool(o[k][1])) for o in L] for k in K if L[0][k][1] is not None}
print('n',len(L))
for k in K: print(f'{k:14s} EM {sum(E[k])/len(L):.2f}  F1 {sum(f1(o[k][0],o) for o in L)/len(L):.2f}  còn đường suy luận '+(f'{sum(S[k])/len(L):.2f}' if k in S else '-')+f'  ký tự {sum(o[k][2] for o in L)/len(L):.0f}')
def ci(a,b):
    v=[x-y for x,y in zip(a,b)];z=sorted(sum(R.choices(v,k=len(v)))/len(v) for _ in range(4000));return '%+.3f [%+.3f, %+.3f] thắng %d thua %d'%(sum(v)/len(v),z[100],z[3899],v.count(1),v.count(-1))
for c in ('A|ghép-short','A|ghép-long'):
    for b in ('A|giữ-short','A|giữ-long','A|llm','A|đủ','đọc thẳng'): print(c,'−',b,'EM',ci(E[c],E[b]),'| đường',ci(S[c],S[b]) if b in S else '')
print('B ghép − giữ EM',ci(E['B|ghép-short'],E['B|giữ-short']))
