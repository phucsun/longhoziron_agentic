"""Kubectl transport confined to a fresh namespace on the #0017 kind node."""
import hashlib,json,os,subprocess,sys,time,uuid,shlex,types
from pathlib import Path
import yaml

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from policy import Reader,Refusal,decide
base=here.parents[3]/'.venv-pc17/clean/research/round_04/codex_recovery'
sys.path.insert(0,str(base/'ident12'))
from worlds import drd
from witness import evidence
src=base/'parent13/component.py'
ns={'__file__':str(src)}
exec(compile(src.read_text().split('stack=ActionStack()')[0],str(src),'exec'),ns)
cfg=base/'ident12/live.10Xve6dz/isolated.yaml'
cluster='lhai-38480e55-0'
K=['kubectl','--kubeconfig',str(cfg),'--context','kind-'+cluster,'--request-timeout=20s']
clock=time.monotonic
image='busybox:1.37.0'
imageid='sha256:6829467b9c16a1c6e24da47133fdfd63f0a297a39d39e3d642c3454b2d03ceb2'
commands={
 'env':['sleep','86400'],
 'cache':['sh','-ec','cat /input/value >/tmp/active; exec sleep 86400'],
 'follow':['sh','-ec','while true; do cat /input/value >/tmp/n; mv /tmp/n /tmp/active; sleep 1; done']}
def view(o):
    m=o['metadata']
    return dict(uid=m['uid'],rv=m['resourceVersion'],data=o['data'])
def tests(m):
    return [dict(op='test',path='/metadata/'+k,value=m[k]) for k in ('uid','resourceVersion')]
def pod_id(p):
    c=p['status']['containerStatuses'][0]
    if not c['ready'] or c['imageID']!=imageid or c['restartCount']:
        raise Refusal('unverified container')
    return (p['metadata']['uid'],c['containerID'])
def identify(p):
    c,=p['spec']['containers']
    if c['image']!=image: raise Refusal('unknown application')
    kind=next((k for k,v in commands.items() if v==c['command']),None)
    if kind=='env':
        ref=c['env'][0]['valueFrom']['configMapKeyRef']
        key=ref['key']
    elif kind in ('cache','follow'):
        ref=next(x['configMap'] for x in p['spec']['volumes'] if x['name']=='source')
        key=ref['items'][0]['key']
    else: raise Refusal('unsupported reader contract')
    if ref['name']!='demo': raise Refusal('foreign source')
    return key,kind

