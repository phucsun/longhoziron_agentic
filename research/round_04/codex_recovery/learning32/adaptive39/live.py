import sys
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
from core import Agent
def run(folder,values,policy):
    svc=folder!='dev'
    kind='Service' if svc else 'ConfigMap'
    path='services' if svc else 'configmaps'
    ns='ra39-'+uuid.uuid4().hex[:12]
    log=[]
    def req(role,v='GET',tail='',payload=None):
        route='/namespaces'+('' if role=='namespace' else '/'+ns+'/'+(tail if role=='controller' else path+tail))
        start=time.perf_counter_ns()
        r=s.request(v,url+route,json=payload,headers={'Content-Type':'application/merge-patch+json'} if v=='PATCH' else {},timeout=12)
        ms=(time.perf_counter_ns()-start)/1e6
        z=r.json()
        log.append([role,v,tail,payload,r.status_code,z,ms])
        if role=='probe' and r.status_code==404:return None
        if role=='create' and r.status_code==409 and z['reason']=='AlreadyExists':return None
        r.raise_for_status()
        return z
    obj=req('namespace','POST',payload=dict(apiVersion='v1',kind='Namespace',metadata=dict(name=ns)))
    assert obj['metadata']['name']==ns
    with open('created','a') as f:print(ns,folder,values,file=f)
    def patch(y):
        return dict(spec=dict(selector=dict(track=y))) if svc else dict(data=dict(track=y))
    def body(k,y):
        o=dict(apiVersion='v1',kind=kind,metadata=dict(name=k),**patch(y))
        if svc:o['spec'].update(clusterIP='None',ports=[dict(port=80,targetPort=8080)])
        return o
    def track(o):return (o['spec']['selector'] if svc else o['data'])['track']
    keys=['front','back']
    for k,v in zip(keys,values):
        if v!='absent':req('setup','POST',payload=body(k,v))
    ag=Agent(policy)
    # Independent shadow instruments. The policy sees neither unless requested.
    listing=req('list')
    for k in keys:
        ag.start(k)
        if folder=='read':
            obj=req('probe',tail='/'+k)
            if obj is not None:ag.passive(k,track(obj))
            if obj is None:assert req('create','POST',payload=body(k,'next'))
            exists=obj is not None
        else:exists=req('create','POST',payload=body(k,'next')) is None
        if exists:
            read=ag.ask(k)
            z=req('before',tail='/'+k)
            if read:ag.passive(k,track(z))
            req('patch','PATCH','/'+k,patch('next'))
            req('after',tail='/'+k)
        req('external','PATCH','/'+k,dict(metadata=dict(annotations={'review.example/rev':'approved'})))
    def fetch(role):
        return {o['metadata']['name']:o for o in req(role)['items'] if o['metadata']['name'] in keys}
    cur=fetch('late')
    assert all(track(o)=='next' for o in cur.values())
    # Trigger only now. Cancel updates to existing objects. Keep provisioning and independent annotations.
    plan=ag.plan(keys)
    selected=plan is not None
    if not selected:
        plan={o['metadata']['name']:track(o) for o in listing['items'] if o['metadata']['name'] in keys}
    for k,v in plan.items():
        p=patch(v)
        p['metadata']=dict(uid=cur[k]['metadata']['uid'],resourceVersion=cur[k]['metadata']['resourceVersion'])
        req('execute','PATCH','/'+k,p)
    final=fetch('verify')
    result={k:[track(o),o['metadata']['annotations']['review.example/rev'],o['metadata']['uid']==cur[k]['metadata']['uid']] for k,o in final.items()}
    return dict(ns=ns,log=log,selected=selected,plan=plan,result=result)
if __name__=='__main__':
    from itertools import product
    folder=sys.argv[1]
    assert folder in ('dev','write','read')
    policy='online' if folder=='dev' else json.load(open('model.json'))['policy']
    for index,values in enumerate(product(['absent','blue','green'],repeat=2)):
        p=Path(folder)/f'{index}.json'
        if p.exists():continue
        d=run(folder,values,policy)
        p.open('x').write(json.dumps(d,separators=(',',':')))
        print(p,flush=True)
