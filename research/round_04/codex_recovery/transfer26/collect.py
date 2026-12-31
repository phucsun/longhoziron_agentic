import base64, json, os, sys, tempfile, time, yaml, requests
from pathlib import Path
from model import methods,solve
from design import cases
import random

cfg=yaml.safe_load(Path(sys.argv[1]).read_text())
assert cfg['current-context']=='kind-stratus26links' and len(cfg['clusters'])==1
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
def event(name, data=None, create=False, immutable=False):
    method='POST' if create else 'GET' if data is None else 'PATCH'
    payload={'data':{k:str(v) for k,v in (data or {}).items()}}
    if create:
        payload.update(immutable=immutable,apiVersion='v1',kind='ConfigMap',metadata={'name':name})
    elif data is not None:
        payload['metadata']={'resourceVersion':versions[name]}
    r=s.request(method,url if create else url+'/'+name,timeout=8,
        headers={'Content-Type':'application/merge-patch+json' if method=='PATCH' else 'application/json'},
        json=payload if data is not None else None)
    r.raise_for_status()
    obj=r.json()
    versions[name]=obj['metadata']['resourceVersion']
    trace.append([method,payload if data is not None else None,obj])
    return obj["metadata"]["uid"],{k:int(v) for k,v in obj["data"].items()}

versions={}
seed=int(Path("seed.txt").read_text())

def checkpoint(path,record):
    with path.open('x') as fp:
        json.dump(record,fp)
        fp.flush()
        os.fsync(fp.fileno())

def write_input(name,values):
    return event(prefix+'-'+name,values,True,True)

def components(a,c,z):
    pu,policy=event(prefix+'-p'+str(a))
    bu,budget=event(prefix+'-b'+str(c))
    return pu,bu,policy[str(z)]+budget['base']

def execute(name,twin=False):
    event(name,dict(x=1,y=0,total=0,tag=0),True)
    if not twin:
        event(name,dict(x=x))
    seq=[]
    for t in range(h):
        _,old=event(name)
        pp,bb,v=components(p,b,old['x'])
        y=min(5,v+u+t%3)
        _,current=event(name,dict(y=y,total=old['total']+y,tag=1))
        seq.append(current['y'])
    return pp,bb,current,tuple(seq),v+u

for i,(group,profiles,offsets,history,p,b,x,u,h) in enumerate(cases(seed)):
    prefix=f'c{i}'
    def path(k):
        return out/(prefix+'-'+k+'.json')
    trace=[]
    if not path('archive').exists():
        for k,table in enumerate(profiles):
            write_input('p'+str(k),{str(z+1):v for z,v in enumerate(table)})
        for k,v in enumerate(offsets):
            write_input('b'+str(k),dict(base=v))
        hist=[]
        for a,c,z,d,noise in history:
            pu,bu,v=components(a,c,z)
            hist.append((pu,bu,z,d,v+d+noise,int(group=='hidden')))
        pp,bb,f=components(p,b,x)
        for q,v in enumerate((u,f+u)):
            write_input('q'+str(q),dict(value=v))
        checkpoint(path('archive'),[hist,pp,bb,trace])
    hist,pp,bb,_=json.loads(path('archive').read_text())
    order=methods.copy()
    random.Random(i+seed).shuffle(order)
    sensors=[1] if group=='partial' else [0,1]
    for method in order:
        if path(method).exists():continue
        trace=[]
        name=prefix+'-'+method
        a,c,before,ys,raw=execute(name)
        assert (a,c)==(pp,bb)
        reads=[]
        io=0
        def read(q):
            global io
            assert q in sensors and q not in reads
            t=time.process_time_ns()
            z=event(prefix+'-q'+str(q))[1]['value']
            io+=time.process_time_ns()-t
            reads.append(q)
            return z
        start=time.perf_counter_ns()
        t=time.process_time_ns()
        plan=solve(method,(a,c,before['x'],ys,hist,sensors),read)
        cpu=time.process_time_ns()-t-io
        if plan is not None:
            event(name,dict(x=1,y=plan[0],total=plan[1]))
        _,after=event(name)
        elapsed=time.perf_counter_ns()-start
        checkpoint(path(method),[before,ys,reads,plan,after,cpu,elapsed,trace])
    trace=[]
    if not path('twin').exists():
        checkpoint(path('twin'),[execute(prefix+'-twin',True)[2],trace])
