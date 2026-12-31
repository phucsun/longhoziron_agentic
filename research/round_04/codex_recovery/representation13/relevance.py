"""Diagnostic for decision sensitivity, conditional on a fixed consistent writer table in both runs."""
from eval13 import *
def patches(models,pre,wrong,ext):
    states={ ((),()) }
    for group in models:
        states={(l+(f[token(m,(wrong,*l,*ext))],),r+(f[token(m,(pre,*r,*ext))],))
                for m,f in group for l,r in states}
    return {tuple((j,y) for j,(x,y) in enumerate(zip(l,r)) if x!=y) for l,r in states}
def maps(scope,D):
    for m,d in lookup(scope,D):
        z=set(m[1].values())-d.keys()
        for vals in product(range(3),repeat=len(z)):yield m,d|dict(zip(sorted(z),vals))
for x in map(json.loads,open('fresh.jsonl')):
    if x['regime']!='normal' or not x['R']['all']['cert']:continue
    train,D,pre,extra,Q,live,Y,t,true=create(x['i'],6)
    wrong=x['wrong'];D=[d[:3] for d in D]
    labels=[(j,q) for j,g in enumerate(Q) for q in g]
    for k in x['R']['all']['calls']:
        j,row=labels[k];D[j].append((row,Y[k]))
    groups=[list(maps(infer(a),d)) for a,d in zip(train,D)]
    base=patches(groups,pre,wrong,extra)
    assert len(base)==1
    for k in range(4):
        choices=[tuple(v if z==k else b for z,b in enumerate(extra)) for v in range(3) if v!=extra[k]]
        sets=[patches(groups,pre,wrong,e) for e in choices]
        maybe=any(P-base for P in sets);must=any(not P&base for P in sets)
        structural=any(any(j+1+k in m[0] for m,d in g) for j,g in enumerate(groups))
        assert structural or not maybe
        print(json.dumps(dict(i=x['i'],k=k,maybe=maybe,must=must,structural=structural)))
