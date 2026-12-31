"""Canonical set partitions, retaining the constraints rather than a single fit."""
from itertools import combinations,product
def graph(traces,scope):
    edges=set()
    for D in traces:
        d={}
        for row,v in D:
            x=tuple(row[i] for i in scope)
            if x in d and d[x]!=v:return None
            d[x]=v
        for x,y in combinations(d,2):
            if d[x]!=d[y]:edges.add(tuple(sorted([x,y])))
    return edges
def partitions(n,edges,K):
    if edges is None:return
    xs=list(product(range(3),repeat=n))
    prior=[[j for j in range(i) if (xs[j],x) in edges] for i,x in enumerate(xs)]
    labels=[]
    def search(i,count):
        if i==len(xs):
            yield dict(zip(xs,labels));return
        banned={labels[j] for j in prior[i]}
        for c in range(min(count+1,K)):
            if c in banned:continue
            labels.append(c)
            yield from search(i+1,max(count,c+1))
            labels.pop()
    yield from search(0,0)
