"""Independent scoring of saved successful HTTP events, no policy imports."""
from collections import Counter
from pathlib import Path
from statistics import median
import csv
import json

arms='owner direct24 ours passive cold envelope bounds'.split()
groups='manual react new0 new1 drift ood'.split()
seen=set()
coverage=set()
events=Counter()
records=[]
def load(name):
    return json.loads(Path('raw',name+'.json').read_text())

def check(trace):
    uid=trace[0][2]
    assert uid not in seen
    seen.add(uid)
    data={}
    prev=None
    for i,(op,payload,key,rv,actual,status) in enumerate(trace):
        events[op]+=1
        assert uid==key and status==(201 if not i else 200)
        if i==0:
            assert op=='POST'
        elif op=='GET':
            assert payload is None and rv==prev
        else:
            assert op=='PATCH' and payload['metadata']==dict(resourceVersion=prev,uid=key)
        if payload:
            data.update(payload['data'])
        assert actual==data
        prev=rv
    return {k:int(v) for k,v in data.items()}

training=[]
for a in (0,1):
    r=load(f'train-{a}')
    check(r['trace'])
    assert r['rows']==[[0,1,None],[1,1+a,None]]
    assert r['rows']==[[int(e[4]['x']),int(e[4]['y']),None] for e in r['trace'][3::3]]
    training.append(r['rows'])

for i in range(120):
    t=load(f'{i:03}-twin')
    g,u,xs,goal=t['group'],t['demand'],t['schedule'],t['goal']
    a=[0,1,0,1,0,2][groups.index(g)]
    coverage.add((g,u,tuple(xs)))
    assert check(t['trace'])==goal==dict(x=2,y=min(4,2*a+u),tag=1)
    assert check(t['meter'])==dict(demand=u)
    assert [e[0] for e in t['trace']]==['POST']+['GET','PATCH']*len(xs)+['GET']
    rows=[[x,min(4,x*a+u),None] for x in xs]
    h={'manual':[training[0]],'react':[training[1]],'drift':[training[1]]}.get(g,[])
    queries=0
    for arm in arms:
        r=load(f'{i:03}-{arm}')
        assert r['features']==dict(arm=arm,rows=rows,ref=2,history=h,cap=4)
        tr=r['trace']
        assert check(tr)==r['final']==r['initial']|r['delta']
        assert [e[0] for e in tr]==(['POST']+['PATCH','GET','PATCH']*len(xs)+['GET']
                                    +(['PATCH'] if r['delta'] else [])+['GET'])
        assert tr[0][4]==dict(x='2',y='0',tag='0')
        for j,(x,y,_) in enumerate(rows):
            assert tr[2+3*j][4]['x']==str(x)
            assert tr[3+3*j][4]==dict(x=str(x),y=str(y),tag='1')
        before,after=r['initial'],r['final']
        assert before=={k:int(v) for k,v in tr[3*len(xs)+1][4].items()}
        assert r['reads'] in ([],[u])
        if r['y'] is None:assert not r['delta']
        else:assert after==dict(x=2,y=r['y'],tag=1)
        q=len(r['reads'])
        queries+=q
        drd=r['info'].get('drd',0)
        if drd:assert r['info']['calls']==[0]*q
        records.append(dict(i=i,group=g,u=u,xs='-'.join(map(str,xs)),arm=arm,
            effect=int(before['y']!=goal['y']),observed=before['y'],target=goal['y'],plan=r['y'],
            exact=int(after==goal),harm=int(any(before[k]==goal[k]!=after[k] for k in goal)),
            tag=int(after['tag']==goal['tag']),abstain=int(r['y'] is None),reads=q,
            keys=len(r['delta']),drd=drd,gets=q+sum(e[0]=='GET' for e in tr),
            cpu_us=r['cpu']/1e3,decision_ms=r['decision']/1e6,elapsed_ms=r['elapsed']/1e6))
    assert len(t['meter'])==queries+1

assert coverage=={(g,u,xs) for g in groups for u in range(5) for xs in ((1,),(1,0),(3,),(3,4))}
assert len(list(Path('raw').glob('*.json')))==962 and len(seen)==1082
with open('metrics.csv','w',newline='') as f:
    w=csv.DictWriter(f,list(records[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(records)
print('objects',len(seen),'events',sum(events.values()),dict(events))
for label,gs in [('all',groups),('ID',groups[:4]),('drift',['drift']),('ood',['ood'])]:
    print(label,'arm',*gs,'| exact harm tag abstain reads keys drd gets median_cpu_us decision_ms elapsed_ms')
    for arm in arms:
        rs=[r for r in records if r['arm']==arm and r['group'] in gs]
        print(arm,*(sum(r['exact'] for r in rs if r['group']==g) for g in gs),'|',
              *(sum(r[k] for r in rs) for k in 'exact harm tag abstain reads keys drd gets'.split()),
              *(round(median(r[k] for r in rs),3) for k in 'cpu_us decision_ms elapsed_ms'.split()))
for a,b in [('ours','direct24'),('envelope','bounds'),('ours','owner'),('ours','cold'),('ours','passive')]:
    for gs in (groups[:4],groups[4:]):
        left,right=([r for r in records if r['arm']==arm and r['group'] in gs] for arm in (a,b))
        assert [r['i'] for r in left]==[r['i'] for r in right]
        print(a,b,gs[0],'plan/read changes',*(sum(x[k]!=y[k] for x,y in zip(left,right))
                for k in ('plan','reads')),'exact pairs',dict(Counter((x['exact'],y['exact']) for x,y in zip(left,right))))
