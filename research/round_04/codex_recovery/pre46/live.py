"""Scripted adapter test only. Run with private audit feed and explicit kind context."""
from pathlib import Path
from types import SimpleNamespace as NS
import json, os, re, subprocess as sp, sys, tempfile, time, uuid
from stratus.tools.mitigation.write_history_recovery import WriteHistoryRecovery
from stratus.tools.mitigation.rollback_tool import RollbackTool
from stratus.utils import _cleanup_kubernetes_yaml
root=Path(sys.argv[1])
os.environ["STRATUS_LITERAL_MERGE"]="1"
admin=os.environ['KUBECONFIG']
assert sp.check_output(['kubectl','config','current-context'],text=True).strip()=='kind-stratus45-a'
ns='guard46-'+uuid.uuid4().hex[:9]
def call(*args,conf=admin):
    p=sp.run(['kubectl','-n',ns,*args],env=dict(os.environ,KUBECONFIG=conf),capture_output=True,text=True,timeout=20)
    if p.returncode: raise RuntimeError(p.stderr[-400:])
    return p.stdout
call('create','namespace',ns)
call('create','role','writer','--verb=get,list,patch','--resource=services,deployments.apps,statefulsets.apps,daemonsets.apps')
tmp=tempfile.TemporaryDirectory()
for name in ['agent','external']:
    call('create','sa',name)
    call('create','rolebinding',name,'--role=writer','--serviceaccount='+ns+':'+name)
    c=json.loads(call('config','view','--minify','--raw','-o','json'))
    c['users'][0]['user']={'token':call('create','token',name,'--duration=15m').strip()}
    (Path(tmp.name)/name).write_text(json.dumps(c))
agent,ext=[str(Path(tmp.name)/x) for x in ('agent','external')]
os.environ['KUBECONFIG']=agent
actor='system:serviceaccount:'+ns+':agent'
for path,user in [(agent,actor),(ext,actor.replace(':agent',':external'))]:
    assert json.loads(call('auth','whoami','-o','json',conf=path))['status']['userInfo']['username']==user
class Stack:
    def __init__(self): self.stack=[]
    def peek(self): return self.stack[-1]
    def pop(self): return self.stack.pop()
def port(n): return {'ports':[{'port':9090,'targetPort':n}]}
def trial(label,method):
    d=root/(label+'-'+method)
    d.mkdir()
    name=d.name
    call('create','service','clusterip',name,'--tcp=9090:9090')
    def get():
        return json.loads(call('get','svc',name,'-o','json',conf=agent))
    before=get()
    uid=before['metadata']['uid']
    state=d/'snapshot'
    state.write_text(_cleanup_kubernetes_yaml(json.dumps(before)))
    shared=label.startswith('shared')
    os.environ['STRATUS_DEDICATED_WRITER']='0' if shared else '1'
    os.environ["STRATUS_MERGE_PRINCIPAL"]=actor if shared else actor.replace(":agent",":external")
    cfg=NS(namespace=ns,audit_actor=actor,audit_log_path=str(root/'feed'),output_dir=str(d))
    stack=Stack()
    node=NS(rollback=[NS(command_type='file',content=str(state))])
    ids=[]
    def write(spec,who):
        p=sp.run(['kubectl','-n',ns,'patch','service',name,'--type=merge','-p',json.dumps({'spec':spec}),'-o','json','-v=8'],text=True,capture_output=True,env=dict(os.environ,KUBECONFIG=who),check=True)
        hits=re.findall(r'(?i)audit-id[^a-z0-9-]+([0-9a-f-]{36})',p.stderr)
        ids.append(hits[-1] if hits else None)
        return json.loads(p.stdout)
    t=NS(action_stack=stack,_gen_rollback_commands=lambda *a:node,_execute_kubectl_command=lambda c:write(port(19090),agent))
    rb=NS(action_stack=stack)
    if method=='ours':
        ctl=WriteHistoryRecovery(cfg)
        ctl.attach_tool(t)
        ctl.attach_rollback(rb)
    t._gen_rollback_commands('write',None)
    bad=t._execute_kubectl_command('write')
    stack.stack.append(node)
    if label=='shared-id' and method=='ours':
        assert ids[0],ids
        ctl.audit_source.bind_response(ids[0])
    updates={'alone':[],'independent':[{'selector':{'extra':'keep'}}],'aba':[port(29090),port(19090)]}.get(label,[port(29090)])
    for spec in updates: write(spec,agent if shared else ext)
    pre=get()
    time.sleep(1.4)
    if method=='ours': msg=rb._run('undo')
    else: msg=RollbackTool.model_construct()._restore_cluster_state(str(state))
    post=get()
    assert post['metadata']['uid']==uid
    for key,x in dict(before=before,bad=bad,pre=pre,post=post).items():
        (d/key).write_text(json.dumps(x))
    (d/'info').write_text(json.dumps(dict(namespace=ns,ids=ids,message=msg)))
    print(name,ids,str(msg)[:110],flush=True)
for label in ['alone','independent','same','aba','shared-none','shared-id']:
    for method in ['original','ours']:
        trial(label,method)
