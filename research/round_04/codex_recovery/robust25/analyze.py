from score import records
from collections import Counter
from itertools import combinations
rows=list(records())
def get(method,b,inside=True):
    return [r for r in rows if r['method']==method and r['b']==b and (not inside or r['group']!='outside')]
def totals(s):
    return tuple(sum(r[k] for r in s) for k in ('reads','ok','cert','harm'))
for m in dict.fromkeys(r['method'] for r in rows):
    pts=[totals(get(m,b)) for b in range(3)]
    blends=[(a[1]+(z[1]-a[1])*(cap-a[0])/(z[0]-a[0]),a[0],z[0]) for cap in [100] for a,z in combinations(pts,2) if a[0]<=cap<=z[0] and a[0]<z[0]]
    print(m,pts,'at100',max(blends,default='-'))
for b in [1,2]:
    for m in ('learned','guard','simple'):
        print(b,m,Counter((r['ok']-s['ok'],r['reads']-s['reads']) for r,s in zip(get(m,b),get('uniform',b))))
for g in dict.fromkeys(r['group'] for r in rows):
    print(g,*[totals([r for r in get(m,2,False) if r['group']==g]) for m in ('guard','uniform')])
