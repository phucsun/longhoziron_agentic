"""Offline component test. Run with Anaconda python -I -B. No shell or cluster."""
import time,logging
logger=logging.getLogger()
parse_text=lambda s,n:s[:n]
import ast,sys,logging,os,hashlib,tempfile,json,types,subprocess
from pathlib import Path
import yaml,pydantic
S=Path(__file__).resolve().parents[2]/'supporting/stratus/src/src/stratus'
logging.disable(logging.CRITICAL)
def select(path,names,parent=None):
    t=ast.parse((S/path).read_text())
    if parent:t=next(c for c in t.body if getattr(c,'name','')==parent)
    exec(compile(ast.Module([c for c in t.body if getattr(c,'name','') in names],[]),path,'exec'),globals())
class KubeCtl:
    @staticmethod
    def _extract_namespace_from_command(cmd):return 'lab'
    @staticmethod
    def dry_run_json_output(cmd,fmt):return types.SimpleNamespace(result=['configmap','demo'])
    @staticmethod
    def exec_command(cmd,input_data=None):
        calls.append(cmd.split()[1])
        if cmd.startswith('kubectl get '):data=yaml.safe_dump(live)
        elif cmd.startswith('kubectl apply -f '):
            sent.extend(filter(None,yaml.safe_load_all(Path(cmd.split()[-1]).read_text())))
            data='applied'
            if fail:return subprocess.CalledProcessError(1,cmd,stderr=b'rejected')
        else:raise AssertionError(cmd)
        return subprocess.CompletedProcess([],0,data,'')
select('tools/kubectl/kubectl.py',{'exec_command_result'},'KubeCtl')
KubeCtl.exec_command_result=staticmethod(exec_command_result)
select('utils.py',{'_cleanup_kubernetes_yaml'})
StratusAgentConfig=types.SimpleNamespace
class Stub:
    def __init__(self,**kwargs):pass
def inject(path,**kw):
    m=sys.modules[path]=types.ModuleType(path)
    vars(m).update(kw)
    return m
inject('crewai.tools.base_tool',BaseTool=Stub)
inject('stratus.agent.config',StratusAgentConfig=StratusAgentConfig)
inject('stratus.tools.kubectl.kubectl',KubeCtl=KubeCtl)
inject('stratus.utils',_cleanup_kubernetes_yaml=_cleanup_kubernetes_yaml)
m=inject('stratus.tools.mitigation.rollback_tool')
exec((S/'tools/mitigation/rollback_tool.py').read_text(),vars(m))
exec((S/'action_stack.py').read_text())
RollbackTool=m.RollbackTool
RollbackCommand=m.RollbackCommand
DryRunResult=types.SimpleNamespace
select('tools/kubectl/nl2kubectl.py',{'_gen_rollback_commands','_store_resource_state'},'NL2KubectlCustomTool')
before=dict(apiVersion='v1',kind='ConfigMap',metadata=dict(name='demo',namespace='lab',resourceVersion='1'),data=dict(A='old',B='old'))
stack=ActionStack()
with tempfile.TemporaryDirectory() as tmp:
 cfg=StratusAgentConfig(output_dir=tmp,namespace='lab',validate_rollback=False)
 tool=RollbackTool(stack,cfg)
 tool._store_resource_state=types.MethodType(_store_resource_state,tool)
 for external,fail in [(None,False),('B',False),('A',False),(None,True)]:
    sent=[];calls=[];live=before
    node=_gen_rollback_commands(tool,'kubectl patch configmap demo -n lab',DryRunResult(result=['patched (server dry run)']))
    stack.push(node)
    cur=dict(A='bad',B='old')
    if external:cur[external]='legitimate'
    live=dict(before,data=cur,metadata=dict(before['metadata'],resourceVersion='3'))
    result=tool._run('undo')
    assert calls==['get','apply']
    assert len(sent)==1 and sent[0]['data']==before['data'] and 'resourceVersion' not in sent[0]['metadata']
    assert stack.peek() is None and result.startswith('Rolled back')
    print(json.dumps(dict(calls=calls,external=external,reject=fail,current=cur,payload=sent[0],reported=result.split(':')[0],empty=stack.peek() is None)))
