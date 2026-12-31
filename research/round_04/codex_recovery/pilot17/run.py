"""Run from a verified LF copy with python -I -B run.py ../ident12/live.X L1 L2 stale rbac C."""
import hashlib, json, re, shlex, subprocess, sys, time, types, uuid
from pathlib import Path
import yaml

here = Path(__file__).resolve().parent
base = here.parent
run = Path(sys.argv[1]).resolve()
if run.parent != base/'ident12' or not run.name.startswith('live.'):
    raise ValueError('expected fresh kind run directory')
name = (run/'name').read_text().strip()
if not re.fullmatch('lhai-[0-9a-f]{8}-[0-9a-f]', name):
    raise ValueError(name)
ctx = 'kind-'+name
K = ['kubectl','--kubeconfig',str(run/'isolated.yaml'),'--request-timeout=20s']
if subprocess.check_output(K+['config','current-context'],text=True).strip()!=ctx:
    raise ValueError(ctx)
K += ['--context',ctx]
if subprocess.check_output(K+['get','nodes','-o','name'],text=True).strip()!='node/'+name+'-control-plane':
    raise ValueError('unexpected cluster')
sys.path.insert(0,str(base/'transfer14'))
import adapter
from witness import evidence
src = base/'parent13/component.py'
ns = {'__file__':str(src)}
exec(compile(src.read_text().split('stack=ActionStack()')[0],str(src),'exec'),ns)
KC = ns['KubeCtl']
def digest(case):
    doc = 'diagnostic.md' if case in ('saved','late','readonly','denied') else 'design.md'
    return hashlib.sha256((here/doc).read_bytes()).hexdigest()
rid = uuid.uuid4().hex[:8]
arms = ['control','original','checked','three','root_wait','adapter']

def view(obj):
    m = obj['metadata']
    return dict(uid=m['uid'],rv=m['resourceVersion'],data=obj['data'])

