"""Exploratory follow-up after the locked evaluation. No live queries."""
from evaluate import *
import re
from collections import defaultdict
def ceiling(rows):
    d=defaultdict(Counter)
    for k,y in rows:d[k][y]+=1
    return len(d),sum(len(v)>1 for v in d.values()),sum(max(v.values()) for v in d.values()),round(sum(n*math.log2(sum(v.values())/n) for v in d.values() for n in v.values())/len(rows),4)
def admit(x,u,n):return min(n,max(0,x-u))
D=json.load(open('info37/decisions.json'))
stats=defaultdict(list)
for u,x,n,y,_,b,f,t in D:
    trace=json.load(open(f'info37/raw/{u}-{x}.json'))['log']
    req=[r for r in trace if (r[1] or {}).get('metadata',{}).get('name','').startswith('intent-')][:n]
    msg=next((r[3] for r in req if r[2]==403),None)
    used=None if not msg else int(re.search(r'used: configmaps=(\d+)',msg)[1])-1-y
    cached=next(int(r[4]['used']['configmaps'])-1 for r in trace if r[0].endswith('/capacity') and r[4] and 'configmaps' in r[4].get('used',{}))
    for level,key in enumerate([(x,y),(x,y,n),(x,y,n,used),(x,y,n,cached)]):
        # Include all possible background loads through 4 (larger loads equivalent).
        v=[admit(2,d,k) for d,k in product(range(5),range(1,5)) if admit(x,d,k)==y and (not level or k==n) and (level<2 or key[-1] in (None,d))]
        assert t in v
        p=Counter(v).most_common(1)[0][0]
        stats[level].append((key,t,len(set(v))==1,p==t,p!=t==y))
for k,a in stats.items():print('native',k,ceiling([(r[0],r[1]) for r in a]),np.sum([r[2:] for r in a],0))
X,g=prepare()
def feasible(w,u=None):
    return {min(4,2*a+d) for a,d in product(range(5),repeat=2) if u in (None,d) and all(min(4,x*a+d)==y for x,y in w)}
z=[]
for i,w in enumerate(X):
    j=json.loads((source/f'raw/{i:03}-twin.json').read_text())
    u=int(j['meter'][0][4]['demand'])
    F=feasible(w)
    can=any(len(feasible(w,d))==1 for d in range(5))
    read=len(F)>1 and can
    post=feasible(w,u) if read else F
    assert target(i) in post
    z.append([len(F)==1,read,len(post)==1,len(feasible(w,u))==1])
print('affine pre read post always',np.sum(z,0))
R=json.load(open('info37/folds.json'))
for k in 'ABCD':
    a=[(i,p) for cell,i,_,p in R if cell==k]
    print(k,[(m,[sum(p[m]==target(i) for i,p in a if g[i]==l)*60/len(a) for l in range(3)]) for m in ('Bmap','fixed','bend','guard')])
for sched in [(2,3),(3,4),(1,0)]:
    print(sched,[sum(min(4,sched[0]*a+u)!=min(4,sched[1]*a+u) for u in range(5)) for a in range(3)])
for name,m in [('bend',5),('fixed',6)]:
    for clip in [False,True]:
        a=[(u,min(n,r[m]) if clip else r[m],y,t) for r in D for u,x,n,y,_,b,f,t in [r]]
        print(name,'clip',clip,sum(p==t for _,p,y,t in a),sum(p!=t==y for _,p,y,t in a))
for fn in ('ourstask2','ourstask3','ourstask5'):
    j=json.load(open('../official21/'+fn+'.checkpoint.json'))
    print(fn,j['events']['tool'],j['events']['rollback'])
for arm in ('ours',):
    vals=[json.loads((source/f'raw/{i:03}-{arm}.json').read_text())['reads'] for i in range(120)]
    print(arm,Counter(map(len,vals)))
# Exact paired randomization sensitivity, clustering all prefixes and both factual arms by background.
delta=[sum(int(b==t)-int(f==t) for u,x,n,y,_,b,f,t in D if u==d)/8 for d in range(4)]
print('block deltas',delta,np.quantile([np.mean(r) for r in product(delta,repeat=4)],[.025,.975]),np.mean([abs(np.dot(delta,s))>=abs(sum(delta)) for s in product([-1,1],repeat=4)]))
for m in (5,6):
    print('worst one missing background',min(sum(r[m]==r[-1] for r in D if r[0]!=u) for u in range(4)))
for level in [0,1,2]:
    out=[]
    for u,x,n,y,_,b,f,t in D:
        pred=[admit(2,d,k) for d,k in product(range(4),range(1,5)) if admit(x,d,k)==y and (not level or n==k) and (level<2 or n==y or u==d)]
        if len(set(pred))!=1:out.append((u,x,n,y))
    print('unresolved on exact experiment support',level,len(out))
for cell in 'ABCD':
    print(cell,'accuracy by demand', [sum((p['bend']==target(i))-(p['fixed']==target(i)) for k,i,l,p in R if k==cell and json.loads((source/f'raw/{i:03}-twin.json').read_text())['demand']==u) for u in range(5)])
