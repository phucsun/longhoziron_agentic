"""Only an explicitly pinned, new single-node kind cluster. No default config."""
import base64,json,re,sys,tempfile,time,uuid
from pathlib import Path
import requests,yaml

class Cluster:
    def __init__(self,directory):
        root=Path(directory)
        name=(root/'name').read_text().strip()
        assert re.fullmatch(r'stratus30[0-9]+',name)
        self.tmp=tempfile.TemporaryDirectory()
        cfg=yaml.safe_load((root/'admin.kube').read_text())
        assert cfg['current-context']=='kind-'+name
        c,=cfg['clusters']
        u,=cfg['users']
        url=c['cluster']['server']
        assert url.startswith('https://127.0.0.1:')
        def pem(src,k):
            p=Path(self.tmp.name)/k
            p.write_bytes(base64.b64decode(src[k+'-data']))
            return str(p)
        s=requests.Session()
        s.trust_env=False
        s.verify=pem(c['cluster'],'certificate-authority')
        s.cert=tuple(pem(u['user'],k) for k in ('client-certificate','client-key'))
        self.session=s
        self.api=url+'/api/v1'
        node,=s.get(self.api+'/nodes',timeout=10).json()['items']
        assert node['metadata']['name']==name+'-control-plane'
        self.spaces=set()
        self.trace=[]

    def call(self,ns,verb,path,body=None,deny=False):
        assert ns in self.spaces or (verb=='POST' and path=='' and body['kind']=='Namespace'
                                    and body['metadata']['name']==ns and ns.startswith('ev30-'))
        url=self.api+'/namespaces'+('/'+ns+'/'+path if path else '')
        headers={'Content-Type':'application/merge-patch+json'} if verb=='PATCH' else {}
        start=time.perf_counter_ns()
        r=self.session.request(verb,url,json=body,headers=headers,timeout=12)
        obj=r.json()
        self.trace.append([ns,verb,path,body,r.status_code,obj,time.perf_counter_ns()-start])
        if not(deny and r.status_code==403):r.raise_for_status()
        return obj

    def namespace(self):
        ns='ev30-'+uuid.uuid4().hex[:12]
        self.call(ns,'POST','',dict(apiVersion='v1',kind='Namespace',metadata=dict(name=ns)))
        self.spaces.add(ns)
        return ns
