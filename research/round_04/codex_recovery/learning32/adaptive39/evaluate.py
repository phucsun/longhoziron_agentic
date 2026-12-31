from core import Agent
from fit import queries
from pathlib import Path
from itertools import product
from collections import Counter
import json,time,statistics as st,math
M=json.load(open('model.json'))
def pack(o):return json.dumps(o,separators=(',',':'),sort_keys=True).encode()
def value(o):
    return (o['data'] if 'data' in o else o['spec']['selector'])['track']
def trial(f,i,values):
    data=json.loads(f.read_text())
    log=data['log']
    def rows(t):return [r for r in log if r[0]==t]
    keys=['front','back']
    goal={k:v for k,v in zip(keys,values) if v!='absent'}
    assert [r[3]['metadata']['name'] for r in rows('setup')]==list(goal)
    assert {r[2][1:]:value(r[5]) for r in rows('before')}==goal
    assert len(rows('patch'))==len(goal)
    assert {o['metadata']['name']:value(o) for o in rows('late')[0][5]['items'] if o['metadata']['name'] in keys}==dict.fromkeys(keys,'next')
    expected={k:[goal.get(k,'next'),'approved',True] for k in keys}
    actual=data['result']==expected
    assert all(r[4]==200 for r in rows('execute'))
    late=rows('late')[0][-1]
    core=sum(r[-1] for r in log if r[0] in ('create','patch','probe'))
    out={}
    for label,p in [('passive','none'),('first',M['fixed']),('second','at2'),('online','online'),('learn',M['policy']),('list','none'),('full','all'),('stack','all'),('oracle','none')]:
        a=Agent(p)
        kept=[]; reads=[]
        def spend(r):
            reads.append(r)
        if label=='list':
            r=rows('list')[0];spend(r)
            # At L3 retain all entries, no future name filtering.
            for o in r[5]['items']:
                if 'track' in o.get('data',{}) or 'track' in o.get('spec',{}).get('selector',{}):a.passive(o['metadata']['name'],value(o))
        for r in log:
            tag,_,tail,body,code,obj,ms=r
            if tag=='probe':
                a.start(tail[1:])
                if code==200:a.passive(tail[1:],value(obj))
            if tag=='create' and f.parent.name!='read':a.start(body['metadata']['name'])
            if tag=='before':
                k=tail[1:]
                take=a.ask(k)
                if take or label in ('full','stack'):
                    spend(r);a.passive(k,value(obj))
            if label=='full' and tag=='after':spend(r)
            if label=='full' and tag in ('before','after','patch','probe','create'):kept.append(r[1:6])
            if label=='stack' and tag in ('before','patch','create'):kept.append(r[1:6] if tag=='before' else r[1:4])
            if label=='passive' and tag in ('probe','create','patch'):kept.append(r[1:6])
        ok=need=changed=wrong=0
        for q in queries:
            ids=[keys[j-1] for j in q]
            g={k:v for k,v in goal.items() if k in ids}
            pred=a.plan(ids)
            if label=='oracle':
                missing=[k for k in g if k not in a.memory]
                if missing:spend(next(r for r in rows('before') if r[2][1:]==missing[0]))
                pred=g if len(missing)<=1 else None
            ok+=int(pred==g)
            need+=bool(g)
            changed+=int(bool(g) and pred==g)
            wrong+=int(pred!=None and pred!=g)
        if label=='learn':
            assert data['selected']==(pred is not None)
            if data['selected']:assert pred==data['plan']
        div=4 if label=='oracle' else 1
        out[label]=[ok,need,changed,wrong,len(reads)/div,sum(len(pack(r[5])) for r in reads)/div,
            len(pack([a.obligations,a.memory,kept])) if label!='oracle' else 0,
            sum(r[-1] for r in reads)/div,int(pred==goal)]
    perf=[int(data['selected']),int(actual and data['selected']),int(actual),int(not actual),core,late,sum(r[-1] for r in rows('execute')+rows('verify')),len(rows('probe')+rows('create')+rows('patch'))]
    return out,perf
def evaluate(folder):
    entries=[trial(Path(folder)/f'{i}.json',i,v) for i,v in enumerate(product(['absent','blue','green'],repeat=2))]
    print(folder)
    for m in entries[0][0]:
        vals=[d[m] for d,_ in entries]
        print(m,*[round(sum(x) if i<4 or i==8 else st.mean(x),3) for i,x in enumerate(zip(*vals))],min(x[0] for x in vals))
    print('physical',*[round(sum(x) if i<4 else st.mean(x),3) for i,x in enumerate(zip(*(p for d,p in entries)))])
    print('lengths',Counter(p[-1] for d,p in entries))
    for name in ('first','online','list'):
        dif=[(d['learn'][0]-d[name][0])/4 for d,p in entries]
        w=sum(v>0 for v in dif);l=sum(v<0 for v in dif)
        print(name,dif,'sign',min(1,2*sum(math.comb(w+l,k) for k in range(min(w,l)+1))/2**(w+l)))
if __name__=='__main__':
    import sys
    for folder in sys.argv[1:]:evaluate(folder)
