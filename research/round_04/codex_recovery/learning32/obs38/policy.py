"""Finite precommitment. Keys contain only permitted features in completed source episodes."""
from itertools import combinations
from collections import Counter,defaultdict
from math import log2
def value(rows,S,criterion):
    # rows: optional channels, future passive record, vector of acceptable labels by future task
    groups=defaultdict(Counter)
    for optional,base,queries in rows:
        for q,a in enumerate(queries):
            groups[base,tuple(optional[j] for j in S),q][a]+=1
    if criterion=='consistent':return sum(sum(c.values()) for c in groups.values() if len(c)==1)
    if criterion=='mode':return sum(max(c.values()) for c in groups.values())
    return sum(n*log2(n/sum(c.values())) for c in groups.values() for n in c.values())
def select(rows,costs,budget,criterion='consistent'):
    feasible=[s for n in range(len(costs)+1) for s in combinations(range(len(costs)),n)
              if sum(costs[j] for j in s)<=budget]
    return max(feasible,key=lambda s:(value(rows,s,criterion),-sum(costs[j] for j in s)))
