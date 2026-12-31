import base64, json, os, sys, tempfile, time, yaml, requests
from pathlib import Path
from core import learn, decide

cfg=yaml.safe_load(Path(sys.argv[1]).read_text())
assert cfg['current-context']=='kind-stratus24cause' and len(cfg['clusters'])==1
cluster=cfg['clusters'][0]['cluster']
user=cfg['users'][0]['user']
tmp=tempfile.TemporaryDirectory()
def pem(d,k):
    p=Path(tmp.name)/k
    p.write_bytes(base64.b64decode(d[k+'-data']))
    return str(p)
s=requests.Session()
s.trust_env=False
s.verify=pem(cluster,'certificate-authority')
s.cert=(pem(user,'client-certificate'),pem(user,'client-key'))
url=cluster['server']+'/api/v1/namespaces/default/configmaps'
out=Path('raw')
out.mkdir(exist_ok=True)
def event(name, data=None, create=False):
    method='POST' if create else 'GET' if data is None else 'PATCH'
    payload={'data':{k:str(v) for k,v in (data or {}).items()}}
    if create:
        payload.update(apiVersion='v1',kind='ConfigMap',metadata={'name':name})
    elif data is not None:
        payload['metadata']={'resourceVersion':versions[name]}
    r=s.request(method,url if create else url+'/'+name,timeout=8,
        headers={'Content-Type':'application/merge-patch+json' if method=='PATCH' else 'application/json'},
        json=payload if data is not None else None)
    r.raise_for_status()
    obj=r.json()
    versions[name]=obj['metadata']['resourceVersion']
    trace.append([method,payload if data is not None else None,obj])
    return {k:int(v) for k,v in obj['data'].items()}

versions={}
def execute(name, slope, demand, inputs, twin=False):
    initial=event(name,dict(x=1,y=0,tag=0),True)
    rows=[]
    for x in inputs:
        if not twin:
            event(name,dict(x=x))
        actual=event(name)['x']
        result=event(name,dict(y=min(4,slope*actual+demand),tag=1))
        rows.append((actual,result['y'],None))
    return initial,rows,event(name)

family=[lambda x,u,a=a:min(4,a*x+u) for a in (0,1)]
support=range(5)
def policy(m,initial,rows,current,history,sensor):
    if m=='snapshot':
        return initial,0
    target=dict(current,x=initial['x'])
    if m=='owner':
        return target,0
    fits=learn(family,support,history if m!='cold' else [])
    if m=='subtract':
        target['y']=max(0,current['y']-family.index(fits[0])*(current['x']-initial['x']))
        return target,0
    if m=='always':
        u=sensor()
        y,_=decide(fits,support,[(x,y,u) for x,y,_ in rows],initial['x'])
        n=1
    else:
        y,n=decide(fits,support,rows,initial['x'],None if m=='passive' else sensor)
    return (dict(target,y=y) if y is not None else None),n

def save(path,content):
    with path.open('x') as fp:
        json.dump(content,fp)
        fp.flush()
        os.fsync(fp.fileno())

trace=[]
train=out/'train.json'
if not train.exists():
    save(train,[[execute('train'+str(a),a,1,[0,1])[1] for a in (0,1)],trace])
training=json.loads(train.read_text())[0]
for group,a,index in [('manual',0,0),('react',1,1),('new0',0,None),('new1',1,None),('drift',0,1),('ood',2,None)]:
    for u in support:
        for length in (1,2):
            key=f'{group}-{u}-{length}'
            trace=[]
            if (out/(key+'-twin.json')).exists():
                continue
            event(key+'-meter',dict(demand=u),True)
            def sensor():
                return event(key+'-meter')['demand']
            history=[] if index is None else [training[index]]
            for m in ['snapshot','owner','subtract','passive','cold','ours','always']:
                name=key+'-'+m
                path=out/(name+'.json')
                if path.exists():
                    continue
                initial,rows,current=execute(name,a,u,range(2,2+length))
                start=time.process_time_ns()
                plan,n=policy(m,initial,rows,current,history,sensor)
                cpu=time.process_time_ns()-start
                changes={k:v for k,v in (plan or {}).items() if v!=current[k]}
                if changes:
                    event(name,changes)
                save(path,[current,plan,n,changes,event(name),cpu,trace])
                trace=[]
            save(out/(key+'-twin.json'),[execute(key+'-twin',a,u,range(length),True)[2],trace])
