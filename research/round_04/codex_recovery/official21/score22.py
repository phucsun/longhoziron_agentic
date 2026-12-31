"""Validate checkpoint, trace and official outputs without touching the cluster."""
from pathlib import Path
import hashlib,json
here=Path(__file__).resolve().parent
tasks=json.loads((here/'inventory.json').read_text())['aiopslab']
seen=set()
for i,t in enumerate(tasks,1):
    run='original05' if i==1 else 'originaltask'+str(i)
    f=here/(run+'.checkpoint.json')
    if not f.exists():continue
    m=json.loads(f.read_text())
    trace=(here/(run+'.jsonl')).read_bytes()
    assert hashlib.sha256(trace).hexdigest()==m['sha256']['events.jsonl']
    records=list(map(json.loads,trace.splitlines()))
    assert records[0]['task']==t['id']==m['task'] and t['id'] not in seen
    if not m['complete']:
        print(i,'unscored')
        continue
    seen.add(t['id'])
    assert m['official']==m['evaluator']==[x['results'] for x in records if x['kind']=='official']
    assert m['evaluator']==[x['scores'] for x in records if x['kind']=='evaluated']
    assert records[-1]['kind']=='finished'
    llms=[x for x in records if x['kind']=='llm']
    assert sum(x['total_tokens'] for x in llms)==m['usage']['total_tokens']
    activation=sum(x['kind']=='rollback' and x['depth']>0 for x in records)
    assert activation==m['nonempty_rollback_calls']
    print(i,t['id'],m['official'][0],m['submission'] if m['submission'].startswith('SubmissionStatus.') else 'NO_VALID_SUBMISSION','calls',len(llms),'activation',activation,'seconds',round(m['last']-m['first'],2))
