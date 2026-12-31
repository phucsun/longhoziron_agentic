import json,subprocess,uuid,time,base64,tempfile,requests,yaml
from pathlib import Path
name='stratus28evidence'
cfg=yaml.safe_load(subprocess.check_output(['kind','get','kubeconfig','--name',name]))
assert cfg['current-context']=='kind-'+name
c,=cfg['clusters']
u0,=cfg['users']
tmp=tempfile.TemporaryDirectory()
def pem(o,k):
    p=Path(tmp.name)/k
    p.write_bytes(base64.b64decode(o[k+'-data']))
    return str(p)
s=requests.Session()
s.trust_env=False
s.verify=pem(c['cluster'],'certificate-authority')
s.cert=tuple(pem(u0['user'],k) for k in ('client-certificate','client-key'))
url=c['cluster']['server']+'/api/v1'
assert url.startswith('https://127.0.0.1:')
node,=s.get(url+'/nodes',timeout=10).json()['items']
assert node['metadata']['name']==name+'-control-plane'
def test(h,barrier):
    ns='obs38-shift-'+uuid.uuid4().hex[:10]
    log=[]
    def call(path,verb='GET',body=None):
        r=s.request(verb,url+'/namespaces'+('/'+ns+'/'+path if path else ''),json=body,headers={'Content-Type':'application/merge-patch+json'} if verb=='PATCH' else {},timeout=10)
        r.raise_for_status()
        obj=r.json()
        log.append([verb,body,obj])
        return obj
    assert call('','POST',dict(apiVersion='v1',kind='Namespace',metadata=dict(name=ns)))['metadata']['name']==ns
    with open('shift.created','a') as fp:print(ns,h,barrier,file=fp)
    path='resourcequotas/capacity'
    def spec(k):return dict(spec=dict(hard=dict(configmaps=str(k))))
    def sync(k):
        for _ in range(100):
            if call(path).get('status',{}).get('hard',{}).get('configmaps')==str(k):return
            time.sleep(.1)
        raise ValueError('sync')
    call('resourcequotas','POST',dict(apiVersion='v1',kind='ResourceQuota',metadata=dict(name='capacity'),**spec(h)))
    sync(h)
    external=call(path,'PATCH',spec(7-h))
    if barrier:sync(7-h)
    response=call(path,'PATCH',spec(2))
    print(h,barrier,external['spec']['hard'],response['status']['hard'])
    return log
for h in (3,4):
    for b in (False,True):
        p=Path(f'shift-{h}-{b}.json')
        if not p.exists():
            log=test(h,b)
            p.open('x').write(json.dumps(log))
