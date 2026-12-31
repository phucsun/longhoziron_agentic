"""Read-only local metrics. Print no raw prompts, completions, error text, credentials or logs."""
from pathlib import Path
import hashlib,json,re,sqlite3,sys
root=Path('.pilot47')
db=sqlite3.connect('file:.pilot47/batch.db?mode=ro',uri=True)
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
        assert len(state)==len(request)==len(ledger)>0 and all(x[1]=='usage' for x in state)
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
    return dict(episode=d.name,session=result.get('session_id'),success=metrics.get('success'),ttm=metrics.get('TTM'),calls=len(state),input=inp,cached=cache,output=op,cost_usd=(charge-300*cache)/1e9 if cache is not None and all(t=='usage' for _,t,c in state) else None,accounted_usd=charge/1e9,health=logs.count('Validation result:'),rollback_calls=len(re.findall(r'Using tool:\s*rollback_tool',clean)),pushes=logs.count('Pushed action onto stack:'),external=len(lines(out/'external.jsonl')),stages=stages,writes=writes)
for d in sorted(root.glob('*-*')):
    if not d.is_dir() or not (d/'episode.log').is_file():continue
    row=collect(d)
    if row['session']:
        files=[d/'episode.log',d/'evaluator.json',d/'images.json']+[p for p in (d/'out').rglob('*') if p.is_file()]
        manifest=d/'audit.sha256'
        hashes=''.join(hashlib.file_digest(f.open('rb'),'sha256').hexdigest()+'  '+str(f)+'\n' for f in sorted(files))
        if manifest.exists(): assert manifest.read_text()==hashes
        else: manifest.write_text(hashes)
    print(json.dumps(row))
