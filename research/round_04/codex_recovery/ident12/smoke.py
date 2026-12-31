"""Scripted dry-run/undo, independent fresh namespace per trial. Never delete resources."""
from pathlib import Path
import sys,subprocess,json,time,shlex,types,os,tempfile
here=Path(__file__).resolve().parent
probe=here.parent/'validation16/replay/codex_recovery/stratus_audit/probe.py'
# Reuse the frozen loader only. Replace its mock transport below.
ns={'__file__':str(probe)}
exec(compile(probe.read_text().split('before=dict(')[0],str(probe),'exec'),ns)
if len(sys.argv)==1:
    print("offline loader OK");sys.exit()
run=Path(sys.argv[1]).resolve()
if not (run.parent==here and run.name.startswith('live.')):raise RuntimeError('wrong directory')
ctx='kind-'+(run/'name').read_text().strip()
cfg=run/'isolated.yaml'
if not ctx.startswith('kind-lhai-') or not cfg.is_file():raise RuntimeError('missing isolated config')
K=['kubectl','--kubeconfig',str(cfg),'--context',ctx,'--request-timeout=15s']
def cmd(*a):
    return subprocess.run(K+list(a),check=True,capture_output=True,text=True).stdout
if cmd('config','current-context').strip()!=ctx:raise RuntimeError('wrong context')
Stack=ns['ActionStack'];Tool=ns['RollbackTool'];KC=ns['KubeCtl']
for j,action in enumerate(['original','original','field']):
    space='lhai-'+str(j)
    cmd('create','namespace',space)
    def k(*args):return cmd('-n',space,*args)
    def get():return json.loads(k('get','cm','demo','-o','json'))
    k('create','configmap','demo','--from-literal=A=old','--from-literal=B=old')
    def transport(command,input_data=None):
        argv=shlex.split(command)
        if argv[:4]!=['kubectl','get','configmap','demo'] and argv[:3]!=['kubectl','apply','-f']:raise RuntimeError(argv)
        return subprocess.run(K+argv[1:],capture_output=True,text=True)
    KC.exec_command=staticmethod(transport)
    KC._extract_namespace_from_command=staticmethod(lambda cmd:space)
    # Real dry run for a single known resource. Identity supplied by fixture.
    stack=Stack();stack.clear()
    tool=Tool(stack,types.SimpleNamespace(output_dir=str(run/space),namespace=space,validate_rollback=False))
    tool._store_resource_state=types.MethodType(ns['_store_resource_state'],tool)
    patch=['patch','configmap','demo','--type=merge','-p',json.dumps({'data':{'A':'bad'}})]
    before=get();dry=k(*patch,'--dry-run=server')
    node=ns['_gen_rollback_commands'](tool,shlex.join(['kubectl',*patch,'-n',space]),ns['DryRunResult'](result=[dry]))
    k(*patch);stack.push(node)
    if j:k('patch','cm','demo','--type=merge','-p','{"data":{"B":"legitimate"}}')
    live=get();t=time.monotonic()
    if action=='original':msg=tool._run('undo')
    else:
        tests=[dict(op='test',path='/metadata/'+f,value=live['metadata'][f]) for f in ('uid','resourceVersion')]
        k('patch','cm','demo','--type=json','-p',json.dumps(tests+[dict(op='replace',path='/data/A',value='old')]))
        msg='patch submitted'
    end=get()
    print(json.dumps(dict(case=j,mode=action,before=before['data'],live=live['data'],end=end['data'],msg=msg,elapsed=time.monotonic()-t)),flush=True)
sys.path.insert(0,str(here))
from witness import evidence
def deployment():
    return json.loads(k('get','deployment','lhai-demo','-o','json'))
dep=json.loads(k('create','deployment','lhai-demo','--image=registry.k8s.io/pause:3.10','--replicas=1','-o','json'))
uid=dep['metadata']['uid']
for turn,n in enumerate((1,2,1)):
    if turn:
        previous=deployment()
        if previous['metadata']['uid']!=uid or previous['metadata']['generation']!=generation:raise RuntimeError('target changed')
        ops=[dict(op='test',path='/metadata/'+f,value=previous['metadata'][f]) for f in ('uid','resourceVersion')]
        ops.append(dict(op='replace',path='/spec/replicas',value=n))
        dep=json.loads(k('patch','deployment','lhai-demo','--type=json','-p',json.dumps(ops),'-o','json'))
    generation=dep['metadata']['generation'];start=time.monotonic()
    for step in range(61):
        left=deployment()
        children=json.loads(k('get','rs,pods','-l','app=lhai-demo','-o','json'))['items']
        right=deployment()
        label=evidence(left,right,children,uid,generation,n)
        summary=[dict(kind=a['kind'],uid=a['metadata']['uid'],rv=a['metadata']['resourceVersion'],gen=a['metadata'].get('generation'),observed=a.get('status',{}).get('observedGeneration'),owners=[z['uid'] for z in a['metadata'].get('ownerReferences',[])],ready=a.get('status',{}).get('readyReplicas'),desired=a.get('spec',{}).get('replicas')) for a in [left,*children,right]]
        print(json.dumps(dict(turn=turn,elapsed=time.monotonic()-start,expected_uid=uid,expected_generation=generation,n=n,label=label,objects=summary)),flush=True)
        if label!='unresolved':break
        time.sleep(1)
    if label!='observed_complete':break
