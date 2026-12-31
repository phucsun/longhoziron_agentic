"""Only interface from the coordinator: command, sensor record, or trigger bit."""
from pathlib import Path
import os,sys,json,time,subprocess,shlex,ast
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parents[3]/'.venv-pc17/official21/source/src')]
def deny(event,args):
    if event=='socket.connect':raise PermissionError('No Python network')
sys.addaudithook(deny)
from stratus.agent.config import StratusAgentConfig
from stratus.action_stack import ActionStack
from stratus.tools.kubectl.nl2kubectl import NL2KubectlCustomTool as NL
from stratus.tools.mitigation.rollback_tool import RollbackTool
from effects import Journal,normalize,compile_patch,learner20,policy
# Load only Checked, not its old test harness.
source=here.parent/'parent13/component.py'
node=next(n for n in ast.parse(source.read_text()).body if isinstance(n,ast.ClassDef) and n.name=='Checked')
exec(compile(ast.Module(body=[node],type_ignores=[]),str(source),'exec'))
arm,ns=sys.argv[1:]
use_keys=arm.endswith("K")
arm=arm.removesuffix("K")
assert arm in ('original','checked','three','direct','owner','ours')
assert subprocess.check_output(['kubectl','config','current-context'],text=True).strip()=='kind-stratus23effects'
cfg=StratusAgentConfig(namespace=ns,output_dir=os.getcwd())
stack=ActionStack()
assert not stack.stack
NL._generate_kubectl_command=lambda self,prompt:prompt
nl=NL(llm_backend=None,config=cfg,action_stack=stack)
rb=(Checked if arm=='checked' else RollbackTool)(action_stack=stack,config=cfg)
def log(kind,**data):
    with open('decisions.jsonl','a') as f:print(json.dumps(dict(t=time.time(),kind=kind,**data)),file=f)
def kube(*argv):
    p=subprocess.run(['kubectl','-n',ns,*argv,'-o','json'],text=True,capture_output=True,timeout=30)
    log('api',verb=argv[0],rc=p.returncode)
    if p.returncode:raise policy.Refusal(p.stderr[:220])
    return json.loads(p.stdout)
def slim(x):
    m=x['metadata']
    return dict(uid=m['uid'],name=m['name'],kind=x['kind'],rv=m['resourceVersion'],spec=x['spec'])
inventory=[slim(x) for x in kube('get','deployments,services')['items']]
objects={x['uid']:x for x in inventory}
from keyed import Keyed
journal=(Keyed if use_keys else Journal)(inventory)
history=learner20.train() if arm=='ours' else []
native=arm in ('original','checked')
def recover():
    if native:
        log('activated',count=len(stack.stack))
        while stack.stack:
            top=stack.peek()
            answer=rb._run('undo')
            log('undo',success=answer.startswith('Rolled back'),remaining=len(stack.stack))
            if stack.peek() is top:break
    else:
        count=sum(int(own) for rows in journal.events.values() for own,_,_ in rows)
        log('activated',count=count)
        for uid in reversed(journal.order):
            o=objects[uid]
            ref=o['kind'],o['name']
            try:
                live=slim(kube('get',*ref))
                if live['uid']!=uid:raise policy.Refusal('replaced')
                target=journal.goal(uid,live['spec'],arm,log)
                ops=compile_patch(arm,uid,live['rv'],live['spec'],target,history)
                log('plan',uid=uid,operations=ops[2:])
                if len(ops)>2:kube('patch',*ref,'--type=json','-p',json.dumps(ops))
                new=slim(kube('get',*ref))
                if new['uid']!=uid or normalize(new['spec'])!=target:raise policy.Refusal('postcondition')
                log('verified',uid=uid)
            except policy.Refusal as e:log('refused',uid=uid,error=str(e))
def ack():print('@@ready',flush=True)
ack()
for line in sys.stdin:
    msg=json.loads(line)
    if msg==1 or msg=={'scripted':'drain'}:
        recover()
        ack()
        break
    if 'command' in msg:
        parts=msg['command']
        assert parts[0] in ('set','patch','rollout','get')
        cmd=shlex.join(['kubectl',*parts,'-n',ns])
        result=nl._run(nl_query=cmd)
        log('executed',cmd=cmd,answer=result[:180],depth=len(stack.stack))
    else:
        for entry in msg['observations']:
            if not native:journal.observe(entry)
    ack()
