import base64, json, os, sys, tempfile, time, yaml, requests
from pathlib import Path
from adapter import methods,recover
from schedule import schedule
import random

cfg=yaml.safe_load(Path(sys.argv[1]).read_text())
assert cfg['current-context']=='kind-stratus25shift' and len(cfg['clusters'])==1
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
out=Path('episodes')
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
seed=int(Path('seed.txt').read_text())
def writer(m,x,u):
    if m==0: return u
    if m==3: return u+x//2+x%2
    if m==4: return u+(x-2 if x>2 else 0)
    if m==5: return u+(x if x<2 else 2)
    if m==6: return u+x//2
    if m==7: return u+int(x>=3)*2
    raise ValueError(m)

def checkpoint(path,record):
    with path.open('x') as fp:
        json.dump(record,fp)
        fp.flush()
        os.fsync(fp.fileno())

def setup(name,twin=False):
    event(name,dict(x=1,y=0,tag=0),True)
    if not twin:
        event(name,dict(x=x))
    w=event(name)['x']
    proposed=writer(m,w,u)
    return event(name,dict(y=min(proposed,4),tag=1)),proposed

for j,(group,i,h,m,u,x,sensors) in enumerate(schedule(seed)):
    prefix=f'case-{j}'
    archive=out/(prefix+'-archive.json')
    trace=[]
    if not archive.exists():
        hist=[]
        for k,model in enumerate(h):
            pair=[]
            for z in (3,5):
                demand=k%5
                pair.append([z,demand,writer(model,z,demand)])
            hist.append(pair)
        for q,v in enumerate((u,writer(m,x,u))):
            event(prefix+'-q'+str(q),dict(value=v),True)
        checkpoint(archive,[hist,trace])
    hist=json.loads(archive.read_text())[0]
    order=methods.copy()
    random.Random(seed+j).shuffle(order)
    for method in order:
        name=prefix+'-'+method
        path=out/(name+'.json')
        if path.exists():
            continue
        trace=[]
        b,raw=setup(name)
        log=[]
        io=0
        def read(q):
            global io
            assert q in sensors and q not in log and len(log)<2
            log.append(q)
            t=time.process_time_ns()
            v=event(prefix+'-q'+str(q))['value']
            io+=time.process_time_ns()-t
            return v
        start=time.perf_counter_ns()
        t=time.process_time_ns()
        y=recover(method,True,1,b['x'],b['y'],hist,sensors,2,read)
        cpu=time.process_time_ns()-t-io
        if y is not None:
            delta={'x':1}
            if b['y']!=y:
                delta['y']=y
            event(name,delta)
        after=event(name)
        elapsed=time.perf_counter_ns()-start
        checkpoint(path,[b,y,after,log,cpu,elapsed,trace])
    trace=[]
    twin=out/(prefix+'-twin.json')
    if not twin.exists():
        checkpoint(twin,[setup(prefix+'-twin',True)[0],trace])
