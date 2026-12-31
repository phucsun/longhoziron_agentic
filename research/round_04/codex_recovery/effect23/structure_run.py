"""Coordinator and sensor relay. Only the agent subprocess chooses recovery actions."""
import json,time,hashlib,os,sys,uuid,subprocess as sp,tempfile,threading,concurrent.futures,fcntl
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
here=Path(__file__).resolve().parent
base=here.parents[3]/'.venv-pc17/official21'
work=base/'effect23'
python=base.parent/'agent19/stratus/.venv/bin/python'
os.chdir(work)
os.environ['KUBECONFIG']=str(work/'admin.kube')
lock=open('run.lock','a')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def k(ns,*args,obj=None,limit=150):
    p=sp.run(['kubectl','-n',ns,*args],capture_output=True,text=True,input=None if obj is None else json.dumps(obj),timeout=limit)
    if p.returncode:raise RuntimeError(p.stderr[:500])
    return p.stdout
assert k('default','config','current-context').strip()=='kind-stratus23effects'
assert k('default','get','nodes','-o','name').strip()=='node/stratus23effects-control-plane'
def create(ns,kind,name,version='v1',**attrs):
    return k(ns,'create','-f','-',obj=dict(apiVersion=version,kind=kind,metadata=dict(name=name,namespace=ns),**attrs))
def startup():
    ns='meter23'
    if not k(ns,'get','namespace',ns,'--ignore-not-found','-o','name'):
        k(ns,'create','ns',ns)
        create(ns,'Pod','probe',spec=dict(automountServiceAccountToken=False,containers=[dict(name='client',image='busybox:1.37.0',imagePullPolicy='Never',command=['sleep','86400'])]))
    k(ns,'wait','pod/probe','--for=condition=Ready','--timeout=90s')
def setup(ns,path):
    k(ns,'create','namespace',ns)
    create(ns,'ServiceAccount','actor')
    api='rbac.authorization.k8s.io/v1'
    create(ns,'Role','actor',api,rules=[dict(apiGroups=[group],resources=[resource],verbs=['get','list','watch','patch','update']) for group,resource in [('apps','deployments'),('','services')]]+[dict(apiGroups=['apps'],resources=['replicasets'],verbs=['get','list','delete'])])
    create(ns,'RoleBinding','actor',api,subjects=[dict(kind='ServiceAccount',name='actor',namespace=ns)],roleRef=dict(apiGroup='rbac.authorization.k8s.io',kind='Role',name='actor'))
    # Keep admin credentials and all client tokens out of the trace.
    cfg=json.loads(k(ns,'config','view','--raw','--minify','-o','json'))
    cfg['users']=[dict(name='actor',user=dict(token=k(ns,'create','token','actor','--duration=30m').strip()))]
    cfg['contexts'][0]['context'].update(user='actor',namespace=ns)
    path.write_text(json.dumps(cfg))
    labels={'app':'web'}
    container=dict(name='server',env=[dict(name='BUILD',value='stable')],image='busybox:1.37.0',imagePullPolicy='Never',command=['sh','-c','mkdir -p /www && echo alive >/www/index.html && exec httpd -f -p 8080 -h /www'],resources={},readinessProbe=dict(httpGet=dict(path='/',port=8080),periodSeconds=1,timeoutSeconds=1))
    template=dict(metadata=dict(labels=labels),spec=dict(automountServiceAccountToken=False,terminationGracePeriodSeconds=1,containers=[container]))
    create(ns,'Deployment','web','apps/v1',spec=dict(replicas=1,selector=dict(matchLabels=labels),template=template))
    create(ns,'Service','web',spec=dict(selector=labels,sessionAffinity='None',ports=[dict(name='http',port=8080,targetPort=8080)]))
def ready(ns):
    k(ns,'rollout','status','deployment/web','--timeout=100s')
