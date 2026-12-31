from acquire import episode,evalfn
from robust import choose
from decision import build,end
import random,json
def trial(i):
    g=random.Random(i)
    root,wrong=g.sample(range(1,5),2)
    u=[g.randint(1,4) for _ in range(g.randint(1,2))]
    h=tuple((g.randrange(8),g.choice([1,2,99])) for _ in u)
    x=episode('rep',i,root,wrong,u,h)
    v=x['v'];Q=x['archive'];read=x['answers'].__getitem__
    H,T,N,leaf,parts,_=build(root,v,u,Q)
    R={}
    for m in ['random2','model2','decision2','guard','robust','modelGuard','randomGuard']:
        if m=='robust':
            p,c,a=choose(root,v,u,Q,2,read)
        else:
            a=x['arms'][{'guard':'decision2','modelGuard':'model2','randomGuard':'random2'}.get(m,m)]['asked']
            I=tuple(range(len(H)))
            for q in a:I=parts(I,q)[read(q)]
            if m in ('guard','modelGuard','randomGuard'):
                from guard import deadline
                p,c=deadline(T,I,v)
            else:
                p,risk=leaf(I);c=not risk[0]
        z=dict(c=c,p=p,a=a)
        for label,late in [('stable',False),('late',True)]:
            y=[p.get(j,b) for j,b in enumerate(v)]
            for j,(k,d) in enumerate(h):
                if not late and d<=2:y[j+1]=evalfn(k,y[j],u[j])
            z[label]=sum(a!=b for a,b in zip(x['truth'],y))
            if c and (not late or m in ('guard','robust')):assert not z[label]
        R[m]=z
    return dict(i=i,R=R)
for i in range(960000,960480):print(json.dumps(trial(i)))
