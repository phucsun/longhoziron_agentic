import random
from itertools import product
from model import constraints
from graph import pairs
r=random.Random(26)
n=0
for j in range(400):
    hist=[(r.choice('pq'),r.choice('ab'),r.randint(1,2),0,r.randrange(7),r.randrange(2)) for _ in range(r.randrange(7))]
    found=set()
    for vv in product(range(5),range(5),range(5),range(5),range(3),range(3)):
        val=dict(zip([('p',1),('p',2),('q',1),('q',2),'a','b'],vv))
        if all(y-e<=val[p,z]+val[b]<=y for p,b,z,d,y,e in hist):
            found.add((vv[0]+vv[4],vv[1]+vv[4]))
    assert set(pairs(*constraints(hist,'p','a',2)))==found
    n+=1
print(n)
from model import solve
import json
hist=json.loads(json.dumps([('p','b',1,0,2,0)]))
assert solve('key',('p','b',2,(3,),hist,[0,1]),lambda q:[1,3][q])==(3,3)
