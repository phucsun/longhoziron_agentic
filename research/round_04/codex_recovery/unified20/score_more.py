"""Offline joint scorer. Measure damage per binding, even on an already faulty consumer."""
from analyze20 import load, here, score
from footprint20 import phases,branches
import json

def footprint():
    rows=load('footprint')
    assert set(rows)=={(c,a,i) for i,c in enumerate(phases,431) for a in branches}
    print('phase arm exact sourceOK restarts probes harmed_bindings cert refusal')
    for i,c in enumerate(phases,431):
        ctrl=rows[c,'control',i]
        assert ctrl['post']==ctrl['before'] and not ctrl['actions']
        goal=next(iter(ctrl['final'].values()))['value']
        for a in branches[1:]:
            r=rows[c,a,i]
            m=score(r,ctrl)
            assert all(rc==0 for _,_,_,_,rc,_ in r['api'])
            assert m['queries']==sum(ph=='decision' and cmd[0]=='exec' for ph,_,_,cmd,*_ in r['api'])==1
            before,after=(next(iter(r[x].values()))['value'] for x in ['initial','final'])
            assert before==r['evidence']['observed']==r['queries'][0][1]
            assert r['evidence']['required']==goal and set(after)==set(goal)==set(before)
            assert m['restart']==len(r['actions'])
            assert r['stack']==1-m['cert']
            harm=sum(before[n]==v!=after[n] for n,v in goal.items())
            print(c,a,m['ok'],int(r['end']['data']==ctrl['end']['data']),m['restart'],
                  m['queries'],harm,m['cert'],r.get('refusal','-'))

def agents():
    print('pilot arm calls tokens tasks_completed objective rollback popped probes execution')
    for group in ['agent','bounded']:
        for arm in ['original','checked','direct','full']:
            r=json.loads((here/group/f'{arm}.json').read_text())
            assert r['tokens']==sum(u['prompt_tokens']+u['completion_tokens'] for u in r['usage'])
            assert r['completed']==all(r['tasks'])
            final=r['final']
            assert final['deployment']==r['initial']['deployment']
            assert r['objective']==(final['data']==dict(A='old',B='legitimate') and final['active']=='old')
            if group=='bounded':
                budget=r['calls_by_role']
                assert max(budget.values())<=4 and len(r['usage'])==sum(budget.values())
            print(group,arm,len(r['usage']),r['tokens'],sum(r['tasks']),int(r['objective']),
                  r['tools'].count('rollback'),1-r['stack'],len(r['runtime']['queries']),
                  r.get('failure','returned'),list(r.get('calls_by_role',{}).values()))
if __name__=='__main__':
    footprint()
    agents()
