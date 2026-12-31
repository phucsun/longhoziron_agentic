"""One real Kubernetes trace. No model, synthetic tool results or seeded stack."""
import os,sys,subprocess as sp,json,time,shlex
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from pathlib import Path
here=Path(__file__).resolve().parent
base=here.parents[3]/'.venv-pc17/official21'
sys.path[:0]=[str(here),str(base/'source/src')]
arm,mode,rep,image=sys.argv[1:]
assert arm in ('original','ours') and mode in ('create','apply') and rep in '123'
ns=f'c22-{arm}-{mode}-{rep}'
out=Path.cwd()
assert out==base/'canonical22'/ns
assert os.environ['KUBECONFIG']==str(base/'script22.kube')
assert sp.check_output(['kubectl','config','current-context'],text=True).strip()=='kind-stratus21script22'
def block(ev,args):
    if ev=='socket.connect':raise PermissionError('No python network in scripted test')
sys.addaudithook(block)
from stratus.agent.config import StratusAgentConfig
from stratus.action_stack import ActionStack
from stratus.tools.kubectl.nl2kubectl import NL2KubectlCustomTool as NL
from stratus.tools.mitigation.rollback_tool import RollbackTool as RB
def emit(kind,**kw):
    with open('trace.jsonl','a') as f:print(json.dumps(dict(kind=kind,t=time.time(),**kw)),file=f)
def k(*args,body=None):
    return sp.run(['kubectl','-n',ns,*args],input=body,text=True,capture_output=True,timeout=150,check=True).stdout
def snap(label):
    items=json.loads(k('get','deployment/demo','service/demo','-o','json'))['items']
    objs={i['kind']:i for i in items}
    with open(label+'.json','x') as f:json.dump(objs,f)
    return objs['Deployment']['spec'],objs['Service']['spec']
def ready():
    k('rollout','status','deployment/demo','--timeout=120s')
def res(d):return d['template']['spec']['containers'][0]['resources']
def stamp(d):return d['template']['metadata'].get('annotations',{}).get('kubectl.kubernetes.io/restartedAt')
def port(s):return s['ports'][0]['targetPort']
emit('start',arm=arm,mode=mode,rep=rep,ns=ns,image=image)
k('create','namespace',ns)
labels={'app':'demo'}
meta=dict(name='demo',namespace=ns)
c=dict(name='app',image=image,imagePullPolicy='Never',resources={})
template=dict(metadata=dict(labels=labels),spec=dict(containers=[c],terminationGracePeriodSeconds=1))
dep=dict(apiVersion='apps/v1',kind='Deployment',metadata=meta,
         spec=dict(replicas=1,selector=dict(matchLabels=labels),template=template))
svc=dict(apiVersion='v1',kind='Service',metadata=meta,
         spec=dict(selector=labels,sessionAffinity='None',ports=[dict(name='http',port=8080,targetPort=8080)]))
for manifest in (dep,svc):k(mode,'-f','-',body=json.dumps(manifest))
ready()
d,s=snap('before')
assert res(d)=={} and not stamp(d) and port(s)==8080 and d['replicas']==1 and s['sessionAffinity']=='None'
stack=ActionStack()
assert not stack.stack
cfg=StratusAgentConfig(namespace=ns,output_dir=str(out))
NL._generate_kubectl_command=lambda self,prompt:prompt
if arm=='ours':
    import canonical22 as ours22
    ours22.install(NL,RB,emit)
nl=NL(llm_backend=None,config=cfg,action_stack=stack)
rb=RB(action_stack=stack,config=cfg)
commands=[
 ['set','resources','deployment/demo','--limits=memory=512Mi','--requests=memory=256Mi'],
 ['rollout','restart','deployment/demo'],
 ['patch','service/demo','--type=json','-p',json.dumps([dict(op='replace',path='/spec/ports/0/targetPort',value=9999)])]]
for i,cmd in enumerate(commands):
    command=shlex.join(['kubectl',*cmd,'-n',ns])
    result=nl._run(nl_query=command)
    emit('action',command=command,result=result,depth=len(stack.stack))
    ready()
    d,s=snap('action'+str(i))
    assert res(d)==dict(limits=dict(memory='512Mi'),requests=dict(memory='256Mi'))
    if i:assert stamp(d)
    assert port(s)==(9999 if i==2 else 8080)
bar=Barrier(2)
def outside(item):
    resource,patch=item
    bar.wait(timeout=15)
    start=time.time()
    result=k('patch',resource,'--field-manager=outside','--type=merge','-p',json.dumps(dict(spec=patch)))
    return dict(kind=resource,patch=patch,start=start,end=time.time(),result=result)
with ThreadPoolExecutor(max_workers=2) as pool:
    updates=list(pool.map(outside,[('deployment/demo',dict(replicas=2)),('service/demo',dict(sessionAffinity='ClientIP'))]))
emit('outside',updates=updates)
ready()
d,s=snap('live')
assert d['replicas']==2 and s['sessionAffinity']=='ClientIP' and port(s)==9999 and stamp(d)
for i in range(3):
    if not stack.stack:break
    top=stack.peek()
    pre=len(stack.stack)
    answer=rb._run(argument='undo')
    emit('undo',depth=pre,remaining=len(stack.stack),answer=answer)
    snap('undo'+str(i))
    if stack.peek() is top:break
try:ready()
except sp.CalledProcessError:emit('rollout_failed')
snap('final')
emit('finished',depth=len(stack.stack))
