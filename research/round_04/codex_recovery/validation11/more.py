from bench import *
from region import regions
from collections import defaultdict
from statistics import median
from decision import fn
D=list(map(json.loads,open('trials.jsonl')))
A=defaultdict(list);timing=defaultdict(list)
for d in D:
    root,v,u,Q,read,h,t=generate(d['i'])
    for m in ['robust','greedy','ec','entropy','ecNatural','region']:
        start=time.perf_counter_ns()
        if m=='region':
            plan,a=regions(root,v,u,Q,read,3);c=bool(plan);p=dict(plan or ())
        else:a,p,c=model(root,v,u,Q,3)(m,2,read)
        timing[m].append(time.perf_counter_ns()-start)
        if m=='region':
            assert c==d['out']['robust32'][0]
            A[m].append((len(a),len(p),int(c),int(c)*(len(a)+1)))
            continue
        for late in (False,True):
            y=v.copy();y[0]=root
            ops=0
            if not late:
                for j,(k,r) in enumerate(h):
                    if r<=2:
                        z=evalfn(k,y[j],u[j]);ops+=y[j+1]!=z;y[j+1]=z
            direct=1
            for j,b in p.items():
                direct+=b!=y[j];y[j]=b
            err=sum(a!=b for a,b in zip(y,t))
            A[(m,late)].append((int(err==0),direct,direct+ops,err))
for k,v in A.items():print(k,*map(sum,zip(*v)))
for m,y in timing.items():print(m,round(median(y)/1e6,4))
