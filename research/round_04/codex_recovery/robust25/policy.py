"""Finite decision regions, deterministic sensors, unit query costs."""
from itertools import product

def trees(worlds, budget, sensors):
    # Each item is a (policy, per-world (certified, reads)) pair.
    targets={w[0] for w in worlds}
    if len(targets)==1:
        yield next(iter(targets)), {w:(1,0) for w in worlds}
        return
    yield None,{w:(0,0) for w in worlds}
    if not budget:
        return
    for q in sensors:
        groups={}
        for w in worlds:
            groups.setdefault(w[1][q],[]).append(w)
        if len(groups)<2:
            continue
        options=[list(trees(g,budget-1,[j for j in sensors if j!=q])) for g in groups.values()]
        for children in product(*options):
            yield (q,dict(zip(groups,[t for t,_ in children]))), {
                w:(ok,c+1) for _,branch in children for w,(ok,c) in branch.items()}

def plan(worlds,weights,budget,sensors,mode):
    if not worlds:
        return None
    candidates=list(trees(worlds,budget,sensors))
    def score(item,weighted):
        row=item[1]
        return (sum((weights[w] if weighted else 1)*v[0] for w,v in row.items()),
                -sum((weights[w] if weighted else 1)*v[1] for w,v in row.items()))
    base=max(candidates,key=lambda p:score(p,False))
    if mode=='uniform':
        return base[0]
    if mode=='guard':
        candidates=[p for p in candidates if all(p[1][w][0]>=ok and p[1][w][1]<=c+1
                                               for w,(ok,c) in base[1].items())]
    if mode=='freq':
        # One-step frequency ranking. Recompute after each observation.
        if not budget or len({w[0] for w in worlds})==1:
            return base[0]
        def freq(q):
            return sum(weights[w] for w in worlds if all(v[0]==w[0] or v[1][q]!=w[1][q] for v in worlds))
        if not sensors:
            return None
        q=max(sensors,key=freq)
        return q,{z:plan([w for w in worlds if w[1][q]==z],weights,budget-1,
                         [s for s in sensors if s!=q],mode) for z in {w[1][q] for w in worlds}}
    return max(candidates,key=lambda p:score(p,True))[0]

def follow(tree,read):
    while isinstance(tree,tuple):
        q,branches=tree
        tree=branches.get(read(q))
    return tree

def simple(worlds,weights,budget,sensors,read):
    """Two-sensor frequency rule without tree enumeration."""
    while worlds:
        targets={w[0] for w in worlds}
        if len(targets)==1:
            return next(iter(targets))
        if not sensors or not budget:
            return None
        def resolved(w,qs):
            return all(v[0]==w[0] or any(v[1][q]!=w[1][q] for q in qs) for v in worlds)
        if budget>=len(sensors):
            possible=[w for w in worlds if resolved(w,sensors)]
            if not possible:
                return None
            def gain(q):
                need={w[1][q] for w in possible if not resolved(w,[q])}
                return sum(weights[w] for w in worlds if w[1][q] not in need)
        else:
            def gain(q):
                return sum(weights[w] for w in worlds if resolved(w,[q]))
            if not max(map(gain,sensors)):
                return None
        q=max(sensors,key=gain)
        answer=read(q)
        worlds=[w for w in worlds if w[1][q]==answer]
        sensors=[s for s in sensors if s!=q]
        budget-=1
    return None
