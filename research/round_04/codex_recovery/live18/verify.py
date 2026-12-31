"""Reproduce each proposed decision from the permitted transcript only."""
import json,sys,subprocess,tempfile,collections
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from follow import build
from score import load,score
sys.path.insert(0,str(here.parents[3]/'.venv-pc17/clean/research/round_04/codex_recovery/ident12'))
from worlds import drd

def stripped(r):
    # No case name, arm, evaluation captures, control values, fixture order,
    # namespace, future health or post-recovery state.
    return {key:r[key] for key in ('before','post','live','contracts','queries','permissions') if key in r}

def replay(data,policy,refine):
    permits={resource.split('/')[-1]:ok for verb,resource,sub,ok in data.get('permissions',[])
             if resource.startswith('deployments.')}
    readers=[]
    for name,key,kind,same,_ in data['contracts']:
        ops=set()
        if permits.get(name,True):ops.add('recreate')
        if kind=='cache':ops.add('reload')
        if kind=='follow':ops.add('wait')
        readers.append(policy.Reader(name,key,kind,same and (not refine or kind=='env'),frozenset(ops)))
    replies=iter(data['queries'])
    def answer(n):
        k,v,_=next(replies)
        assert n==k
        return v
    try:
        result=policy.decide(data['before'],data['post'],data['live'],readers,answer,drd)
    except policy.Refusal as e:
        result=str(e)
    assert next(replies,None) is None
    return result

def check(r,policy,refine):
    result=replay(stripped(r),policy,refine)
    if isinstance(result,str):
        assert r['refusal']==result and r['stack']==1 and not r.get('actions')
    else:
        assert result==(r['patch'],r['plan'])
    for n,v,t in r['queries']:
        assert r['decision']<=t<=r['finish']
        assert r['initial'][n]['value']==v
    if r.get('certificate'):
        assert r['stack']==0 and not r.get('refusal')

if __name__=='__main__':
    rows=load()
    import policy
    totals=collections.Counter()
    for (c,a,i),r in rows.items():
        if a!='proposed':continue
        # Same decision logic for proposed. The follow-up narrows the continuity premise.
        check(r,policy,c in ('hot','quiet'))
        totals[c]+=1
    print('replayed',dict(totals))
    assert len(totals)==9 and set(totals.values())=={5}
    for c in ('L2','C','cache'):
        tests=[]
        for i in range(5):
            def get(a):
                return json.loads((here/'rights'/f'{c}-{a}-{i}.json').read_text())
            r,control=get('proposed'),get('control')
            check(r,policy,True)
            assert r['permissions'][0]==['patch','configmaps/demo',None,True]
            if c!='L2':assert r['permissions'][-1][-1] is False
            if c=='C':
                assert r['refusal']=='no authorized consumer action' and r['live']==r['end']
            else:assert r['certificate'] and r['stack']==0
            tests.append(score(r,control))
        print(c,'rights: recovered, cert, false, restart, reload, external',
              *[sum(x[k] for x in tests) for k in ('ok','cert','false','restart','reload','external')])
    print('All decision transcripts reproduced without evaluation inputs')
