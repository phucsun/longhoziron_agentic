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
# Controller observation only. No deletion or cleanup of the cluster.
k('create','deployment','lhai-demo','--image=registry.k8s.io/pause:3.10','--replicas=1')
for n in [1,2,1]:
    if n!=1 or 'started' in globals():k('scale','deployment/lhai-demo','--replicas='+str(n))
    started=time.monotonic()
    for step in range(61):
        docs=json.loads(k('get','deployment,rs,pods','-l','app=lhai-demo','-o','json'))['items']
        obs=[(d['kind'],d['metadata']['name'],d['metadata']['resourceVersion'],d.get('spec',{}).get('replicas'),d.get('status',{}).get('readyReplicas',0)) for d in docs]
        ok=any(t=='Deployment' and a==b==n for t,_,_,a,b in obs) and sum(t=='Pod' for t,*_ in obs)==n and any(t=='ReplicaSet' and a==b==n for t,_,_,a,b in obs)
        print(json.dumps(dict(desired=n,elapsed=time.monotonic()-started,objects=obs,observed=ok)),flush=True)
        if ok:break
        time.sleep(1)
    if not ok:break
