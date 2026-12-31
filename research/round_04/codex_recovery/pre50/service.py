"""Live tool integration only. No benchmark or model transport."""
import json,os,sys,uuid
from types import SimpleNamespace as N
from live50 import sessions,home
from integration import install
from stratus.action_stack import ActionStack
from stratus.tools.kubectl.nl2kubectl import NL2KubectlCustomTool
from stratus.tools.mitigation.rollback_tool import RollbackTool
from stratus.runtime_guardrails import MockInferenceBackend,install_offline_mock_tokenizer
install_offline_mock_tokenizer()
install()
from stratus.crew import WriteHistoryRecovery
out=home/sys.argv[1];out.mkdir()
name='svc-'+uuid.uuid4().hex[:9]
url='https://127.0.0.1:26450/api/v1/namespaces/lab50/services'
def api(actor,verb,x=None):
 r=sessions[actor].request(verb,url+('' if verb=='POST' else '/'+name),json=x,headers={'Content-Type':'application/'+('merge-patch+json' if verb=='PATCH' else 'json')},timeout=6)
 r.raise_for_status()
 return r.json()
os.environ.update(STRATUS_LITERAL_MERGE='1',STRATUS_MOCK_RETRY45='1')
from stratus.agent.config import StratusAgentConfig
cfg=StratusAgentConfig(audit_actor='agent',audit_log_path=str(home/'feed'),namespace='lab50',output_dir=str(out),retry_wait_time=0,verify_dry_run=False,validate_rollback=False,use_rollback_stack=True)
stack=ActionStack()
assert not stack.stack
def ports(p):return {'ports':[dict(port=9090,targetPort=p)]}
base=api('observer','POST',dict(apiVersion='v1',kind='Service',metadata=dict(name=name),spec=dict(selector={'app':'a'},**ports(9999))))
cmd="kubectl patch service "+name+" -n lab50 --type=merge -p '"+json.dumps(dict(spec=ports(9090)),separators=(',',':'))+"'"
tool=NL2KubectlCustomTool(config=cfg,action_stack=stack,llm_backend=MockInferenceBackend(None,cmd))
rb=RollbackTool(action_stack=stack,config=cfg)
ctl=WriteHistoryRecovery(cfg)
ctl.attach_tool(tool);ctl.attach_rollback(rb)
def snap(label,p):
 o=api('agent','GET')
 with (out/'states.jsonl').open('a') as f:f.write(json.dumps([label,o])+'\n')
 assert o['metadata']['uid']==base['metadata']['uid'] and o['spec']['ports'][0]['targetPort']==p
 if label!='wrong':assert o['spec']['selector']['extra']=='keep'
print(tool._run('Set targetPort to 19090.'));snap('wrong',19090)
api('writer','PATCH',dict(spec=dict(selector=dict(extra='keep'))));snap('external',19090)
print(rb._run('rollback'));snap('rollback',9999)
print(tool._run('Set targetPort to 9090.'));snap('retry',9090)
