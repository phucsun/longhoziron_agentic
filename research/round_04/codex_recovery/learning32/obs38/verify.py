from choose import *
from policy import value,select
train=[(d,g) for x,d,g in examples() if x==2]
test=[(d,g) for x,d,g in examples() if x==3]
paths=[p for _,p in learn(train)]
def rows(data,receipts=True,supervised=True):
    result=[]
    for d,g in data:
        opts=tuple(old(r) for r in of(d,'before'))
        free=tuple(collect(d,(),paths)[0]) if receipts else ()
        answers=tuple(map(pack,g.values())) if supervised else opts
        result.append((opts,free,answers))
    return result
for label,r in [('task',rows(train)),('unlabeled',rows(train,True,False)),('noReceipt',rows(train,False,False))]:
    for criterion in ('consistent','mode','entropy'):
        print(label,criterion,[round(value(r,z,criterion),3) for z in [(),(0,),(1,),(0,1)]],select(r,[1,1],1,criterion))
def replay(cur,goal):
    c,q=cur
    g,h=goal
    assert set(c)<=set(g)
    assert g['settings']['revision']==c['settings']['revision']=='two'
    assert all(g[k]==c[k] for k in c if k!='settings')
    return (g['settings']['mode'] if g['settings']['mode']!=c['settings']['mode'] else None,
            h if h!=q else None,[(k,g[k]) for k,_ in contract() if k in g and k not in c])
def truth_plan(cur,goal,case,raw):
    c,q=cur
    g,h=goal
    ordered=[(r[3]['metadata']['name'],r[3]['data']) for r in of(raw,'intent') if r[4]==201 and r[3]['metadata']['name'] not in c]
    assert all(g[k]==v for k,v in ordered)
    return (g['settings']['mode'] if case=='mode' else None,h if q!=h else None,ordered)
for S in [(),(0,),(1,),(0,1)]:
    z=Counter()
    for d,g in test:
        a,_=collect(d,S,paths)
        cur=state(d)
        # Cross-reference twins only after record fixed.
        m,h=[old(r) for r in of(d,'before')]
        for k,t in g.items():
            raw=json.loads(Path(f'raw/{h}-{m}-3-{k}.json').read_text())
            p=plan(cur,[*a,contract()],k)
            if p is None:z['abstain']+=1;continue
            assert replay(cur,p)==truth_plan(cur,t,k,raw)
            z['ok']+=int(p==t)
            z['changed']+=int(t!=cur)
            z['harm']+=int(p!=cur==t)
    print('test',S,dict(z))
for file in sorted(Path().glob('shift-*.json')):
    l=json.loads(file.read_text())
    e,a=[r[2] for r in l if r[0]=='PATCH']
    print(file,e['spec']['hard']==a['status']['hard'])
print('logical diversity',len({tuple((r[1],r[2],r[4]) for r in split(d)) for x,d,g in examples()}))
