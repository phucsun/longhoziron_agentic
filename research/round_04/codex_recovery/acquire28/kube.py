import base64, json, os, sys, tempfile, time, yaml, requests
from pathlib import Path

import re,itertools
import random

cfg=yaml.safe_load(Path(sys.argv[1]).read_text())
assert cfg['current-context']=='kind-stratus28evidence' and len(cfg['clusters'])==1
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
api=cluster["server"]+"/api/v1/namespaces"
def milli(x):return int(x[:-1]) if x.endswith('m') else int(x)*1000
def cpu(x):return str(x)+'m'
class Lab:
    def __init__(self,name):
        assert re.fullmatch('ev28-[a-z0-9-]+',name)
        self.ns=name
        self.trace=[]
    def req(self,verb,path,data=None):
        addr=api+('/'+self.ns+'/'+path if path else '')
        start=time.perf_counter_ns()
        r=s.request(verb,addr,json=data,headers={'Content-Type':'application/merge-patch+json' if verb=='PATCH' else 'application/json'},timeout=15)
        obj=r.json()
        self.trace.append([verb,path,data,r.status_code,obj,time.perf_counter_ns()-start,len(r.content)+len(r.request.body or b'')])
        if r.status_code!=403 or not path.startswith('pods'):r.raise_for_status()
        return obj
    def get(self,path):return self.req('GET',path)
    def setup(self,d,c):
        def post(path,kind,name,**extra):
            return self.req('POST',path,dict(apiVersion='v1',kind=kind,metadata=dict(name=name),**extra))
        post('','Namespace',self.ns)
        post('serviceaccounts','ServiceAccount','worker')
        post('configmaps','ConfigMap','job',data={'account':'worker'})
        post('limitranges','LimitRange','defaults',spec=dict(limits=[dict(type='Container',defaultRequest={'cpu':cpu(d)},default={'cpu':'2'})]))
        post('resourcequotas','ResourceQuota','budget',spec={'hard':{'requests.cpu':cpu(c)}})
        for _ in range(100):
            if self.get('resourcequotas/budget').get('status',{}).get('used',{}).get('requests.cpu')=='0':break
            time.sleep(.05)
        else:raise RuntimeError('quota not ready')
        time.sleep(.3)
    def patch(self,**data):
        rv=self.get('configmaps/job')['metadata']['resourceVersion']
        return self.req('PATCH','configmaps/job',{'metadata':{'resourceVersion':rv},'data':data})
    def pod(self,name,loads,sa='worker',dry=True):
        containers=[dict(name=f'w{i}',image='registry.k8s.io/pause:3.10',resources={} if x is None else {'requests':{'cpu':cpu(x)}}) for i,x in enumerate(loads)]
        body=dict(apiVersion='v1',kind='Pod',metadata={'name':name},spec=dict(containers=containers,
            schedulingGates=[dict(name='lab.invalid/hold')],automountServiceAccountToken=False,serviceAccountName=sa))
        obj=self.req('POST','pods?dryRun=All' if dry else 'pods',body)
        if obj['kind']=='Pod':
            return ('ok',tuple(milli(ct['resources']['requests']['cpu']) for ct in obj['spec']['containers']))
        msg=obj['message']
        if 'error looking up service account' in msg and 'missing' in msg:return ('account',)
        m=re.search(r'requested: requests.cpu=([^,]+), used: requests.cpu=([^,]+), limited: requests.cpu=([^, ]+)',msg)
        if not m:raise ValueError(msg)
        total,used,limit=map(milli,m.groups())
        return ('denied',total,limit-used)
    def obs(self,q,loads):
        if q=='config':return ('config',milli(self.get('limitranges/defaults')['spec']['limits'][0]['defaultRequest']['cpu']))
        if q=='quota':
            t=self.get('resourcequotas/budget')['status']
            return ('quota',milli(t['hard']['requests.cpu'])-milli(t['used']['requests.cpu']))
        return self.pod('probe',[loads[j] for j in q])
    def state(self):
        pods=self.get('pods')['items']
        assert all(o['spec']['schedulingGates'] and not o['spec'].get('nodeName') for o in pods)
        return (self.get('configmaps/job')['data'],self.obs('quota',()),sorted((o['metadata']['name'],o['spec']['serviceAccountName'],o['spec']['containers'][0]['resources']['requests']['cpu']) for o in pods))
