from data import *
D=list(map(json.loads,open('panel.jsonl')))
for m in ['root','modelGuard','robust']:
 for late in (False,True):
    S=[]
    for d in D:
        x=d['x'];p={0:x['root']}
        if m!='root':p={int(j):b for j,b in d['R'][m]['p'].items()}
        cost=1;y=x['v'].copy();y[0]=x['root']
        def err():return sum(a!=b for a,b in zip(y,x['truth']))
        before=err();ops=0
        for j,(k,t) in enumerate(x['hidden']):
            if not late and t<=2:
                b=evalfn(k,y[j],x['u'][j]);ops+=b!=y[j+1];y[j+1]=b
        before_patch=err()
        for j,b in p.items():
            cost+=y[j]!=b;y[j]=b
        S.append((not err(),before,before_patch,err(),cost,cost+ops))
    print(m,late,*map(sum,zip(*S)))
