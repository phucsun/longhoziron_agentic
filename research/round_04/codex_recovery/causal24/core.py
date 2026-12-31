"""Finite deterministic mechanisms. A row is (input, output, optional shock)."""
from itertools import product

def compatible(models, shocks, rows):
    return [(f,u) for f,u in product(models,shocks)
            if all((v is None or u == v) and f(x,u)==y for x,y,v in rows)]

def learn(models, shocks, histories):
    # Each history shares one shock internally, never across histories.
    return [f for f in models if all(compatible([f],shocks,h) for h in histories)]

def decide(models, shocks, rows, reference, sensor=None):
    worlds = compatible(models,shocks,rows)
    targets = {f(reference,u) for f,u in worlds}
    # Query only if at least one possible observation can certify a decision.
    reads = 0
    if sensor and len(targets)>1:
        groups = {}
        for f,u in worlds:
            groups.setdefault(u,set()).add(f(reference,u))
        if any(len(g)==1 for g in groups.values()):
            targets = groups.get(sensor(),set())
            reads = 1
    if len(targets)!=1:
        return None, reads
    return next(iter(targets)), reads
