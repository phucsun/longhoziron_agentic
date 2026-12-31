import base64, json, os, sys, tempfile, time, yaml, requests
from pathlib import Path
from policy import methods,choose
import re,itertools
import random

cfg=yaml.safe_load(Path(sys.argv[1]).read_text())
assert cfg['current-context']=='kind-stratus27quota' and len(cfg['clusters'])==1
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
api=cluster['server']+'/api/v1/namespaces'
out=Path('native')
out.mkdir(exist_ok=True)
def call(op,suffix,data=None,deny=False):
    addr=api if suffix=='' else api+'/'+ns+'/'+suffix
    r=s.request(op,addr,json=data,timeout=10,headers={'Content-Type':'application/merge-patch+json' if op=='PATCH' else 'application/json'})
    obj=r.json()
    trace.append([time.time_ns(),op,suffix,data,r.status_code,obj])
    if deny and r.status_code==403 and 'exceeded quota: budget' in obj['message']:return obj
    r.raise_for_status()
    return obj

rq='resourcequotas/budget'
def quota(limit):
    return {'hard':{'configmaps':str(limit)}}
def wait(limit):
    for _ in range(160):
        q=call('GET',rq)
        if q.get('status',{}).get('hard')==quota(limit)['hard'] and 'configmaps' in q['status'].get('used',{}):
            time.sleep(.08)
            return q
        time.sleep(.05)
    raise RuntimeError('quota not active')
def change(value):
    q=call('GET',rq)
    call('PATCH',rq,{'metadata':{'resourceVersion':q['metadata']['resourceVersion']},'spec':quota(value)})
    return wait(value)
def create(name):
    return call('POST','configmaps',{'apiVersion':'v1','kind':'ConfigMap','metadata':{'name':name},'data':{'payload':name}},True)
def usage(q):return int(q['status']['used']['configmaps'])
def attempt(name):
    o=create(name)
    if o['kind']=='ConfigMap':return 1,None
    match=re.search(r'used: configmaps=(\d+), limited: configmaps=(\d+)',o['message'])
    if not match: raise RuntimeError(o['message'])
    return 0,tuple(map(int,match.groups()))
def snapshot():
    q=call('GET',rq)
    items=call('GET','configmaps')['items']
    return [q['spec']['hard'],q['status']['hard'],usage(q),{o['metadata']['name']:o['data'] for o in items if o['metadata']['name']!='kube-root-ca.crt'}]
def episode(m,H,L,gap,rich):
    call('POST','',{'apiVersion':'v1','kind':'Namespace','metadata':{'name':ns}})
    for _ in range(120):
        if [o['metadata']['name'] for o in call('GET','configmaps')['items']]==['kube-root-ca.crt']:break
        time.sleep(.05)
    else:raise RuntimeError('namespace not initialized')
    initial=create('settings')
    assert initial['kind']=='ConfigMap'
    call('POST','resourcequotas',{'apiVersion':'v1','kind':'ResourceQuota','metadata':{'name':'budget'},'spec':quota(H)})
    old=wait(H)
    assert usage(old)==2
    if gap:
        extra=create('other')
        assert extra['kind']=='ConfigMap'
    active=change(L) if m!='twin' else old
    call('PATCH','configmaps/settings',{'data':{'external':'kept'}})
    events=[]
    last=None
    for j in range(4):
        ok,detail=attempt('req-'+str(j))
        if detail:
            last,lim=detail
            assert lim==(H if m=='twin' else L)
        events.append(ok)
    assert events==sorted(events,reverse=True)
    start=time.perf_counter_ns()
    probes=[]
    def read():
        probes.append(usage(call('GET',rq)))
        return probes[-1]
    plan=None
    retries=[]
    t=time.process_time_ns()
    if m!='twin':
        plan=choose(m,H,L,usage(old),old['metadata']['uid']==active['metadata']['uid'],
                    tuple(events),last if rich else None,read)
    cpu=time.process_time_ns()-t
    if plan is not None:
        synchronized=change(H)
        if m=='fused':
            count=min(4-sum(events),H-usage(synchronized))
            plan=count,False,sum(events)+count
        n,stop,_=plan
        for j in range(sum(events),sum(events)+n):
            ok,detail=attempt('req-'+str(j))
            retries.append(ok)
            if not ok and stop: break
    after=snapshot()
    return dict(events=events,plan=plan,retries=retries,probes=probes,after=after,
                cpu=cpu,ms=(time.perf_counter_ns()-start)/1e6,trace=trace)
for i,params in enumerate(itertools.product((4,6),(2,3),(0,1),(True,False))):
    order=methods.copy()
    random.Random(27+i).shuffle(order)
    for m in order+['twin']:
        ns=f'run-{i}-{m}'
        path=out/(ns+'.json')
        if path.exists():continue
        if (out/(ns+'.failed')).exists():raise RuntimeError('inspect failed namespace')
        trace=[]
        try:result=episode(m,*params)
        except Exception:
            (out/(ns+'.failed')).write_text(json.dumps(trace))
            raise
        with path.open('x') as fp:
            json.dump([params,result],fp)
            fp.flush()
            os.fsync(fp.fileno())
