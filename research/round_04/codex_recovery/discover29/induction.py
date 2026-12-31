"""Finite typed program induction. No orchestration, policy labels or evaluator."""
from functools import lru_cache
from operator import add, mul
from itertools import product
from collections import Counter

OPS=(add,mul,min,max)
@lru_cache(None)
def grammar(indices):
    if len(indices)==1:
        return (indices[0],)
    return tuple((j,left,right)
        for mask in range(1,2**len(indices)-1,2)
        for left in grammar(tuple(x for i,x in enumerate(indices) if mask>>i & 1))
        for right in grammar(tuple(x for i,x in enumerate(indices) if not (mask>>i & 1)))
        for j in range(len(OPS)))

def library(n):
    return [e for mask in range(1,2**n)
            for e in grammar(tuple(i for i in range(n) if mask>>i & 1))]

def value(e,fields):
    if isinstance(e,int):
        return fields[e]
    op,l,r=e
    return OPS[op](value(l,fields),value(r,fields))

def lookup(e,slot,vector,scalar,d,x):
    return value(e,(vector[x-1 if slot is None else slot],scalar,d))

def fit(rows,width):
    """Do not collapse expressions just because they agree on training rows."""
    return [(e,s) for e in library(3) for s in (None,*range(width))
            if all(lookup(e,s,p,b,d,x)==y for p,b,d,x,y in rows)]

def vector_worlds(rows,x,y,ref,cap,vector,scalar,declared=False):
    fits=fit(rows,4) if not declared else [((0,0,(0,1,2)),None)]
    vectors=[vector] if vector is not None else list(product(range(5),repeat=4))
    scalars=[scalar] if scalar is not None else range(3)
    worlds=Counter()
    for e,s in fits:
        for p,b,d in product(vectors,scalars,range(4)):
            raw=lookup(e,s,p,b,d,x)
            if min(cap,raw)==y:
                target=min(cap,lookup(e,s,p,b,d,ref))
                worlds[target,(d,raw,p,b)]+=1
    return fits,worlds

def responses(e,rows,cap):
    for a,d in product(range(cap+1),repeat=2):
        if all(min(cap,value(e,(x,a,d)))==y for x,y,_ in rows):
            yield a,d

def scalar_worlds(history,rows,ref,cap):
    fits=[e for e in library(3) if all(next(responses(e,h,cap),None) is not None for h in history)]
    worlds=Counter()
    for e in fits:
        for a,d in responses(e,rows,cap):
            worlds[min(cap,value(e,(ref,a,d))),(d,)]+=1
    return fits,worlds