def http(ip):
    for i in range(5):
        try:
            if k('meter23','exec','probe','--','wget','-q','-T','1','-O','-','http://'+ip+':8080/',limit=6).strip()=='alive':return True
        except (RuntimeError,sp.TimeoutExpired):pass
        time.sleep(.35)
    return False
def sensor(ns):
    q=sp.run(['docker','exec','stratus23effects-control-plane','grep','-F',ns,'/var/recovery-log/commits.jsonl'],capture_output=True,text=True)
    if q.returncode not in (0,1):raise RuntimeError(q.stderr)
    entries=[]
    for line in q.stdout.splitlines():
        x=json.loads(line)
        if x['stage']!='ResponseComplete' or x['objectRef'].get('namespace')!=ns:continue
        if x.get('objectRef',{}).get('subresource') or 'dryRun' in parse_qs(urlsplit(x['requestURI']).query):continue
        if not 200<=x['responseStatus']['code']<300:continue
        obj=x['responseObject']
        m=obj['metadata']
        entries.append(dict(id=x['auditID'],uid=m['uid'],rv=m['resourceVersion'],spec=obj['spec'],self=x['user']['username']=='system:serviceaccount:'+ns+':actor'))
    return entries
def record(d,file,data):
    with open(d/file,'x') as f:json.dump(data,f,sort_keys=True)
def snap(ns,d,label):
    items=json.loads(k(ns,'get','deployments,services,pods','-o','json'))['items']
    value={ob['kind']:dict(uid=ob['metadata']['uid'],spec=ob['spec']) for ob in items if ob['kind']!='Pod'}
    value['pods']=sorted(x['metadata']['uid'] for x in items if x['kind']=='Pod' and not x['metadata'].get('deletionTimestamp'))
    record(d,label+'.json',value)
    return value
def outside(ns,which):
    barrier=threading.Barrier(len(which))
    def change(n):
        ref,spec=('service/web',{'sessionAffinity':'ClientIP','sessionAffinityConfig':{'clientIP':{'timeoutSeconds':10800}}}) if n=='a' else ('deployment/web',{'replicas':n})
        if n=='port':ref,spec='service/web',[dict(op='add',path='/spec/ports/-',value=dict(name='aux',port=8081,protocol='TCP',targetPort=8080))]
        if n=='env':ref,spec='deployment/web',[dict(op='add',path='/spec/template/spec/containers/0/env/-',value=dict(name='REGION',value='east'))]
        barrier.wait(timeout=10)
        start=time.time()
        if isinstance(spec,list):k(ns,'patch',ref,'--type=json','--field-manager=outside','-p',json.dumps(spec))
        else:k(ns,'patch',ref,'--type=merge','--field-manager=outside','-p',json.dumps({'spec':spec}))
        return dict(ref=ref,start=start,end=time.time(),spec=spec)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:return list(pool.map(change,which))
def patch(ref,body):return ['patch',ref,'--type=strategic','-p',json.dumps(dict(spec=body))]
memory=dict(requests=dict(memory='32Mi'),limits=dict(memory='64Mi'))
actions=dict(M=['set','resources','deployment/web','--requests=memory=32Mi','--limits=memory=64Mi'],
 R=['rollout','restart','deployment/web'],
 G=patch('deployment/web',dict(replicas=2,template=dict(spec=dict(containers=[dict(name='server',resources=memory)])))),
 Q=patch('deployment/web',dict(replicas=4)),
 P=patch('service/web',dict(ports=[dict(port=8080,targetPort=9999)])))
