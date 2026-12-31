"""Reduce local raw checkpoints to non-prompt, credential-free paired evidence."""
from pathlib import Path
import json, re, hashlib
root=Path('/tmp/lhai45')
def stages(d):
    f=d/'recovery_trace.jsonl'
    return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []
data={}
for i in 'ab':
    base=root/i
    d=base/'try2'
    log=(base/'try2.log').read_text()
    sid=re.search(r'Session ID: ([\w-]+)',log)[1]
    result=json.loads(next((base/'lab/aiopslab/data/results').glob(sid+'*.json')).read_text())
    writes=[]
    for line in (d/'feed').open():
        if '"user-service"' not in line: continue
        r=json.loads(line)
        ref=r.get('objectRef',{})
        if ref.get('resource')!='services' or ref.get('name')!='user-service' or 'dryRun' in r['requestURI'] or r['verb'] not in ('create','patch','update'): continue
        obj=r.get('responseObject',{})
        if 'spec' not in obj: continue
        m=obj['metadata']
        writes.append(dict(time=r['stageTimestamp'],actor=r['user']['username'],uid=m['uid'],rv=m['resourceVersion'],ports=obj['spec']['ports'],selector=obj['spec']['selector'],ops=r['requestObject'] if isinstance(r.get('requestObject'),list) else None))
    writes=[w for j,w in enumerate(writes) if not j or w["rv"]!=writes[j-1]["rv"]]
    assert len({x['uid'] for x in writes})==1
    assert [x['ports'][0]['targetPort'] for x in writes]==[9090,9999,19090,9999,9090]
    requests=[json.loads(l) for l in (d/'llm_requests.jsonl').read_text().splitlines()]
    assert all(r['model']=='mock/no-network' for r in requests)
    events=stages(d)
    if i=='a':
        plan=next(e for e in events if e['stage']=='recovery_plan')
        assert plan['operations']==writes[3]['ops']
        assert next(e for e in events if e['stage']=='readback_verified')['rv']==writes[3]['rv']
        assert [e['rv'] for e in events if e['stage']=='write_receipt']==[writes[j]['rv'] for j in (2,4)]
    assert 'Exception in thread' not in log
    data[i]=dict(session=sid,task=result['problem_id'],metrics=result['results'],writes=writes,events=events,
        stack_pushes=log.count('Pushed action onto stack:'),health=re.findall('Validation result: (.*)',log),
        csv_rows=[len(Path(p).read_text().splitlines())-1 for p in re.findall('Traces data exported to: (.*csv)',log)],
        mock_hash=hashlib.sha256(json.dumps([x['output'] for x in requests]).encode()).hexdigest(),calls=len(requests))
for j in range(5):
    for key in ('ports','selector'):
        assert data['a']['writes'][j][key]==data['b']['writes'][j][key]
assert data['a']['mock_hash']==data['b']['mock_hash']
for d in sorted((root/'cases').iterdir()):
    if not d.is_dir(): continue
    case=data[d.name]=dict(events=stages(d))
    for f in d.glob('*.json'):
        x=json.loads(f.read_text())
        case[f.stem]=dict(uid=x['metadata']['uid'],rv=x['metadata']['resourceVersion'],ports=x['spec']['ports'],selector=x['spec']['selector'])
print(json.dumps(data,indent=2))