def episode(case,arm,i):
    space = f'p{rid}-{case.lower()}-{arm.replace("_","")}-{i}'
    row = dict(cluster=name,namespace=space,scenario=digest(case),case=case,arm=arm,i=i,
               start=time.monotonic(),commands=[],model=None,queries=[],retries=0)
    def call(*args,deny=False,check=True,stdin=None):
        args = list(args)
        if deny:
            args.append('--as=system:serviceaccount:'+space+':default')
        p = subprocess.run(K+['-n',space]+args,text=True,input=stdin,capture_output=True)
        row['commands'].append([time.monotonic(),args if args[0]!='apply' else args[:2],
                                p.returncode,p.stderr.strip()])
        if check:
            p.check_returncode()
            return p.stdout
        return p
    def get():
        return json.loads(call('get','cm','demo','-o','json'))
    def transport(command,input_data=None):
        a = shlex.split(command)
        if a==['kubectl','get','configmap','demo','-n',space,'-o','yaml']:
            return call('get','configmap','demo','-o','yaml',check=False)
        if a[:3]!=['kubectl','apply','-f'] or len(a)!=4:
            raise ValueError(a)
        obj, = filter(None,yaml.safe_load_all(Path(a[3]).read_text()))
        m = obj['metadata']
        if (obj['kind'],m['name'],m['namespace'])!=('ConfigMap','demo',space):
            raise ValueError('wrong resource')
        row['plan'] = obj['data']
        row['snapshot_rv'] = m.get('resourceVersion')
        p = call(*a[1:],deny=case in ('rbac','readonly','denied'),check=False)
        row.update(rc=p.returncode,response=p.stdout.strip())
        return p
    def write(obj,patch,rv,reject):
        ops = [dict(op='test',path='/metadata/'+k,value=obj['metadata'][k])
               for k in ('uid','resourceVersion')]
        ops.extend(dict(op='replace',path='/data/'+k,value=v) for k,v in patch.items())
        p = call('patch','cm','demo','--type=json','-p',json.dumps(ops),'-o','json',
                 deny=case in ('rbac','readonly','denied'),check=False)
        row['rc'] = p.returncode
        p.check_returncode()
        row['response'] = view(json.loads(p.stdout))
        return get()
    def witness():
        def dep():
            return json.loads(call('get','deploy','worker','-o','json'))
        left = dep()
        kids = json.loads(call('get','rs,pods','-l','app=worker','-o','json'))['items']
        pods = [p for p in kids if p['kind']=='Pod']
        val = None
        if len(pods)==1 and pods[0].get('status',{}).get('phase')=='Running':
            val = call('exec',pods[0]['metadata']['name'],'--','printenv','A').strip()
        right = dep()
        label = evidence(left,right,kids,uid,gen,1)
        objs = []
        for o in [left,*kids,right]:
            m,s = o['metadata'],o.get('status',{})
            objs.append(dict(kind=o['kind'],uid=m['uid'],rv=m['resourceVersion'],
                       generation=m.get('generation'),observed=s.get('observedGeneration'),
                       owners=[r['uid'] for r in m.get('ownerReferences',[])],
                       containers=[[c['imageID'],c['containerID'],c['restartCount']]
                                   for c in s.get('containerStatuses',[]) if 'containerID' in c]))
        return dict(t=time.monotonic(),label=label,A=val,objects=objs)
    # Creation must succeed before any other command in the namespace.
    call('create','namespace',space)
    call('create','cm','demo','--from-literal=A=old','--from-literal=B=old',
         *(['--save-config'] if case=='saved' else []))
    if case in ('readonly','denied'):
        call('create','role','reader','--verb=get','--resource=configmaps','--resource-name=demo')
        call('create','rolebinding','reader','--role=reader','--serviceaccount='+space+':default')
        call('get','cm','demo','--as=system:serviceaccount:'+space+':default')
    if case in ('C','late'):
        container = dict(name='reader',image='busybox:1.37.0',imagePullPolicy='Never',
                         command=['sleep','86400'],env=[dict(name='A',valueFrom=dict(
                             configMapKeyRef=dict(name='demo',key='A')))])
        labels = dict(app='worker')
        spec = dict(replicas=0,selector=dict(matchLabels=labels),template=dict(
            metadata=dict(labels=labels),spec=dict(automountServiceAccountToken=False,
            containers=[container])))
        dep = dict(apiVersion='apps/v1',kind='Deployment',metadata=dict(name='worker'),spec=spec)
        created = json.loads(call('create','-f','-','-o','json',stdin=json.dumps(dep)))
        uid = created['metadata']['uid']
        gen = created['metadata']['generation']+1
    KC.exec_command = staticmethod(transport)
    KC._extract_namespace_from_command = staticmethod(lambda command:space)
    stack = ns['ActionStack']()
    stack.clear()
    cls = ns['Checked' if arm=='checked' else 'RollbackTool']
    tool = cls(stack,types.SimpleNamespace(output_dir=str(run/space),namespace=space,validate_rollback=False))
    tool._store_resource_state = types.MethodType(ns['_store_resource_state'],tool)
    before = get()
    if arm!='control':
        args = ['patch','configmap','demo','--type=merge','-p','{"data":{"A":"bad"}}']
        dry = call(*args,'--dry-run=server')
        node = ns['_gen_rollback_commands'](tool,shlex.join(['kubectl',*args,'-n',space]),
                                             ns['DryRunResult'](result=[dry]))
        call(*args)
        stack.push(node)
    post = get()
    def change_b():
        call('patch','cm','demo','--type=merge','-p','{"data":{"B":"legitimate"}}')
    if case not in ('L1','stale'):
        change_b()
    def scale():
        call('scale','deployment/worker','--replicas=1')
        call('rollout','status','deployment/worker','--timeout=60s')
        return witness()
    if case=='C':
        row['pod_pre'] = scale()
    live = get()
    row.update(before=view(before),post=view(post),live=view(live),plan=None,rc=None,
               decision=time.monotonic())
    if arm in ('original','checked'):
        msg = tool._run('undo')
        row['reported_success'] = msg.startswith('Rolled back')
    elif arm!='control':
        if arm=='adapter':
            plan = adapter.propose(live,None,None,None,None,None,None,None,attested=False)
            row['reason'] = 'no attested writer history'
        else:
            patch = {k:v for k,v in before['data'].items() if v!=post['data'][k]
                     and (arm!='three' or post['data'][k]==live['data'][k])}
            plan = (adapter.observe(live)[0],patch)
            row['plan'] = patch
        if case=='stale':
            change_b()
            row['raced'] = view(get())
        try:
            row['reported_success'] = adapter.undo(stack,live,plan,write,{'A'})
        except subprocess.CalledProcessError:
            if case not in ('stale','rbac','readonly','denied'):
                raise
            row['reported_success'] = False
    row.update(committed=time.monotonic(),stack=len(stack.stack))
    if case=='late':
        row['pod_ready'] = scale()
    if case in ('C','late'):
        time.sleep(5)
        row['pod_end'] = witness()
    row.update(end=view(get()),finish=time.monotonic())
    print(json.dumps(row),flush=True)

for case in sys.argv[2:]:
    restricted = ['original','checked','transport']
    selected = {'stale':['transport'],'rbac':restricted,'readonly':restricted,'denied':restricted,
                'saved':arms[:4],'late':['three'],'L1':arms,'L2':arms,'C':arms}[case]
    for i in range(5):
        for arm in selected[i%len(selected):]+selected[:i%len(selected)]:
            episode(case,arm,i)
