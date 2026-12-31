"""Bounded discrete controllers on an ordered event path. No cluster writes."""
from itertools import product,combinations
OPS=(lambda x,u:x,lambda x,u:u,max)
def feasible(data):
    return [tuple(f for f in OPS if all(f(x,u)==y for x,u,y in samples))
            for samples in data]
def replay(root,signals,fs):
    v=[root]
    for f,u in zip(fs,signals):v.append(f(v[-1],u))
    return v
def settle(v,signals,fs,active):
    v=v.copy()
    for j,(f,u,r) in enumerate(zip(fs,signals,active)):
        if r:v[j+1]=f(v[j],u)
    return v
def plan(log,mode):
    pre,post,live,signals,active,samples,owned,same_version=log
    root={0:pre[0]} if live[0]==post[0] else {}
    if mode=='field':return {0:pre[0]},True
    if mode=='version':return (root if same_version else {}),True
    if mode=='three':return root,True
    if mode=='owner':return (root if owned else {}),True
    if mode=='conflict':return (root if owned and live[0]==post[0] else {}),owned
    worlds=list(product(*feasible(samples)))
    if not worlds:return {},False
    targets=[replay(pre[0] if owned else live[0],signals,h) for h in worlds]
    unanimous={i:z[0] for i,z in enumerate(zip(*targets)) if len(set(z))==1 and live[i]!=z[0]}
    if mode=='first':
        return {i:v for i,v in enumerate(targets[0]) if v!=live[i]},False
    if mode=='C15':
        base=live.copy()
        base[0]=pre[0] if owned else live[0]
        def errors(v,h,t):
            return {i for i,(a,b) in enumerate(zip(settle(v,signals,h,active),t)) if a!=b}
        ref=[errors(base,h,t) for h,t in zip(worlds,targets)]
        best=None
        for size in range(len(unanimous)+1):
            for ix in combinations(unanimous,size):
                patch={j:unanimous[j] for j in ix}
                trial=[patch.get(j,x) for j,x in enumerate(live)]
                sets=[errors(trial,h,t) for h,t in zip(worlds,targets)]
                if all(e<=b for e,b in zip(sets,ref)):
                    key=(max(map(len,sets)),sum(map(len,sets)),size)
                    if best is None or key<best[0]:best=key,patch
        return best[1],best[0][0]==0
    if mode=='C13':return unanimous,len(set(map(tuple,targets)))==1
    if mode=='C14':
        for size in range(len(unanimous)+1):
            for ix in combinations(unanimous,size):
                patch={j:unanimous[j] for j in ix}
                trial=[patch.get(j,x) for j,x in enumerate(live)]
                if all(settle(trial,signals,h,active)==target for h,target in zip(worlds,targets)):
                    return patch,True
        return {},False
    raise ValueError(mode)

def project(log):
    """Exact marginal reachability for a chain of distinct writers."""
    pre,post,live,u,active,samples,owned,_=log
    domain=feasible(samples)
    if not all(domain):return {},False
    reachable={pre[0] if owned else live[0]}
    patch={0:pre[0]} if owned and live[0]!=pre[0] else {}
    certified=True
    for j,fs in enumerate(domain):
        reachable={f(x,u[j]) for f in fs for x in reachable}
        if active[j]:continue
        if len(reachable)>1:certified=False
        elif live[j+1] not in reachable:patch[j+1]=next(iter(reachable))
    return patch,certified
