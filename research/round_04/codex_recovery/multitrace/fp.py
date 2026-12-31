from base import *
lib={s:traced(source(s)) for s in range(1300,1312)}
for (s,w,_),a,b in zip(load(),rows(F/'c5.jsonl'),rows(F/'c6.jsonl')):
 assert s==a['seed']==b['seed']
 H,_=synth(s,[visible(w)],lib);g=Cube(w,H);ix=reduce(w,H)
 draw=prior([visible(w)],s);ref=[draw() for _ in range(128)]
 new=list(obs(world(s,30000)))
 for q,u in g.pre.items():
    j=g.labels[q];e=g.E[j];k=e['writer'];x=g.states[u]
    out=[g.edge(i,j,u)[1] for i in range(len(H))]
    alt=[i for i in ix if out[i]!=out[0]]
    D,B,C0=a['truth'][str(q)]
    assert bool(alt)==bool(b['arms']['guard']['effects'][str(q)][0])
    if not alt:continue
    ys={out[i] for i in alt}
    freq=C(tuple(sorted(call(h,x,e))) for h in ref)
    inv=[]
    for i in alt:
        z=I.J(g.states[g.edge(i,j,u)[0]])
        for t in ('ord','po'):
            for r in w['s0'][t]:z[t].pop(r,None)
        inv.append(exec21.inv(z,w['s0'],[v for v in w['E'] if v['id']<=q])>0)
    print(json.dumps(dict(s=s,q=q,k=k,error=D,use=C0,raw=sum(v!=out[0] for v in out),distinct=len(alt),outputs=len(ys),prior=sum(freq[v] for v in ys),invalid=sum(inv),neutral=sum(g.run(i,(q,))[0]==g.base for i in alt),survive=sum(all(sorted(call(H[i],r,t))==y for r,t,y in new if t['writer']==k) for i in alt))))
