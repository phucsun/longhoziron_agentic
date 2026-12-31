"""Only local kubectl patch. No calls to a server. Use python -I -B."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from recovery import project
base=Path(__file__).resolve().parents[1]/'stratus_audit/probe.py'
exec(compile(base.read_text().split('before=dict(')[0],str(base),'exec'))
class Checked(RollbackTool):
    # Narrow fix for single ConfigMap file nodes. No command or multipart support.
    def _apply_yaml_directly(self,raw):
        out=super()._apply_yaml_directly(raw)
        if out.startswith(('Error executing','Failed to apply')):raise RuntimeError(out)
        return out
    def _run(self,argument):
        node=self.action_stack.peek()
        out=super()._run(argument)
        if out.startswith('Error during') and node and self.action_stack.peek() is not node:
            self.action_stack.push(node)
        return out

def patch_local(obj,patch,rv,reject):
    tests=[dict(op='test',path='/metadata/'+k,value=v) for k,v in [('uid','demo-uid'),('resourceVersion',rv)]]
    ops=tests+[dict(op='replace',path='/data/'+key,value=str(value)) for key,value in patch.items()]
    if reject:raise RuntimeError('injected refusal')
    proc=subprocess.run(['kubectl','--kubeconfig=/dev/null','patch','--local=true','-f','-','--type=json','-p',json.dumps(ops),'-o','json'],input=json.dumps(obj),capture_output=True,text=True)
    if proc.returncode:raise RuntimeError(proc.stderr)
    return json.loads(proc.stdout)

class LocalRecovery(RollbackTool):
    def _run(self,argument):
        node=self.action_stack.peek()
        if node is None:return 'No more actions to rollback.'
        log,obj,rv,reject,mode=self.context
        pre,post,now,*_=log
        if mode=='three':p,c=({0:pre[0]} if now[0]==post[0] else {}),True
        else:p,c=project(log)
        try:self.result=patch_local(obj,{'ABC'[j]:v for j,v in p.items()},rv,reject)
        except RuntimeError as e:return 'error '+str(e)
        if not c:return 'partial'
        self.action_stack.pop()
        return 'accepted'
stack=ActionStack()
with tempfile.TemporaryDirectory() as tmp:
 cfg=StratusAgentConfig(output_dir=tmp,namespace='lab',validate_rollback=False)
 for l in ('L1','L2','L3','L4','L5','ambiguous','rejected','stale'):
    n={'L4':1,'L5':2,'ambiguous':1}.get(l,0)
    pre=[1]+[0]*n;post=[3]+[0]*n;now=[3]*(n+1)
    if l=='L3':now[0]=2
    sig=3 if l=='ambiguous' else 1
    log=pre,post,now,[sig]*n,[False]*n,[[(3,sig,3)] for _ in range(n)],l!='L3',l=='L1'
    def obj(v,d,rev):
        return dict(apiVersion='v1',kind='ConfigMap',metadata=dict(name='demo',namespace='lab',uid='demo-uid',resourceVersion=rev),data=dict(D=str(d),**dict(zip('ABC',map(str,v)))))
    before=obj(pre,0,'1')
    for method,cls in [('original',RollbackTool),('checked',Checked),('three',LocalRecovery),('project',LocalRecovery)]:
        calls=[];sent=[];live=before;fail=l=='rejected'
        stack.clear();tool=cls(stack,cfg)
        tool._store_resource_state=types.MethodType(_store_resource_state,tool)
        stack.push(_gen_rollback_commands(tool,'kubectl patch configmap demo -n lab',DryRunResult(result=['patched (server dry run)'])))
        live=obj(now,int(l in ['L2','L4','L5','ambiguous']),'4' if l=='stale' else '3')
        tool.context=(log,live,'3',fail,method)
        msg=tool._run('undo')
        if cls==LocalRecovery:
            assert (stack.peek() is not None)==(l in ['stale','rejected'] or (method=='project' and l=='ambiguous'))
            data=tool.result['data'] if hasattr(tool,'result') else None
        else:
            assert len(sent)==1
            assert (stack.peek() is not None)==(method=='checked' and fail)
            data=sent[0]['data']
        print(json.dumps(dict(case=l,method=method,retained=stack.peek() is not None,payload_or_local=data,report=msg.split(':')[0][:70])))
