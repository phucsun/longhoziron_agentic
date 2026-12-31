"""Fixture builder, independent readback and watch. Scoring is a separate process."""
import sys,random,threading,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from runtime import Session,commands,image,clock,pod_id,json,subprocess,time,uuid,identify,Refusal

def create(s,entries):
    items=[]
    for name,key,mode in entries:
        c=dict(name='app',image=image,imagePullPolicy='Never',command=commands[mode])
        spec=dict(containers=[c],automountServiceAccountToken=False,terminationGracePeriodSeconds=1)
        if mode=='env':
            c['env']=[dict(name='ACTIVE',valueFrom=dict(configMapKeyRef=dict(name='demo',key=key)))]
        else:
            c['volumeMounts']=[dict(name='source',mountPath='/input',readOnly=True)]
            spec['volumes']=[dict(name='source',configMap=dict(name='demo',items=[dict(key=key,path='value')]))]
        labels=dict(app=name)
        dep=dict(replicas=1,strategy=dict(type='Recreate'),selector=dict(matchLabels=labels),
                 template=dict(metadata=dict(labels=labels,annotations={'lh18':'initial'}),spec=spec))
        items.append(dict(apiVersion='apps/v1',kind='Deployment',metadata=dict(name=name),spec=dep))
    if not items:return
    s.call('create','-f','-',stdin=json.dumps(dict(apiVersion='v1',kind='List',items=items)))
    for n,_,_ in entries:s.call('rollout','status','deployment/'+n,'--timeout=18s')

def start_watch(s):
    if not s.log['initial']:return
    fmt='{{.type}} {{.object.metadata.labels.app}} {{.object.metadata.uid}} {{if .object.metadata.deletionTimestamp}}deleting{{else}}{{range .object.status.containerStatuses}}{{.ready}}{{end}}{{end}}{{"\\n"}}'
    p=subprocess.Popen(s.k+['get','pods','--watch','--output-watch-events','--request-timeout=150s',
                             '-o','go-template='+fmt],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    s.watch=p
    def collect():
        for line in p.stdout:
            s.log['events'].append([clock(),*line.split()])
    threading.Thread(target=collect,daemon=True).start()
    start=clock()
    while len(s.log['events'])<len(s.log['initial']) and clock()-start<2:time.sleep(.03)

def capture(s):
    deps,pods=s.inventory()
    return {n:dict(value=s.value(p),identity=pod_id(p),source=identify(p),
                   deployment=deps[n]['metadata']['uid'],gen=deps[n]['metadata']['generation'],
                   observed=deps[n]['status']['observedGeneration'],rv=p['metadata']['resourceVersion'])
            for n,p in pods.items()}

def run(case,arm,i,out):
    f=Path(out)/f'{case}-{arm}-{i}.json'
    if f.exists(): raise ValueError('refuse overwrite')
    s=Session()
    s.log.update(case=case,arm=arm,block=i)
    # Only fixture and scorer see the permutation. Names are independent per arm.
    g=random.Random(18219+i)
    keys=g.sample(['p','q','r'],3)
    a,b,c=keys
    values={k:str(g.getrandbits(32)) for k in keys}
    fault={a:str(g.getrandbits(32))}
    ext={b:str(g.getrandbits(32))}
    name=lambda:'w'+uuid.uuid4().hex[:8]
    pre,post=[],[]
    if case in ('hot','quiet'):
        pre=[(name(),a,'cache'),(name(),b,'env')]
        post=[(name(),a,'env')]
    if case in ('C','early'):post=[(name(),a,'env')]
    if case=='multi':
        pre=[(name(),a,'env')]
        post=[(name(),a,'env'),(name(),c,'env'),(name(),a,'cache'),(name(),a,'follow')]
    if case=='conflict':
        post=[(name(),a,'env')]
        ext={a:ext[b]}
    try:
        s.call('create','cm','demo',*['--from-literal='+k+'='+v for k,v in values.items()])
        create(s,pre)
        s.previous={n:pod_id(p) for n,p in s.inventory()[1].items()}
        if case=='early':create(s,post)
        s.before=s.source()
        if arm!='control':s.record(fault,'Checked' if arm=='checked' else 'RollbackTool')
        s.post=s.source()
        if case!='L1' and case not in ('stale','denied','conflict'):
            s.call('patch','cm','demo','--type=merge','-p',json.dumps({'data':ext}))
        if case=='hot':
            # A separate application refresh, using only the current source.
            pod=s.inventory()[1][pre[0][0]]
            s.call('exec',pod['metadata']['name'],'--','sh','-ec',
                   'printf %s "$1" >/tmp/new; mv /tmp/new /tmp/active','refresh',s.source()['data'][a])
        if case!='early':create(s,post)
        if case=='conflict':
            s.call('patch','cm','demo','--type=merge','-p',json.dumps({'data':ext}))
        s.log.update(before=s.before,post=s.post)
        s.phase='evaluation'
        s.log['initial']=capture(s)
        start_watch(s)
        def race():
            s.call('patch','cm','demo','--type=merge','-p',json.dumps({'data':ext}))
        s.deny=case=='denied'
        s.repair(arm,race if case=='stale' else None)
        s.phase='evaluation'
        s.log.update(final=capture(s),end=s.source(),scored=clock())
        s.log['roles']={n:str(j) for j,(n,k,mode) in enumerate(pre+post)}
        s.log['external']=ext if case!='L1' and case!='denied' else {}
    except Exception:
        s.log['error']=traceback.format_exc()[-1400:]
        raise
    finally:
        if s.watch:
            s.log['watch_interrupted']=s.watch.poll() is not None
            s.watch.terminate()
            s.watch.wait(timeout=5)
            s.log['watch_stderr']=s.watch.stderr.read()[:300]
        f.write_text(json.dumps(s.log,indent=1))
        # No pre-existing namespaces. Release test slots only after collecting all observations.
        if 'final' in s.log and s.log['final']:
            s.phase='release'
            s.call('scale','deployment','--all','--replicas=0')
            s.log['released']=True
            f.write_text(json.dumps(s.log,indent=1))
        print(f.name,s.log.get('refusal'),len(s.log['events']),flush=True)

if __name__=='__main__':
    run(sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4])
