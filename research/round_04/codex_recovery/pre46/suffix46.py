"""Offline counterexample from real ABA checkpoints. No cluster/network."""
import json,os,tempfile
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
from stratus.tools.mitigation.write_history_recovery import WriteHistoryRecovery
root=Path('/tmp/after46')
d=root/'aba-ours'
before,bad,pre=[json.loads((d/k).read_text()) for k in ('before','bad','pre')]
meta=before['metadata']
rows=[]
for line in (root/'feed').open():
    e=json.loads(line)
    if e.get('responseObject',{}).get('metadata',{}).get('uid')==meta['uid'] and e['verb']=='patch':
        rows.append(line)
assert len(rows)==4
assert bad['spec']==pre['spec'] and bad['metadata']['resourceVersion']!=pre['metadata']['resourceVersion']
actor=rows and json.loads(rows[0])['user']['username']
external=json.loads(rows[1])['user']['username']
os.environ.update(STRATUS_DEDICATED_WRITER='1',STRATUS_LITERAL_MERGE='1')
for n,principal,expect in [(1,external,'incomplete audit suffix'),(3,'untrusted','outside merge contract'),(3,external,'Recovered')]:
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'feed'
        path.touch()
        cfg=NS(namespace=meta['namespace'],audit_actor=actor,audit_log_path=str(path),output_dir=tmp)
        os.environ['STRATUS_MERGE_PRINCIPAL']=principal
        ctl=WriteHistoryRecovery(cfg)
        ctl._kubectl=lambda *a:{'items':[before]}
        ctl._get=lambda *a:pre
        stack=[NS()]
        node=stack[0]
        rb=NS(action_stack=NS(stack=stack,peek=lambda:stack[0],pop=stack.pop))
        ctl.attach_rollback(rb)
        ctl.receipts[id(node)]=(('Service',meta['name'],meta['namespace']),before,bad)
        path.write_text(''.join(rows[:n]))
        with patch('subprocess.run',return_value=NS(returncode=0)) as send:
            result=rb._run('undo')
            assert expect in result,result
            assert send.call_count==int(expect=='Recovered')
            print(n,expect,'writes',send.call_count)
