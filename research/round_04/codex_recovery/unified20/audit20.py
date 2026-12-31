"""Offline replay of decision inputs only, with audit of the two pre-handover attempts."""
import json
from collections import Counter
from analyze20 import load, here, queue
import policy
import learner20

def check():
    first=[json.loads(p.read_text()) for p in (here/'import_failure').glob('*.json')]
    assert Counter('error' in x for x in first)=={True:20,False:5}
    assert all(x['arm']=='control' for x in first if 'error' not in x)
    assert all('AttributeError' in x['error'] for x in first if 'error' in x)
    p=load('primary')
    assert set(p)==set(queue()[:67]) and set(load('tail'))==set(queue()[72:])
    with_errors=load('primary','tail','shift')
    assert not {x['namespace'] for x in first}&{x['namespace'] for x in with_errors.values()}
    training=learner20.train()
    assert len(training)==35
    print('first JSON: 20 errors and 5 controls, separate from restart')
    print('missing from restart:',queue()[67:72])
    print('training',Counter(training))
    online=[]
    total=0
    for (case,arm,i),r in sorted(with_errors.items(),key=lambda t:t[0][2]):
        if arm=='control':
            continue
        hist=training if arm in ('full','lookup','point','uncertain','online') else []
        if arm=='online':
            hist=hist+online
        trace=dict(training=len(hist))
        readers=[]
        allowed={resource.split('/')[-1] for verb,resource,_,ok in r['permissions']
                 if verb=='patch' and resource.startswith('deployments.') and ok}
        for name,k,kind,cont,_ in r['contracts']:
            ops={'recreate'} if name in allowed else set()
            if kind=='cache':
                ops.add('reload')
            readers.append(policy.Reader(name,k,kind,cont,ops))
        replies=iter(r['queries'])
        def probe(ns):
            n,v,t=next(replies)
            assert ns==[n] and r['decision']<=t<=r['finish']
            return {n:v}
        actual=learner20.choose(policy,r['before'],r['post'],r['live'],readers,probe,arm,
                                hist,trace,audit=arm=='online' and i%2==0)
        assert next(replies,None) is None and actual==(r['patch'],r['plan'])
        assert json.loads(json.dumps(trace))==r['evidence']
        if arm=='online':
            online.extend(trace['observed'])
        total+=1
    print('replayed decisions',total,'online responses',online)

if __name__=='__main__':
    check()
