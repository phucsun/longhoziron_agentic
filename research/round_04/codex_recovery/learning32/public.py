from pathlib import Path
import json,csv
from itertools import product,combinations_with_replacement
from collections import Counter
import numpy as np
import sys
sys.path.insert(0,str(Path('../active30').resolve()))
import active,independent
source=Path('../verify24')
def prepare():
    family={'manual':0,'react':1,'new0':0,'new1':1,'drift':0,'ood':2}
    split={int(d['i']):family[d['group']] for d in csv.DictReader((source/'metrics.csv').open()) if d['arm']=='owner'}
    X=[]
    for i in range(120):
        j=json.loads((source/f'raw/{i:03}-ours.json').read_text())['features']
        assert j['cap']==4 and j['ref']==2
        X.append([(x,y) for x,y,_ in j['rows']])
        assert all(x!=2 for x,y in X[-1])
    return X,split
def folds():
    X,s=prepare()
    for g in range(3):
        train=[X[i] for i in range(120) if s[i]!=g]
        ids=[i for i in range(120) if s[i]==g]
        yield g,train,ids,[X[i] for i in ids]
def norm(v):
    v=np.asarray(v,float)
    return v/v.sum()
def dist(ys):
    return norm(np.bincount(list(ys),minlength=5))
def fit(train):
    rows=lambda w:[(x,y,0) for x,y in w]
    B=active.transfer(active.GRAMMAR,[(rows(w),None) for w in train],4)
    # Independent generator of the same 63 programs and 25 local assignments.
    bank=[[tuple(min(4,f((x,a,u))) for x in range(5)) for a,u in product(range(5),repeat=2)]
          for f in independent.all_f]
    def fits(v,w):return all(v[x]==y for x,y in w)
    enum=[v for vs in bank if all(any(fits(v,w) for v in vs) for w in train) for v in vs]
    def predict(w):
        ws=[(v[2],v) for _,_,_,v in active.compatible(B,rows(w),4)]
        p,_=active.decide(ws,[],None,'B',4,None,budget=0,ref=2)
        yc=[v[2] for v in enum if fits(v,w)]
        assert Counter(t for t,_ in ws)==Counter(yc)
        assert p==(yc[0] if len(set(yc))==1 else None)
        affine=[tuple(min(4,x*a+u) for x in range(5)) for a,u in product(range(5),repeat=2)]
        mono=combinations_with_replacement(range(5),5)
        return dict(Bmap=dist(t for t,_ in ws),Enum=dist(yc),
                    affine=dist(v[2] for v in affine if fits(v,w)),mono=dist(v[2] for v in mono if fits(v,w)))
    return predict

def empirical(train,w):
    x,y=min(w,key=lambda t:(abs(2-t[0]),t))
    d=[b-a for window in train for i,a in window for j,b in window if j-i==2-x]
    return dict(owner=dist([w[-1][1]]),nearest=dist([y]),
                hist=dist(max(0,min(4,y+v)) for v in (d or [0])),
                marginal=dist(b for v in train for _,b in v))
