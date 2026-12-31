"""Post-hoc only. Check the first seven Deployment resource changes on task 2."""
from pathlib import Path
import hashlib,json,yaml
here=Path(__file__).resolve().parent
d=here.parents[3]/'.venv-pc17/official21/originaltask2'
owners={o['name']:o for o in map(json.loads,(here/'owners22.jsonl').read_text().splitlines())}
t=min(o['ts'] for o in owners.values())
rollbacks=[r for r in map(json.loads,(d/'events.jsonl').read_text().splitlines()) if r['kind']=='rollback' and r['depth'] and r['time']<t]
assert [r['depth'] for r in rollbacks]==[1,6,5,4,3,2,1]
log=(d/'raw.log').read_text(errors='replace').split('2026-12-29 02:21:45,')[0]
snapshots=sorted(f for f in (d/'output/kubectl_states').glob('state_*.yaml') if int(f.name.split('_')[1])<t)
assert len(snapshots)==len(owners)==7
for f in snapshots:
    y=yaml.safe_load(f.read_bytes())
    n=y['metadata']['name']
    o=owners.pop(n)
    x=y['spec']['template']['spec']['containers']
    assert len(x)==1 and x[0]['resources']==o['applied']=={}
    assert o['gen']==4 and y['metadata']['generation']==1
    assert o['resources']==dict(requests=dict(memory='256Mi'),limits=dict(memory='512Mi'))
    assert len(o['owners'])==1 and o['owners'][0][0] in ('kubectl-patch','kubectl-set')
    applied=[l[:23] for l in log.splitlines() if 'Applied YAML: deployment.apps/'+n+' configured' in l and l[:19]<'2026-12-29 02:21:44']
    assert len(applied)==2
    print(json.dumps(dict(name=n,before=x[0]['resources'],snapshot=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),apply_utc=applied,restored=False)))
later=[r for r in map(json.loads,(d/'events.jsonl').read_text().splitlines()) if r['kind']=='rollback' and r['depth'] and r['time']>t]
samples=[]
for line in (d/'live22.log').read_text().splitlines():
    if line.isdecimal() and len(line)==10:ts=int(line)
    elif line.startswith('text-service '):samples.append((ts,line.split()[1],line.split(None,3)[3]))
files=sorted(f for f in (d/'output/kubectl_states').glob('state_*.yaml') if int(f.name.split('_')[1])>t)
assert len(later)==len(files)==3
for f,event in zip(files,later):
    y=yaml.safe_load(f.read_bytes())
    assert y['metadata']['name']=='text-service'
    before=y['spec']['template']['spec']['containers'][0]['resources']
    assert before==dict(requests=dict(memory='256Mi'),limits=dict(memory='512Mi'))
    pre=max(s for s in samples if s[0]<event['time'])
    post=min(s for s in samples if s[0]>event['time']+1 and '512Mi' in s[2])
    assert post[0]-event['time']<22
    assert 'memory:2Gi' in pre[2] and 'memory:1Gi' in pre[2] and 'memory:256Mi' in post[2]
    print(json.dumps(dict(name='text-service',snapshot=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),before=before,pre=pre,post=post,rollback=event['time'],restored=True)))
