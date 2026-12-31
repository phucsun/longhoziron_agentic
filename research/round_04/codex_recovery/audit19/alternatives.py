def rules(b,p,l,readers,read,definitions,budget=2):
    # Direct implementation of the same contract. No belief, enumeration or DRD.
    patch,keys=definitions.root(b,p,l)
    plan={}
    uncertain=[]
    for r in readers:
        if r.key not in keys:continue
        if r.kind=='follow':plan[r.name]='wait'
        elif not r.continuous:uncertain.append(r)
    if len(uncertain)>budget:raise definitions.Refusal('independent unresolved effects exceed read budget')
    for r in uncertain:
        val=read(r.name)
        if val==b['data'][r.key]:continue
        if val!=p['data'][r.key]:raise definitions.Refusal('outside observed revision support')
        plan[r.name]='reload' if 'reload' in r.allowed else 'recreate'
    if any(r.name in plan and plan[r.name] not in r.allowed for r in readers):
        raise definitions.Refusal('no authorized consumer action')
    return patch,plan

def linear(belief,live,read,budget,cap):
    """Keep explicit signatures, replace search by fixed-order elimination."""
    pool=list(belief)
    qs=[]
    for i in range(min(budget,len(live))):
        if len({x for x,y in pool})<=1: break
        v=read(i)
        qs.append(i)
        pool=[(x,y) for x,y in pool if y[i]==v]
    if len({x for x,y in pool})!=1:return None,qs,0
    return {i:x for i,x in enumerate(pool[0][0]) if x},qs,len(pool)
