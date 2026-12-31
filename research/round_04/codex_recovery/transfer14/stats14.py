import json,sys,random,statistics
from collections import defaultdict
def load(path):
 r=defaultdict(list)
 for seed,k,m,a,b,c,l,t,p,q,f,u,d,rss in map(json.loads,open(path)):
    y=l.copy()
    for j,v in (p or {}).items():y[int(j)]=v
    harm=any(x==z!=w for x,z,w in zip(l,t,y))
    r[m,b,c,a].append((y==t,p!=None,p!=None and y!=t,harm,l!=t and y==t,l!=t,len(q),len(p or {}),sum(x!=z for x,z in zip(y,t)),u+d,rss))
 return r
r=load(sys.argv[1])
print('regime readsCap writeCap method ok cert false introduced repaired damaged reads writes loss mean_ms peakRSS_bytes_mac')
for key,v in r.items():
 print(*key,*[sum(z) for z in list(zip(*v))[:9]],round(statistics.mean(z[-2] for z in v)*1000,3),max(z[-1] for z in v))
for m in ['latest','recur','mixed','novel','hidden']:
 for a in ['independent','v13']:
    v=[(x[1]-x[2])-(y[1]-y[2]) for x,y in zip(r[m,2,3,'joint'],r[m,2,3,a])]
    s=[statistics.mean(v[i:i+4]) for i in range(0,len(v),4)]
    g=random.Random(14)
    bs=sorted(sum(g.choices(s,k=len(s)))/len(s) for _ in range(5000))
    print('delta',m,a,v.count(1),v.count(0),v.count(-1),statistics.mean(s),bs[124],bs[4874])
