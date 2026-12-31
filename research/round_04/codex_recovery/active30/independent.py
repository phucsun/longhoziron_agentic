"""Independent verification. No collector, solver, grammar, adapter or fixture imports."""
from itertools import combinations,product
from operator import add,mul
from pathlib import Path
from collections import Counter
from functools import lru_cache
from fractions import Fraction
import csv,json,re

def formulas():
    for i in range(3):
        yield lambda t,i=i:t[i]
    for i,j in combinations(range(3),2):
        for f in (min,add,mul,max):
            yield lambda t,f=f,i=i,j=j:f(t[i],t[j])
            for g in (min,add,mul,max):
                yield lambda t,f=f,g=g,i=i,j=j:g(f(t[i],t[j]),t[3-i-j])

all_f=tuple(formulas())

def actual(name,a,u,x):
    scaled=sum(a for _ in range(x))
    if name=='sum':z=scaled+u
    elif name=='peak':z=u if scaled<u else scaled
    elif name=='reverse':z=a+sum(u for _ in range(x))
    elif name=='interaction':z=scaled+len(set(range(x)) & set(range(u)))
    elif name=='outside':z=u if x in (0,1) else u+a
    else:raise ValueError(name)
    return min(z,6)

@lru_cache(None)
def vectors(f):
    return [tuple(min(6,f((x,a,u))) for x in range(7))+(u,)
            for a,u in product(range(7),repeat=2)]

def matches(v,rows):
    return all(y-e<=v[x]<=y+e for x,y,e in rows)

def one_answer(ws,q,z,err,r):
    return {v[r] for v in ws if abs(v[q]-z)<=err}