actions.update(I=['get','deployment/web','-o','name'],E=['set','env','deployment/web','DEBUG=1'])
schedules={'S3':['I','M','R','P',[2,'port']],'O4':['I','G','E','R','P',[3,'a'],[2],['env']]}
def episode(d,ns,case,arm,keyfile):
    setup(ns,keyfile)
    ready(ns)
    before=snap(ns,d,'before')
    ip=before['Service']['spec']['clusterIP']
    assert http(ip)
    inbox=work/"controllers"/ns
    inbox.mkdir(parents=True)
    env=dict(KUBECONFIG=str(keyfile),HOME=str(inbox),PATH=os.environ['PATH'],TIKTOKEN_CACHE_DIR=str(base/'original05/token-cache'),OTEL_SDK_DISABLED='true',LITELLM_LOCAL_MODEL_COST_MAP='True',DO_NOT_TRACK='1',HF_HUB_OFFLINE='1',PYTHON_DOTENV_DISABLED='1')
    with open(d/'agent.log','x') as log, sp.Popen([python,'-B','-I','-u',here/'structure_agent.py',arm,ns],cwd=inbox,env=env,stdin=sp.PIPE,stdout=sp.PIPE,stderr=log,text=True) as proc:
        def request(obj=None):
            if obj is not None:
                proc.stdin.write(json.dumps(obj)+'\n')
                proc.stdin.flush()
            for line in proc.stdout:
                if line.strip()=='@@ready':return
                log.write(line)
            raise RuntimeError('agent terminated')
        request()
        external=[]
        seen=set()
        for i,op in enumerate(schedules[case]):
            if isinstance(op,list):external.extend(outside(ns,op))
            else:request({'command':actions[op]})
            ready(ns)
            snap(ns,d,'step'+str(i))
            updates=[x for x in sensor(ns) if x['id'] not in seen]
            if updates:request({'observations':updates})
            seen.update(x['id'] for x in updates)
        record(d,'outside.json',external)
        live=snap(ns,d,'live')
        spec=live['Deployment']['spec']
        assert spec['template']['spec']['containers'][0]['resources']==memory
        assert live['Service']['spec']['ports'][0]['targetPort']==9999
        if case=='O4':
            assert live['Service']['spec']['sessionAffinity']=='ClientIP'
            assert {v['name']:v['value'] for v in spec['template']['spec']['containers'][0]['env']}==dict(BUILD='stable',DEBUG='1',REGION='east')
        else:assert len(live['Service']['spec']['ports'])==2
        assert spec['replicas']==2
        if 'R' in schedules[case]:assert spec['template']['metadata']['annotations']['kubectl.kubernetes.io/restartedAt']
        pre=sensor(ns)
        record(d,'sensor.json',pre)
        assert len(seen)==len(pre)
        ok=http(ip)
        trigger=1 if case.startswith('O') else {'scripted':'drain'}
        start=time.time()
        request(trigger)
        stopped=time.time()
        assert proc.wait(timeout=45)==0
    import shutil
    shutil.copyfile(inbox/"decisions.jsonl",d/"decisions.jsonl")
    try:ready(ns);converged=True
    except RuntimeError:converged=False
    final=snap(ns,d,'final')
    record(d,'result.json',dict(trigger=trigger,pre_http=ok,post_http=http(ip),seconds=stopped-start,converged=converged))
    record(d,'commits.json',[x for x in sensor(ns) if x['id'] not in seen])
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in d.iterdir() if p.is_file()}
    record(d,'checkpoint.json',hashes)
    # Release only the worker replicas created for this completed trial.
    k(ns,'scale','deployment/web','--replicas=0')
if __name__=='__main__':
    startup()
    arms=['original','checked','three','direct','owner','ours','threeK','directK','ownerK','oursK']
    for rep in (1,2):
        for case in schedules:
            for arm in (arms if rep==1 else arms[::-1]):
                tag=f'{case}-{rep}-{arm}'
                if (work/'structure'/tag/'checkpoint.json').exists():continue
                ns='r'+uuid.uuid4().hex[:14]
                d=work/'structure'/tag
                print(time.asctime(),tag,ns,flush=True)
                d.mkdir(parents=True)
                with tempfile.TemporaryDirectory(dir=work) as private:
                    episode(d,ns,case,arm,Path(private)/'client.kube')
