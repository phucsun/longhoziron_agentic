"""Exploratory exact two-sensor guard. Unit costs, positive weights."""
from policy import simple

def compact(worlds,weights,budget,sensors,read):
    if budget!=1 or len(sensors)<2:
        return simple(worlds,weights,budget,sensors,read)
    targets={w[0] for w in worlds}
    if len(targets)<=1:
        return next(iter(targets),None)
    safe={}
    for q in sensors:
        cells={}
        for w in worlds:
            cells.setdefault(w[1][q],set()).add(w[0])
        safe[q]={w for w in worlds if len(cells[w[1][q]])==1}
    base=max(sensors,key=lambda q:len(safe[q]))
    if not safe[base]:
        return None
    # Any superset of a maximum-cardinality set must be that same set.
    z=read(base)
    return next((w[0] for w in safe[base] if w[1][base]==z),None)