def test_panel():
    seen=set()
    table=[]
    for line in open('confirmation.jsonl'):
        j=json.loads(line)
        c=j['case']
        name=c['group']
        assert (name,c['block']) not in seen
        seen.add((name,c['block']))
        r=c['r']
        actuals=[actual(c['kind'],c['a'],c['u'],x) for x in range(7)]+[c['u']]
        assert matches(actuals,c['rows'])
        assert r not in c['allowed']
        assert all(abs(actuals[x]-c['answers'][str(x)])<=(0 if x==7 else c['error']) for x in range(8))
        fits=[f for f in all_f if all(any(matches(v,rows) and v[7]==d for v in vectors(f))
                                      for rows,d in c['history'])]
        W=[v for f in fits for v in vectors(f) if matches(v,c['rows'])]
        U=[v for f in all_f for v in vectors(f) if matches(v,c['rows'])]
        goal=actuals[r]
        rec=j['decisions']
        for method,d in rec.items():
            q=d['q']
            if q is not None:
                assert q in c['allowed'] and d['answer']==c['answers'][str(q)]
            if method=='oracle':
                ws=[v for a,u in product(range(7),repeat=2)
                    if matches(v:=tuple(actual(c['kind'],a,u,x) for x in range(7))+(u,),c['rows'])]
            elif method=='synthesis':continue
            else:ws=U if method=='A' else W
            assert len(ws)==d['worlds'] and sorted({v[r] for v in ws})==d['actions']
            end={v[r] for v in ws} if q is None else one_answer(ws,q,d['answer'],0 if q==7 else c['error'],r)
            assert sorted(end)==d['end']
            assert (next(iter(end)) if len(end)==1 else None)==d['plan']
        # Enumerate all one-query outcome blocks using rational arithmetic.
        scores={}
        for q in c['allowed']:
            error=0 if q==7 else c['error']
            groups={}
            for z in range(7):
                groups[z]=one_answer(W,q,z,error,r)
            scores[q]=sum(Fraction(sum(len(groups[z])==1 for z in range(max(0,v[q]-error),min(6,v[q]+error)+1)),
                                   min(6,v[q]+error)-max(0,v[q]-error)+1) for v in W)
        B=rec['B']
        q=B['q']
        if len(B['actions'])>1:
            assert scores.get(q,0)==max(scores.values(),default=0)
        # Exploratory safety screen after the frozen action. Do not acquire any new evidence.
        broad={v[r] for v in U} if q is None else one_answer(U,q,B['answer'],0 if q==7 else c['error'],r)
        safe=B['plan'] if len(broad)==1 else None
        table.append(dict(i=j['i'],group=name,truth=goal,plan=B['plan'],q=q,
            guarded=safe,ok=int(safe==goal),wrong=int(safe is not None and safe!=goal),
            retained=int(tuple(actuals) in W),outside=int(tuple(actuals) not in U),
            contradiction=int(not B['end']),extras=len(broad)))
    assert len(seen)==96
    print('96 independent targets, version sets, all query masks and B acquisition scores OK')
    print('guard',sum(v['ok'] for v in table),sum(v['wrong'] for v in table),
          'uncovered',sum(1-v['retained'] for v in table),'outside',sum(v['outside'] for v in table))
    with open('guard.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(table[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(table)

def test_native():
    training=json.load(open('native/training.json'))
    histories=training['result']
    events=Counter()
    def check(trace):
        for ns,verb,path,body,status,out,t in trace:
            assert ns.startswith('ev30-') and status in (200,201,403)
            events[verb,path.split('/')[0]]+=1
            if status==403:assert path.startswith('pods') and 'exceeded quota' in out['message']
            if verb=='POST' and path.startswith('pods'):
                assert body['spec']['schedulingGates'] and not body['spec']['automountServiceAccountToken']
                if out['kind']=='Pod':assert out['spec']['schedulingGates'] and not out['spec'].get('nodeName')
    check(training['trace'])
    def read(f,a,u,c,x):
        y=f((x,a,u))
        return y if y>c else 0
    fits=[f for f in all_f if all(any(all(read(f,a,u,c,x)==y for x,y in rows)
          for a in range(1,5)) for u,c,rows in histories)]
    assert len(fits)==1 and all(fits[0]((x,a,u))==max(x*a,u)
                for x,a,u in product(range(1,7),range(1,5),range(1,7)))
    totals=Counter()
    for i in range(6):
        record=json.load(open(f'native/{i}.json'))
        check(record['trace'])
        v=record['result']
        a,u,c,r=v['settings']
        goal=int(max(a*r,u)<=c)
        assert v['final']==v['twin'] and goal==v['allowed']==len(v['final']['pods'])
        assert v['final']['intent']==dict(count=str(r),tag='new')
        assert v['incident']==6*a
        assert v['decision']['plan']==goal
        for m,d in dict(v['controls'],B=v['decision']).items():
            totals[m,'ok']+=int(d['plan']==goal)
            totals[m,'cost']+=d['cost']
        for key,pool in [('A_full',all_f),('B_full',fits)]:
            candidates={int(read(f,j,u,c,r)==0) for j in range(1,5) for f in pool
                        if read(f,j,u,c,6)==v['incident']}
            totals[key,'ok']+=int(candidates=={goal})
        # Direct with known Kubernetes admission semantics.
        if u>c:estimate=False
        else:estimate=v['incident']*r<=6*c
        assert estimate==goal
    print('native totals',dict(totals),'HTTP',sum(events.values()),dict(events))

def test_matched():
    uids=set()
    for p in Path('matched').glob('[0-9]*.json'):
        j=json.loads(p.read_text())
        assert j['final']==j['goal'] and j['final']['tag']==1
        assert len(j['clones'])==1 and len(j['meter'])==1
        traces=[j['real'],j['twin'],j['meter'],*j['clones'],*json.load(open('matched/other-'+p.name)).values()]
        for t in traces:
            uid=t[0][2]
            assert uid not in uids
            uids.add(uid)
            prev=None
            for op,b,key,rv,v,status in t:
                assert uid==key and status in (200,201)
                if op=='PATCH':assert b['metadata']==dict(uid=uid,resourceVersion=prev)
                prev=rv
        x=j['meta']['q']
        assert int(j['clones'][0][-1][4]['x'])==x
        assert int(j['clones'][0][-1][4]['y'])==j['meta']['answer']
    print('matched copies, primary, controls and twins distinct',len(uids))

if __name__=='__main__':
    test_panel()
    test_matched()
    test_native()
