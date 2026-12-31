from itertools import combinations
from shape import *
from contextlib import redirect_stdout
import io
X,g=prepare()
data={}
for i,w in enumerate(X):
    d=json.loads((source/f'raw/{i:03}-twin.json').read_text())
    if d['group'] in ['manual','react','ood']:
        data[g[i],d['demand'],tuple(d['schedule'])]=(i,w)
assert len(data)==60
def prior(a,u,inputs):
    if inputs!=(2,3):return data[a,u,inputs][1]
    name=['manual','react','ood'][a]
    j=json.loads(Path(f'../causal24/raw/{name}-{u}-2-ours.json').read_text())[6]
    return [(int(j[k][2]['data']['x']),int(j[k][2]['data']['y'])) for k in (3,6)]
def mode(v):return int(np.bincount(v).argmax())
def fit37(T):
    with redirect_stdout(io.StringIO()):
        V,c=bank(T)
        F=features(V)
        b=fitshape(V,F[:,1:],T)
    def act(w):
        y=w[-1][1]
        pairs=sum(T,[])
        best=min((abs(x-2),abs(z-y)) for x,z in pairs)
        p=dict(copy=y,source=mode([z for x,z in pairs]),retr=mode([z for x,z in pairs if (abs(x-2),abs(z-y))==best]))
        vs=[min(4,2*a+u) for a,u in product(range(5),repeat=2) if all(min(4,x*a+u)==z for x,z in w)]
        p['affine']=mode(vs)
        for k,r in [('Bmap',c),('fixed',np.exp(F.sum(1))),('bend',b)]:
            p[k]=int(predict(V,r,w).argmax()) if mask(V,w).any() else None
        p['guard']=y if len(set(z for x,z in w))==1 else p['bend']
        return p
    return act
records=[]
for a,u in product(range(3),range(5)):
    for laws in combinations(range(3),2):
        for s in [(2,3),(3,4),(1,0)]:
            T=[prior(l,d,s) for l in laws for d in range(5) if d!=u]
            assert all(len(w)==2 and all(min(4,l*x+d)==y for x,y in w) for w,(l,d) in zip(T,[(l,d) for l in laws for d in range(5) if d!=u]))
            act=fit37(T)
            for (l,d,h),(i,w) in data.items():
                if (l,d)==(a,u):records.append(['ABCDEF'[[2,3,1].index(s[0])*2+int(a not in laws)],i,laws,act(w)])
Path('info37/folds.json').open('x').write(json.dumps(records))
