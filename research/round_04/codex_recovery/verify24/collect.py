"""Scripted Kubernetes extension. The policy runs separately over a numeric pipe."""
import base64
import json
import random
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path
import requests
import yaml

out = Path('raw')
arms = 'owner direct24 ours passive cold envelope bounds'.split()
groups = [('manual',0,0),('react',1,1),('new0',0,None),('new1',1,None),
          ('drift',0,1),('ood',2,None)]
rng = random.Random(2428)


def client(directory, tmp):
    config = yaml.safe_load((directory/'admin.kube').read_text())
    name = (directory/'name').read_text().strip()
    assert name.startswith('stratus24verify') and name[15:].isdigit()
    assert config['current-context']=='kind-'+name
    cluster, = config['clusters']
    user, = config['users']
    url = cluster['cluster']['server']
    assert url.startswith('https://127.0.0.1:')
    def pem(source,k):
        p=Path(tmp)/k
        p.write_bytes(base64.b64decode(source[k+'-data']))
        return str(p)
    s=requests.Session()
    s.trust_env=False
    s.verify=pem(cluster['cluster'],'certificate-authority')
    s.cert=tuple(pem(user['user'],k) for k in ('client-certificate','client-key'))
    nodes=s.get(url+'/api/v1/nodes',timeout=10).json()['items']
    assert [n['metadata']['name'] for n in nodes]==[name+'-control-plane']
    return s,url+'/api/v1/namespaces/default/configmaps'


def save(name,record):
    with (out/(name+'.json')).open('x') as f:
        json.dump(record,f,separators=(',',':'))


class Object:
    def __init__(self, data):
        self.name='r'+uuid.uuid4().hex
        self.log=[]
        self.initial=self.call('POST',data)

    def call(self,method='GET',data=None):
        create=method=='POST'
        payload=None if data is None else dict(data={k:str(v) for k,v in data.items()})
        if create:
            payload.update(apiVersion='v1',kind='ConfigMap',metadata=dict(name=self.name))
        elif data is not None:
            payload.update(metadata=dict(resourceVersion=self.rv,uid=self.uid))
        headers={'Content-Type':'application/merge-patch+json'} if method=='PATCH' else {}
        r=session.request(method,url if create else url+'/'+self.name,
                          json=payload,headers=headers,timeout=10)
        r.raise_for_status()
        o=r.json()
        m=o['metadata']
        assert m['name']==self.name and (create or self.uid==m['uid'])
        self.uid,self.rv=m['uid'],m['resourceVersion']
        self.log.append([method,payload,self.uid,self.rv,o['data'],r.status_code])
        return {k:int(v) for k,v in o['data'].items()}


def execute(a,u,schedule,twin=False):
    obj=Object(dict(x=2,y=0,tag=0))
    rows=[]
    for x in schedule:
        if not twin:
            obj.call('PATCH',dict(x=x))
        value=obj.call()['x']
        y=obj.call('PATCH',dict(y=min(4,a*value+u),tag=1))['y']
        rows.append([value,y,None])
    return obj,rows,obj.call()


def experiment(proc):
    histories=[]
    for a in (0,1):
        obj,rows,_=execute(a,1,[0,1])
        histories.append(rows)
        save(f'train-{a}',dict(rows=rows,trace=obj.log))
    cases=[(g,a,h,u,xs) for g,a,h in groups for u in range(5)
           for xs in ([1],[1,0],[3],[3,4])]
    rng.shuffle(cases)
    for i,(group,a,h,u,xs) in enumerate(cases):
        meter=Object(dict(demand=u))
        for arm in rng.sample(arms,len(arms)):
            obj,rows,current=execute(a,u,xs)
            features=dict(arm=arm,ref=obj.initial['x'],rows=rows,
                          history=[] if h is None else [histories[h]],cap=4)
            reads=[]
            start=time.perf_counter_ns()
            print(json.dumps(features),file=proc.stdin,flush=True)
            reply=proc.stdout.readline().strip()
            if reply=='read':
                reads.append(meter.call()['demand'])
                print(reads[0],file=proc.stdin,flush=True)
                reply=proc.stdout.readline()
            y,info,cpu=json.loads(reply)
            latency=time.perf_counter_ns()-start
            delta={} if y is None else {k:v for k,v in dict(x=obj.initial['x'],y=y).items()
                                        if current[k]!=v}
            if delta:
                obj.call('PATCH',delta)
            final=obj.call()
            save(f'{i:03}-{arm}',dict(features=features,reads=reads,info=info,y=y,
                 initial=current,delta=delta,final=final,cpu=cpu,decision=latency,
                 elapsed=time.perf_counter_ns()-start,trace=obj.log))
        obj,_,goal=execute(a,u,xs,True)
        save(f'{i:03}-twin',dict(group=group,schedule=xs,demand=u,goal=goal,
                                trace=obj.log,meter=meter.log))
        if (i+1)%20==0: print(i+1,flush=True)


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        session,url=client(Path(sys.argv[1]),tmp)
        out.mkdir()
        with subprocess.Popen([sys.executable,'-I','-B','decision.py'],text=True,
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
            assert proc.stdout.readline().strip()=='ready'
            try:
                experiment(proc)
            finally:
                proc.stdin.close()
            assert proc.wait(timeout=5)==0
