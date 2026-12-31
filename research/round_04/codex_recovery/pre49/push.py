"""Controlled replay at successful dry-run boundary, no LLM or K8s traffic."""
import json,tempfile
from pathlib import Path
from types import SimpleNamespace as N
from unittest.mock import patch
from stratus.tools.kubectl import nl2kubectl as nl
from stratus.tools.mitigation.write_history_recovery import WriteHistoryRecovery,Keyed
with tempfile.TemporaryDirectory() as d:
 for path in sorted(Path('.pilot49/dev').glob('*-semantic/evidence.json')):
    data=json.loads(path.read_text())
    for ours in (False,True):
        stack=[]
        cfg=N(audit_actor='agent',audit_log_path='.pilot49/feed',namespace='lab49',output_dir=d,verify_dry_run=False,forbid_unsafe_commands=True,use_rollback_stack=True)
        snap=Path(d)/'base'
        snap.write_text(json.dumps(data['base']))
        node=N(rollback=[N(command_type='file',content=str(snap))])
        cmd='kubectl patch deployment '+data['base']['metadata']['name']+' -p '+json.dumps(next(e['requestObject'] for e in data['events'] if e['auditID']==data['aid']))
        tool=N(action_stack=N(push=stack.append),config=cfg,_generate_kubectl_command=lambda **k:cmd,
            _check_kubectl_command=lambda c:True,_is_kubectl_command_safe=lambda c:True,
            _gen_rollback_commands=lambda *a:node,_execute_kubectl_command=lambda c:'ok')
        if ours:
            ctl=WriteHistoryRecovery(cfg)
            ctl.journal=Keyed([])
            ctl._get=lambda ref,it=iter([data['base'],data['receipt']]):next(it)
            ctl.attach_tool(tool)
        with patch.object(nl.KubeCtl,'dry_run_json_output',return_value=N(status=nl.DryRunStatus.SUCCESS,description='replay')):
            msg=nl.NL2KubectlCustomTool._run(tool,'replay')
        assert stack==[node] and (not ours or id(node) in ctl.receipts),msg
        print(path.parent.name,ours,len(stack))
