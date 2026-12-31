"""Read-only verification for paid episodes. No prompts, outputs or credentials."""
import json,sqlite3,re,sys,subprocess
from pathlib import Path
root=Path('.pilot48')
db=sqlite3.connect('file:.pilot48/batch.db?mode=ro',uri=True)
def lines(p):
    return list(map(json.loads,p.read_text().splitlines())) if p.exists() else []
def collect(d):
    out=d/'out'
    logs=(d/'episode.log').read_text(errors='replace')
    ledger=lines(out/'llm_requests.jsonl')
    events=lines(out/'recovery_trace.jsonl')
    request={r['request_id']:r for r in ledger}
    state=db.execute('select id,state,nano from calls where episode=?',(d.name,)).fetchall()
    charge=sum(c for _,_,c in state)
    inp=op=cache=0
    for i,t,c in state:
        if t!='usage': continue
        r=request[i]
        assert r['model']=='openai/gpt-4.1-mini-2025-04-14'
        u=r['usage']
        assert u['source']=='provider' and u['prompt_tokens']*400+u['completion_tokens']*1600==c
        inp+=u['prompt_tokens']
        op+=u['completion_tokens']
        cache=cache+u['cached_input'] if cache is not None and u.get('cached_input') is not None else None
    result=json.loads((d/'evaluator.json').read_text()) if (d/'evaluator.json').exists() else {}
    metrics=result.get('results',{})
    if result:
        assert result['problem_id']=='k8s_target_port-misconfig-mitigation-1' and result['session_id'] in logs
        pending=[i for i,t,c in state if t=='pending']
        assert {i for i,t,c in state if t=='usage'}==set(request)
        assert len(state)==len(ledger)+len(pending) and len(ledger)==len(request)>0
        assert all((out/('llm_requests.jsonl.'+i+'.pending')).is_file() for i in pending)
        assert not pending or (d.name=='r48-aba-ours' and len(pending)==1)
    writes=[]
    if (out/'feed').exists():
        for l in (out/'feed').open():
            if 'user-service' not in l:continue
            try:e=json.loads(l)
            except json.JSONDecodeError:continue
            ref=e.get('objectRef',{})
            if e.get('stage')!='ResponseComplete' or ref.get('name')!='user-service' or ref.get('resource')!='services' or e['verb'] not in ('patch','update','create') or 'dryRun' in e['requestURI']:continue
            obj=e.get('responseObject',{})
            if not obj.get('spec'):continue
            m=obj['metadata']
            writes.append(dict(time=e['stageTimestamp'],actor=e['user']['username'].split(':')[-1],uid=m['uid'],rv=m['resourceVersion'],ports=[x['targetPort'] for x in obj['spec'].get('ports',[])],extra=obj['spec'].get('selector',{}).get('extra')))
    stages=[e['stage'] for e in events]
    clean=re.sub(r'\x1b\[[0-9;]*m','',logs)
    return dict(settled=len(request),pending=len(pending),known_cost_usd=(400*inp+1600*op-300*cache)/1e9,episode=d.name,session=result.get('session_id'),success=metrics.get('success'),ttm=metrics.get('TTM'),calls=len(state),input=inp,cached=cache,output=op,cost_usd=(charge-300*cache)/1e9 if cache is not None and all(t=='usage' for _,t,c in state) else None,accounted_usd=charge/1e9,health=logs.count('Validation result:'),rollback_calls=len(re.findall(r'Using tool:\s*rollback_tool',clean)),pushes=logs.count('Pushed action onto stack:'),external=len(lines(out/'external.jsonl')),stages=stages,writes=writes)
for d in sorted(root.glob('r48-*')):
    if not d.is_dir() or not (d/'terminal.json').is_file(): continue
    subprocess.run(['sha256sum','-c','--quiet',str(d/'audit.sha256')],check=True)
    record=json.loads((d/'terminal.json').read_text())
    if not (d/'episode.log').is_file():
        print(json.dumps(record))
        continue
    r=collect(d)
    s=(d/'episode.log').read_text(errors='replace')
    clean=re.sub(r'\x1b\[[0-9;]*m','',s)
    r.update(reason=record['reason'],rbac=record['rbac_verified'],tools=clean.count('Using tool:'),empty_rollbacks=clean.count('No more actions to rollback.'),retries=max(0,r['health']-1),pod_denials=clean.count('cannot list resource "pods"'))
    assert r['success']==record['success']
    if r['session']:
        assert r['rbac'] and r['session']==record['session'] and r['calls']>0
    print(json.dumps(r))
