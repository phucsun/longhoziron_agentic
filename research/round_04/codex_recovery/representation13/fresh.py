from eval13 import trial,create,infer
from shift import union_solve
import json
for mode in ['normal','drift','hidden']:
 for i in range(1040000,1040300):
    x=trial(i,mode)
    train,D,pre,extra,Q,live,Y,t,_=create(i,6,mode)
    D=[z[:3] for z in D]
    p,q,b=union_solve([infer(z) for z in train],D,pre,extra,Q,live,Y.__getitem__)
    y=tuple((p or {}).get(j,a) for j,a in enumerate(live))
    if mode!='hidden':assert p is None or y==t
    x['R']['union']=dict(ok=y==t,cert=p is not None,bad=p is not None and y!=t,loss=sum(a!=z for a,z in zip(y,t)),writes=len(p or {}),calls=q,options=b)
    print(json.dumps(x))
