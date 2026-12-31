from pathlib import Path
import json,numpy as np
from collections import defaultdict,Counter
from public import *
from shape import bank,features,fitshape,mask
from robust import bounds
V,b,f=map(np.array,json.load(open('info37/model.json')))
X,_=prepare()
V2,c=bank(X)
assert np.array_equal(V,V2)
F=features(V)
P=np.array([norm(np.ones(len(V))),f,fitshape(V,F,X)])
D=json.load(open('info37/decisions.json'))
out=[]
for u,x,n,y,copy,bend,fixed,t in D:
    w=[(x,y)]
    m=mask(V,w)
    def pred(p):return int(np.argmax(np.bincount(V[:,2],weights=p*m,minlength=5)))
    assert pred(b)==bend and pred(f)==fixed
    sc=bounds(V,P,w)
    robust=int(np.where(sc['robust']==max(sc['robust']),sc['unit'],-1).argmax())
    out.append([t,y,pred(c),bend,fixed,robust,min(n,bend)])
for k,name in enumerate(['Bmap','bend','fixed','robust','bend+count'],2):
 print(name,sum(r[k]==r[0] for r in out),sum(r[k]!=r[0]==r[1] for r in out))
