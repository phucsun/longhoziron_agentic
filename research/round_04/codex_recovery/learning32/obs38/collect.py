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
def run(h,m,x,skip,ns):
    trace=[]
    def req(role,path='',body=None,verb='GET'):
        route='/namespaces'+('/'+ns+'/'+path if path else '')
        start=time.perf_counter_ns()
        r=s.request(verb,url+route,json=body,headers={'Content-Type':'application/merge-patch+json'} if verb=='PATCH' else {},timeout=12)
        ms=(time.perf_counter_ns()-start)/1e6
        a=r.json()
        trace.append([role,verb,path,body,r.status_code,a,ms])
        if role=='intent' and r.status_code==403 and 'exceeded quota' in a['message']:return False
        r.raise_for_status()
        return a
    def post(role,path,kind,key,**extra):
        return req(role,path,dict(apiVersion='v1',kind=kind,metadata=dict(name=key),**extra),'POST')
    assert post('setup','','Namespace',ns)['metadata']['name']==ns
    with open('created','a') as f:print(ns,h,m,x,skip,file=f)
    for _ in range(120):
        if [z['metadata']['name'] for z in req('sync','configmaps')['items']]==['kube-root-ca.crt']:break
        time.sleep(.1)
    else:raise ValueError('CA')
    cm='configmaps/settings'
    rq='resourcequotas/capacity'
    post('setup','configmaps','ConfigMap','settings',data=dict(mode=m,revision='initial'))
    post('setup','resourcequotas','ResourceQuota','capacity',spec=dict(hard=dict(configmaps=str(h))))
    def wait(k,used):
        for _ in range(120):
            st=req('sync',rq).get('status',{})
            if st.get('hard',{}).get('configmaps')==str(k) and st.get('used',{}).get('configmaps')==str(used):return
            time.sleep(.1)
        raise ValueError('quota')
    wait(h,2)
    for key,path,patch in [('mode',cm,dict(data=dict(mode='auto'))),('quota',rq,dict(spec=dict(hard=dict(configmaps=str(x)))))]:
        if key!=skip:
            req('before',path)
            req('agent',path,patch,'PATCH')
            req('after',path)
        if key=='mode':req('external',cm,dict(data=dict(revision='one')),'PATCH')
    hard=h if skip=='quota' else x
    wait(hard,2)
    todo=list(range(4))
    for turn in range(2):
        if turn:req('external',cm,dict(data=dict(revision='two')),'PATCH')
        todo=[j for j in todo if not post('intent','configmaps','ConfigMap',f'intent-{j}',data=dict(index=str(j)))]
    wait(hard,6-len(todo))
    req('late','configmaps')
    req('late',rq)
    return trace
for x in [2,3]:
    for h in [3,4]:
        for m in ['blue','green']:
            for skip in ['none','mode','quota']:
                p=Path(f'raw/{h}-{m}-{x}-{skip}.json')
                if p.exists():continue
                data=run(h,m,x,skip,'obs38-'+uuid.uuid4().hex[:12])
                p.open('x').write(json.dumps(data,separators=(',',':')))
                print(p,flush=True)
