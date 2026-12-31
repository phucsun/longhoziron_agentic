"""Isolated adapter-level tests only. Not AIOpsLab. No live Case ID in inference."""
import json,os,subprocess as sp,uuid,time,sys
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
from stratus.tools.mitigation.write_history_recovery import WriteHistoryRecovery
root=Path(sys.argv[1])
assert sp.check_output(['kubectl','config','current-context'],text=True).strip()=='kind-stratus45-a'
run=sp.run
def case(which):
    d=root/which
    d.mkdir()
    ns='case45-'+uuid.uuid4().hex[:10]
    def k(*args):
        return json.loads(run(['kubectl','-n',ns,*args,'-o','json'],text=True,capture_output=True,check=True).stdout)
    k('create','namespace',ns)
    k('create','service','clusterip','integration','--tcp=9090:9090')
    def get(tag):
        o=k('get','svc','integration')
        (d/(tag+'.json')).write_text(json.dumps(o))
        return o
    before=get('before')
    cfg=NS(namespace=ns,audit_actor='kubernetes-admin',audit_log_path=str(root/'feed'),output_dir=str(d))
    ctl=WriteHistoryRecovery(cfg)
    class Stack:
        def __init__(self):self.stack=[]
        def peek(self):return self.stack[-1]
        def pop(self):return self.stack.pop()
    stack=Stack()
    def write(port):
        return k('patch','svc','integration','--type=json','-p',json.dumps([dict(op='replace',path='/spec/ports/0/targetPort',value=port)]))
    node=NS(rollback=[NS(command_type='file',content=str(d/'before.json'))])
    t=NS(action_stack=stack,_gen_rollback_commands=lambda *a:node,_execute_kubectl_command=lambda c:write(19090))
    rb=NS(action_stack=stack)
    ctl.attach_tool(t)
    ctl.attach_rollback(rb)
    t._gen_rollback_commands('bad',None)
    t._execute_kubectl_command('bad')
    stack.stack.append(node)
    assert get('bad')['spec']['ports'][0]['targetPort']==19090
    if 'independent' in which:
        k('patch','svc','integration','--type=merge','-p','{"spec":{"selector":{"extra":"keep"}}}')
    if 'same' in which:write(29090)
    pre=get('pre')
    if which in ['same','independent']:
        read=ctl.audit_source.read
        def label():
            events=read()
            for e in events:
                if e['rv']==pre['metadata']['resourceVersion']:e['self']=False
            return events
        ctl.audit_source.read=label
    def intercept(args,*a,**kw):
        if args[1]=='patch':
            if which=='stale':k('annotate','service','integration','concurrent=yes')
            if which=='denied':args=args+['--as=system:serviceaccount:'+ns+':default']
        return run(args,*a,**kw)
    time.sleep(2)
    with patch.object(sp,'run',intercept):
        result=rb._run('undo')
    post=get('post')
    assert before['metadata']['uid']==post['metadata']['uid']
    print(which,post['spec']['ports'][0]['targetPort'],post['spec']['selector'].get('extra'),len(stack.stack),result[:170],flush=True)
for label in ['plain','independent','same','stale','denied','shared-independent','shared-same']:
    case(label)