class Session:
    def __init__(self):
        node=subprocess.check_output(K+['get','nodes','-o','name'],text=True).strip()
        if node!='node/'+cluster+'-control-plane': raise RuntimeError(node)
        self.space='lh18-'+uuid.uuid4().hex[:12]
        self.k=K+['-n',self.space]
        self.log=dict(namespace=self.space,start=clock(),api=[],queries=[],actions=[],events=[])
        self.phase='setup'
        self.deny=False
        self.call('create','namespace',self.space)
        self.stack=ns['ActionStack']()
        self.stack.clear()
        self.deny=False
        self.watch=None
    def call(self,*a,stdin=None,check=True):
        args=list(a)
        if self.deny and self.phase=='execute' and a[0] in ('patch','apply'):
            args.append('--as=system:serviceaccount:'+self.space+':default')
        start=clock()
        p=subprocess.run(self.k+args,input=stdin,capture_output=True,text=True,timeout=35)
        self.log['api'].append([self.phase,start,clock(),args[:3] if a[0]!='apply' else ['apply'],p.returncode,p.stderr[:500]])
        if not check:return p
        p.check_returncode()
        return p.stdout
    def source(self):
        return view(json.loads(self.call('get','cm','demo','-o','json')))
    def record(self,patch,cls):
        def transport(command,input_data=None):
            a=shlex.split(command)
            if a==['kubectl','get','configmap','demo','-n',self.space,'-o','yaml']:
                return self.call('get','cm','demo','-o','yaml',check=False)
            if a[:3]!=['kubectl','apply','-f'] or len(a)!=4: raise ValueError(a)
            obj,=filter(None,yaml.safe_load_all(Path(a[3]).read_text()))
            m=obj['metadata']
            if (obj['kind'],m['namespace'],m['name'])!=('ConfigMap',self.space,'demo'):
                raise Refusal('unexpected rollback destination')
            return self.call(*a[1:],check=False)
        ns['KubeCtl'].exec_command=staticmethod(transport)
        ns['KubeCtl']._extract_namespace_from_command=staticmethod(lambda cmd:self.space)
        config=types.SimpleNamespace(namespace=self.space,output_dir=str(cfg.parent/self.space),validate_rollback=False)
        self.tool=ns[cls](self.stack,config)
        self.tool._store_resource_state=types.MethodType(ns['_store_resource_state'],self.tool)
        args=['patch','configmap','demo','--type=merge','-p',json.dumps({'data':patch})]
        dry=self.call(*args,'--dry-run=server')
        node=ns['_gen_rollback_commands'](self.tool,shlex.join(['kubectl',*args,'-n',self.space]),
                                         ns['DryRunResult'](result=[dry]))
        self.call(*args)
        self.stack.push(node)
    def inventory(self):
        limit=clock()+15
        while True:
            try:return self.snapshot()
            except Refusal:
                if clock()>=limit:raise
                time.sleep(.4)
    def snapshot(self):
        items=json.loads(self.call('get','deploy,rs,pods','-o','json'))['items']
        # Old Pods may be terminating after the replacement is already Ready.
        # Only the active cohort is a candidate, never alias two active replicas.
        items=[o for o in items if o['kind']!='Pod' or not o['metadata'].get('deletionTimestamp')]
        deps={o['metadata']['name']:o for o in items if o['kind']=='Deployment'}
        pods={p['metadata']['labels']['app']:p for p in items if p['kind']=='Pod'}
        if len(pods)!=sum(o['kind']=='Pod' for o in items) or set(pods)!=set(deps):
            raise Refusal('inventory incomplete')
        for name,d in deps.items():
            m=d['metadata']
            if evidence(d,d,items,m['uid'],m['generation'],1)!='observed_complete':
                raise Refusal('unsettled deployment')
            pod_id(pods[name])
        return deps,pods
    def value(self,p):
        _,kind=identify(p)
        cmd=['printenv','ACTIVE'] if kind=='env' else ['cat','/tmp/active']
        return self.call('exec',p['metadata']['name'],'--',*cmd).strip()
    def permitted(self,verb,resource,sub=None):
        result=self.call('auth','can-i',verb,resource,*(['--subresource='+sub] if sub else []),check=False)
        allowed=result.returncode==0 and result.stdout.strip()=='yes'
        self.log.setdefault('permissions',[]).append([verb,resource,sub,allowed])
        return allowed
    def repair(self,arm,race=None):
        self.phase='decision'
        self.log['decision']=clock()
        try:
            live=self.source()
            self.log['live']=live
            deps,pods=self.inventory()
            if arm!='control' and not self.permitted('patch','configmaps/demo'):
                raise Refusal('no authorized source patch')
            if pods and not self.permitted('create','pods',sub='exec'):
                raise Refusal('cannot inspect consumed value')
            records=[]
            for name,p in sorted(pods.items()):
                key,kind=identify(p)
                allowed={'recreate'} if self.permitted('patch','deployments.apps/'+name) else set()
                if kind=='cache':allowed.add('reload')
                if kind=='follow':allowed.add('wait')
                records.append(Reader(name,key,kind,self.previous.get(name)==pod_id(p),frozenset(allowed)))
            self.log['contracts']=[[r.name,r.key,r.kind,r.continuous,pod_id(pods[r.name])] for r in records]
            def read(n):
                val=self.value(pods[n])
                self.log['queries'].append([n,val,clock()])
                return val
            # A process lifetime bounds load time only for single-load readers.
            if arm in ('proposed','blind'):
                records=[Reader(r.name,r.key,r.kind,r.continuous and r.kind=='env',r.allowed)
                         for r in records]
            if arm in ('control','original','checked'):
                patch,plan={},{}
            else:
                patch,plan=decide(self.before,self.post,live,records,read,drd,'proposed' if arm=='incarnation' else arm)
            self.log.update(patch=patch,plan=plan)
            node=self.stack.peek()
            if race: race()
            self.phase='execute'
            if arm in ('original','checked'):
                self.log['reported']=self.tool._run('undo').startswith('Rolled back')
            elif patch:
                ops=tests(dict(uid=live['uid'],resourceVersion=live['rv']))
                for k,v in patch.items():
                    ops.append(dict(op='replace',path='/data/'+k,value=v))
                self.call('patch','cm','demo','--type=json','-p',json.dumps(ops))
            after=self.source()
            self.log['after']=after
            if after['uid']!=live['uid'] or (arm not in ('original','checked') and after['data']!=live['data']|patch):
                raise Refusal('source not verified')
            for n,op in plan.items():
                t=clock()
                if op=='recreate':
                    m=deps[n]['metadata']
                    ops=tests(m)+[dict(op='add',path='/spec/template/metadata/annotations/lh18',value=uuid.uuid4().hex)]
                    self.call('patch','deployment',n,'--type=json','-p',json.dumps(ops))
                elif op=='reload':
                    p=pods[n]
                    key,_=identify(p)
                    self.call('exec',p['metadata']['name'],'--','sh','-ec',
                              'printf %s "$1" >/tmp/new; mv /tmp/new /tmp/active','refresh',after['data'][key])
                self.log['actions'].append([n,op,t,clock()])
            self.phase='verify'
            for n,op in plan.items():
                if op=='recreate':
                    self.call('rollout','status','deployment/'+n,'--timeout=18s')
            self.log['submitted']=clock()
            # Uniform verification. Wait for projection, never for a latched mismatch.
            current,final=self.inventory()
            if set(final)!=set(pods):raise Refusal('reader set changed')
            values={}
            for n,p in final.items():
                if current[n]['metadata']['uid']!=deps[n]['metadata']['uid'] or identify(p)!=identify(pods[n]):
                    raise Refusal('consumer replaced or rewired')
                if (pod_id(p)==pod_id(pods[n])) != (plan.get(n)!='recreate'):
                    raise Refusal('unexpected incarnation')
                values[n]=self.value(p)
            for n,p in final.items():
                key,kind=identify(p)
                while kind=='follow' and values[n]!=after['data'][key] and clock()-self.log['decision']<116:
                    time.sleep(2)
                    values[n]=self.value(p)
            end=self.source()
            _,last=self.inventory()
            if end!=after or {n:pod_id(p) for n,p in last.items()}!={n:pod_id(p) for n,p in final.items()}:
                raise Refusal('verification invalidated')
            self.log['verified']=values
            obligations={}
            for r in records:
                # Identity is measured at decision time, not after recovery.
                inherited=(r.continuous and r.kind=='env'
                           and self.before['data'][r.key]==self.post['data'][r.key])
                obligations[r.name]=(self.before if inherited else end)['data'][r.key]
            self.log['obligations']=obligations
            if any(values[n]!=obligations[n] for n in final):
                raise Refusal('consumed value mismatch')
            if clock()-self.log['decision']>120: raise Refusal('deadline')
            if arm not in ('control','original','checked'):
                if node is None or self.stack.peek() is not node:raise Refusal('stack changed')
                self.stack.pop()
                self.log['certificate']=True
        except (Refusal,subprocess.CalledProcessError) as e:
            self.log['refusal']=str(e) if isinstance(e,Refusal) else e.stderr[:500]
        finally:
            self.log.update(finish=clock(),stack=len(self.stack.stack))
