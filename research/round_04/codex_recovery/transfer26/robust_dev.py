"""Exploratory only. Enumerate corrupt *sources*, not individual repeated rows."""
from itertools import combinations, product
from graph import pairs

def support(hard,blocks,nodes,k):
    assert 0<=k<=len(blocks)
    # Exactly k deletions subsume smaller deletions by monotonicity.
    result=set()
    for drop in combinations(range(len(blocks)),k):
        kept=hard+[edge for j,block in enumerate(blocks) if j not in drop for edge in block]
        result.update(pairs(kept,*nodes))
    return result

if __name__=='__main__':
    nodes=('b','r','f')
    bounds=[('b',x,0,2) for x in ['r','f']]+[('b','f',1,1)]
    n=0
    for m in range(1,5):
        for reports in product(range(3),repeat=m):
            blocks=[[('b','r',y,y)]*3 for y in reports]
            for k in range(m+1):
                ans=support(bounds,blocks,nodes,k)
                brute={(r,1) for r in range(3) if sum(y!=r for y in reports)<=k}
                assert ans==brute
                n+=1
    print(n)
    # One internally consistent wrong source, copied ten times.
    bad=[[('b','r',2,2)]*10]
    good=[('b','r',0,0)]
    for archive in (bad,bad+[good],bad+[good,good]):
        print(support(bounds,archive,nodes,0),support(bounds,archive,nodes,1))
