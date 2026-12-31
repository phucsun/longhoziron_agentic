"""Recheck final adapter on real recorded rehearsal requests. No transport."""
from pathlib import Path
import os,json,tempfile
from types import SimpleNamespace as NS
from unittest.mock import patch
from stratus.tools.mitigation.write_history_recovery import WriteHistoryRecovery
root=Path('/tmp/guard46-rehearsal/aba-ours')
out=root/'out'
trace=list(map(json.loads,(out/'recovery_trace.jsonl').read_text().splitlines()))
uid=trace[1]['uid']
events=[]
for line in (out/'feed').open():
    if uid not in line: continue
    e=json.loads(line)
    if e.get('responseObject',{}).get('metadata',{}).get('uid')==uid and e['verb']=='patch' and 'dryRun' not in e['requestURI'] and e['stage']=='ResponseComplete':
        events.append(e)
a='system:serviceaccount:test-social-network:agent46'
b=a.replace('agent46','external46')
assert [e['user']['username'] for e in events[1:6]]==[a,b,b,a,a]
before,bad,mid,pre,verified,retry=[e['responseObject'] for e in events[:6]]
assert [s['spec']['ports'][0]['targetPort'] for s in [before,bad,mid,pre,verified,retry]]==[9999,19090,29090,19090,19090,9090]
assert pre['metadata']['resourceVersion']==verified['metadata']['resourceVersion']
os.environ.update(STRATUS_MERGE_PRINCIPAL=b,STRATUS_LITERAL_MERGE='1',STRATUS_DEDICATED_WRITER='1')
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'feed'
    f.touch()
    cfg=NS(namespace='test-social-network',audit_actor=a,audit_log_path=str(f),output_dir=tmp)
    ctl=WriteHistoryRecovery(cfg)
    ctl._kubectl=lambda *args:{'items':[before]}
    ctl._get=lambda *args:pre
    nodes=[NS()]
    rb=NS(action_stack=NS(stack=nodes,peek=lambda:nodes[0],pop=nodes.pop))
    ctl.attach_rollback(rb)
    ctl.receipts[id(nodes[0])]=(('Service','user-service',cfg.namespace),before,bad)
    f.write_text(''.join(json.dumps(e)+'\n' for e in events[1:4]))
    with patch('subprocess.run',return_value=NS(returncode=0)) as transport:
        assert 'Recovered' in rb._run('undo')
        args=transport.call_args.args[0]
        assert json.loads(args[args.index('-p')+1])==events[4]['requestObject']
result=json.loads((root/'evaluator.json').read_text())
print(json.dumps(dict(session=result['session_id'],evaluator=result['results'],source='HTTP stub, concurrent ABA',trace=trace,
    writes=[dict(id=e['auditID'],principal=e['user']['username'],rv=e['responseObject']['metadata']['resourceVersion'],ports=e['responseObject']['spec']['ports']) for e in events[:6]]),indent=2))
