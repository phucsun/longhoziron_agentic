"""No inference from system state. The native evaluator is the only source of success."""
import hashlib,json,os,re,sys,time
from pathlib import Path
def finish(d,code):
    log=(d/'episode.log').read_text(errors='replace') if (d/'episode.log').exists() else ''
    match=re.search(r'Session ID: ([a-f0-9-]{36})',log)
    sid=match[1] if match else None
    results=list((d/'lab/aiopslab/data/results').glob(sid+'*.json')) if sid else []
    score=None
    if len(results)==1:
        try:
            r=json.loads(results[0].read_text())
        except (ValueError,OSError):
            r={}
        if not isinstance(r,dict) or not isinstance(r.get('results'),dict):
            r={}
        if r.get('session_id')==sid and r.get('problem_id')=='k8s_target_port-misconfig-mitigation-1' and type(r.get('results',{}).get('success')) is bool:
            score=r['results']['success']
            if not (d/'evaluator.json').exists(): (d/'evaluator.json').write_bytes(results[0].read_bytes())
    if code in (124,137,143) or 'STRATUS hard runtime limit' in log: reason='timeout'
    elif 'max-tokens budget exhausted' in log: reason='token_limit'
    elif 'insufficient remaining batch budget' in log or 'max-usd budget' in log: reason='financial_limit'
    elif 'RBAC mismatch' in log: reason='rbac_setup_error'
    elif 'unpaired initial' in log or 'fault missing' in log: reason='invalid_environment'
    elif 'BudgetExceeded' in log: reason='budget_or_transport_error'
    elif code or not sid: reason='infrastructure_error'
    elif score is None: reason='missing_evaluator'
    elif not score: reason='agent_task_failure'
    else: reason='agent_task_success'
    record=dict(episode=d.name,session=sid,exit=code,reason=reason,success=score,
        rbac_verified='POD_RBAC_VERIFIED' in log,validation_count=log.count('Validation result:'),
        timestamp=time.time())
    tmp=d/'terminal.tmp'
    tmp.write_text(json.dumps(record,indent=2))
    tmp.replace(d/'terminal.json')
    files=[f for f in (d/'out').rglob('*') if f.is_file()]
    files.extend(f for f in [d/'terminal.json',d/'evaluator.json',d/'episode.log',d/'images.json',*results] if f.exists())
    with (d/'audit.sha256').open('w') as fp:
        for p in sorted(files):
            with p.open('rb') as src: digest=hashlib.file_digest(src,'sha256').hexdigest()
            fp.write(digest+'  '+str(p)+'\n')
    return record
if __name__=='__main__':
    if sys.argv[2]=='check':
        d=Path(sys.argv[1])
        r=json.loads((d/'terminal.json').read_text())
        if r['exit']!=0 or r['reason'] not in ('agent_task_success','agent_task_failure') or not r['rbac_verified'] or type(r['success'])!=bool:
            raise SystemExit('non-evaluable terminal; do not resume')
    else:
        print(finish(Path(sys.argv[1]),int(sys.argv[2])))
