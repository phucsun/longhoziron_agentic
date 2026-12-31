from evaluate import *
from collections import defaultdict
X,G=prepare()
Y=[target(i) for i in range(120)]
features=defaultdict(list)
for i,w in enumerate(X):
    j=json.loads((source/f'raw/{i:03}-ours.json').read_text())
    # Last GET before recovery
    log=j['trace'][:2+3*len(w)]
    assert [t[0] for t in log]==['POST']+['PATCH','GET','PATCH']*len(w)+['GET']
    h=tuple(tuple((x,y) for x,y,_ in z) for z in j['features']['history'])
    events=tuple((op,tuple(sorted((p or {}).get('data',{}))),tuple(sorted(o.items()))) for op,p,_,_,o,_ in log)
    t=json.loads((source/f'raw/{i:03}-twin.json').read_text())
    u=int(t['meter'][0][4]['demand'])
    assert u==t['demand']
    meter=tuple(j['reads'])
    assert meter in ((),(u,))
    for name,key in dict(last=w[-1],window=tuple(w),ordered=events,temporal=(w[0],tuple((x-a,y-b) for (a,b),(x,y) in zip(w,w[1:]))),
        history=(tuple(w),h),full=(events,h),logged=(events,h,meter),meter=(tuple(w),u),allread=(events,h,u),oracle=(G[i],u)).items():
        features[name].append(key)
def stats(keys):
    d=defaultdict(Counter)
    for k,y in zip(keys,Y):d[k][y]+=1
    c=[v for v in d.values() if len(v)>1]
    print(len(d),len(c),sum(map(lambda v:sum(v.values()),c)),sum((sum(v.values())**2-sum(x*x for x in v.values()))//2 for v in c),
          round(sum(n*math.log2(sum(v.values())/n) for v in c for n in v.values())/120,4),sum(max(v.values()) for v in d.values()))
for name,keys in features.items():
    print(name,end=' ');stats(keys)
print(Counter(Y))
for i in range(120):
    if any(k==features['allread'][i] and Y[i]!=Y[j] for j,k in enumerate(features['allread'])):print('collision',i,X[i],features['allread'][i][1:],Y[i])
def pred(m):return np.array([r[m] for r in load('r4','all')]).argmax(1)
b,f=pred('bend'),pred('fixed')
for g in range(3):
    print('law',g,Counter((tuple(X[i]),int(f[i]),int(b[i]),Y[i],X[i][-1][1]==Y[i]) for i in range(120) if G[i]==g and f[i]!=b[i]))
