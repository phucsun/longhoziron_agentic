"""Model-based falsification diagnostic. No hidden function or test labels in check()."""
from bench import generate,model,build,score
from decision import fn,answer
from itertools import product
import json
def check(root,v,u,Q,read,patch,asked):
    H,T,*_=build(root,v,u,Q)
    I=[i for i,h in enumerate(H) if all(answer(h,Q[q])==read(q) for q in asked)]
    assert I
    # Contract: a single arbitrary replacement at first writer. Preserve all observations.
    # At this episode a deterministic table can only change the value on (root,u[0]).
    possible=[]
    for i in I:
        h=H[i];k,d=h[0]
        if any(j==0 and (x if t<d else z)==root and b==u[0] for j,x,z,b,t in [Q[q] for q in asked]):continue
        for alt in range(1,5):
            if alt==T[i][1]:continue
            possible.append((i,alt))
    for active in product([False,True],repeat=2):
        # Contractual response mask, not inferred from test simulator.
        p={j:x for j,x in patch.items() if j==0 or not active[j-1]}
        def wrong(i,alt):
            k=H[i][1][0]
            dest=[root,alt,fn(k,alt,u[1])]
            trial=[root,alt if active[0] else p.get(1,v[1]),p.get(2,v[2])]
            if active[1]:trial[2]=fn(k,trial[1],u[1])
            return trial!=dest
        assert all(not wrong(i,T[i][1]) for i in I)
        yield dict(mask=''.join(map(str,map(int,active))),change=bool(possible),
                   unsafe=any(wrong(i,a) for i,a in possible),
                   witness=next(((i,a) for i,a in possible if wrong(i,a)),None))
for i in range(980000,980960):
    root,v,u,Q,read,_,_=generate(i)
    if len(u)!=2:continue
    a,p,c=model(root,v,u,Q,3)('robust',2,read)
    if c:
        for x in check(root,v,u,Q,read,p,a):print(json.dumps(dict(i=i,**x)))
