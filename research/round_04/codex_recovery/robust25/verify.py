from compact import compact
from policy import plan,follow
from itertools import product,combinations
n=0
universe=list(product(range(2),product(range(2),repeat=2)))
for k in range(1,9):
    for ws in combinations(universe,k):
        for skew in (0,1,5):
            weights={w:1+skew*i for i,w in enumerate(ws)}
            for b in range(3):
                tree=plan(ws,weights,b,[0,1],'guard')
                for truth in ws:
                    logs=[[],[]]
                    def read(q,i=0):
                        logs[i].append(q)
                        return truth[1][q]
                    assert follow(tree,read)==compact(ws,weights,b,[0,1],lambda q:read(q,1))
                    assert logs[0]==logs[1]
                    n+=1
print(n)
