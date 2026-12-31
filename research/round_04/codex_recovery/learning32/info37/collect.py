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
def episode(u,x):
    ns='info37-'+uuid.uuid4().hex[:12]
    log=[]
    def call(path='',kind=None,key=None,**extra):
        body=dict(apiVersion='v1',kind=kind,metadata=dict(name=key),**extra) if kind else None
        route='/namespaces'+('/'+ns+'/'+path if path else '')
        r=s.request('POST' if kind else 'GET',url+route,json=body,timeout=10)
        obj=r.json()
        log.append([route,body,r.status_code,obj.get('message'),obj.get('status')])
        if r.status_code==403 and kind=='ConfigMap' and key.startswith('intent') and 'exceeded quota' in obj['message']:return 403
        r.raise_for_status()
        return obj
    assert call('','Namespace',ns)['metadata']['name']==ns
    with open('created.log','a') as f:print(ns,u,x,file=f)
    for _ in range(100):
        if [z['metadata']['name'] for z in call('configmaps')['items']]==['kube-root-ca.crt']:break
        time.sleep(.1)
    else:raise ValueError('CA')
    for j in range(u):call('configmaps','ConfigMap',f'background-{j}')
    call('resourcequotas','ResourceQuota','capacity',spec=dict(hard=dict(configmaps=str(1+x))))
    for _ in range(100):
        q=call('resourcequotas/capacity')
        if q.get('status',{}).get('used',{}).get('configmaps')==str(1+u):break
        time.sleep(.1)
    else:raise ValueError('quota')
    codes=[]
    for j in range(4):
        obj=call('configmaps','ConfigMap',f'intent-{j}')
        codes.append(403 if obj==403 else 201)
    assert len(call('configmaps')['items'])==1+u+codes.count(201)
    return dict(namespace=ns,log=log,codes=codes)
for x in [1,3,2]:
    for u in range(4):
        p=Path(f'raw/{u}-{x}.json')
        if not p.exists():
            obj=episode(u,x)
            p.open('x').write(json.dumps(obj))
            print(p,flush=True)
