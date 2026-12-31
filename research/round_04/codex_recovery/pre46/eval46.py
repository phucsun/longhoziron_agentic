"""Post hoc only. Replay external interventions on separate native Services."""
import json,sys,subprocess,uuid
from pathlib import Path
root=Path(sys.argv[1])
assert subprocess.check_output(['kubectl','config','current-context'],text=True).strip()=='kind-stratus45-a'
ns='twin46-'+uuid.uuid4().hex[:10]
def k(*args):
    return json.loads(subprocess.check_output(['kubectl','-n',ns,*args,'-o','json']))
if not (root/'twin').exists():
    k('create','namespace',ns)
    (root/'twin').write_text(ns)
else: ns=(root/'twin').read_text()
audit=[]
for line in (root/'feed').open():
    if '"ResponseComplete"' not in line: continue
    e=json.loads(line)
    if e.get('objectRef',{}).get('resource')=='services' and e['verb']=='patch' and 'dryRun' not in e['requestURI']:
        audit.append(e)
def project(obj):
    return {x:obj['spec'][x] for x in ('ports','selector','type')}
rows=[]
for d in sorted(root.glob('*/info')):
    info=json.loads(d.read_text())
    d=d.parent
    objs=[json.loads((d/x).read_text()) for x in ['before','bad','pre','post']]
    uid=objs[0]['metadata']['uid']
    ev=[x for x in audit if x.get('responseObject',{}).get('metadata',{}).get('uid')==uid]
    n=len(info['ids'])
    assert [x['auditID'] for x in ev[:n]]==info['ids'],d
    actors=[x['user']['username'] for x in ev]
    a='system:serviceaccount:'+info['namespace']+':agent'
    assert actors[:n]==[a]+[a if d.name.startswith('shared') else a[:-5]+'external']*(n-1)
    assert all(x==a for x in actors[n:])
    assert [project(ev[j]['responseObject']) for j in (0,n-1)]==[project(x) for x in objs[1:3]]
    if not (d/'twin').exists():
        twin=k('create','service','clusterip',d.name,'--tcp=9090:9090')
        assert project(twin)==project(objs[0])
        for x in ev[1:n]:
            twin=k('patch','svc',d.name,'--type=merge','-p',json.dumps(x['requestObject']))
        (d/'twin').write_text(json.dumps(twin))
    twin=json.loads((d/'twin').read_text())
    executed=len(ev)==n+1
    assert len(ev) in (n,n+1)
    plan=project(objs[0])
    if executed and d.name.endswith('ours'):
        events=list(map(json.loads,(d/'recovery_trace.jsonl').read_text().splitlines()))
        assert next(e for e in events if e['stage']=='recovery_plan')['operations']==ev[-1]['requestObject']
        assert events[-1]['stage']=='readback_verified'
        plan=project(ev[-1]['responseObject'])
    if executed:
        assert ev[-1]['responseStatus']['code']==200
        assert project(ev[-1]['responseObject'])==project(objs[3])
    rows.append(dict(case=d.name,uid=uid,actors=actors,audit_ids=[x['auditID'] for x in ev],
        rv=[x['responseObject']['metadata']['resourceVersion'] for x in ev],
        api=executed,consistent=plan==project(objs[3]) if executed else None,
        semantic=project(twin)==project(objs[3]),post=project(objs[3]),target=project(twin),reason=info['message']))
assert len(rows) in (4,12)
print(json.dumps(rows,indent=2))
