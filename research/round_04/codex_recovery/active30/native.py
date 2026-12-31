"""Native CPU admission. All Pod submissions are gated in new isolated namespaces."""
from active import *
from transport import Cluster,json,time
from decimal import Decimal
import re,random

def units(s):
    v=Decimal(s[:-1])/100 if s.endswith('m') else Decimal(s)*10
    assert v==int(v)
    return int(v)

def quantity(i):return str(i*100)+'m'

class Native:
    def __init__(self,c,default,capacity):
        self.c=c
        self.ns=c.namespace()
        self.capacity=capacity
        self.post('serviceaccounts','ServiceAccount','subject')
        self.post('limitranges','LimitRange','resources',spec={'limits':[dict(
            type='Container',defaultRequest={'cpu':quantity(default)},default={'cpu':'2'})]})
        self.post('resourcequotas','ResourceQuota','capacity',spec={'hard':{'requests.cpu':quantity(capacity)}})
        for _ in range(100):
            if self.get('resourcequotas/capacity').get('status',{}).get('used',{}).get('requests.cpu')=='0':
                break
            time.sleep(.05)
        else:raise RuntimeError('quota unsynchronized')
        time.sleep(.35)

    def post(self,path,kind,name,**args):
        return self.c.call(self.ns,'POST',path,dict(apiVersion='v1',kind=kind,metadata={'name':name},**args))
    def get(self,path):return self.c.call(self.ns,'GET',path)
    def patch(self,s,**fields):
        return self.c.call(self.ns,'PATCH','configmaps/intent',dict(
            metadata={k:s['metadata'][k] for k in ('uid','resourceVersion')},data=fields))
    def stable(self):
        return (self.get('resourcequotas/capacity')['status'],
                self.get('limitranges/resources')['metadata']['resourceVersion'],
                [v['metadata']['uid'] for v in self.get('pods')['items']])
    def probe(self,x,u,dry=True):
        common=dict(image='registry.k8s.io/pause:3.10',imagePullPolicy='Never')
        apps=[dict(name='app'+str(j),**common) for j in range(x)]
        init=[dict(name='start',resources={'requests':{'cpu':quantity(u)}},**common)]
        body=dict(apiVersion='v1',kind='Pod',metadata={'name':'job'},spec=dict(
            automountServiceAccountToken=False,serviceAccountName='subject',
            schedulingGates=[{'name':'lab.invalid/hold'}],restartPolicy='Never',
            containers=apps,initContainers=init))
        o=self.c.call(self.ns,'POST','pods?dryRun=All' if dry else 'pods',body,True)
        if o['kind']=='Pod':
            assert o['spec']['schedulingGates'] and not o['spec'].get('nodeName')
            return 0
        m=re.search(r'requested: requests.cpu=([^,]+), used: requests.cpu=([^,]+), limited: requests.cpu=([^, ]+)',o['message'])
        if not m:raise RuntimeError(o['message'])
        charge,used,limit=map(units,m.groups())
        assert not used and limit==self.capacity and charge>limit
        return charge
    def snapshot(self):
        pods=self.get('pods')['items']
        assert all(o['spec'].get('schedulingGates') and not o['spec'].get('nodeName') for o in pods)
        return dict(intent=self.get('configmaps/intent')['data'],pods=[
            [len(o['spec']['containers']),[v['resources']['requests']['cpu'] for v in o['spec']['containers']],
             o['spec']['initContainers'][0]['resources']['requests']['cpu']] for o in pods])

def signals(e,a,u,c):
    vals=[value(e,(x,a,u)) for x in range(7)]
    # Under the shared observation interface, success returns no aggregate CPU charge.
    return tuple(0 if v<=c else v for v in vals)+(a,)

def learn(hist):
    return tuple(e for e in GRAMMAR if all(any(
        all(signals(e,a,u,c)[x]==y for x,y in rows)
        for a in range(1,5)) for u,c,rows in hist))

def policy(hist,u,c,r,denied,observe,mode):
    es=learn(hist) if mode!='A' else GRAMMAR
    worlds=[]
    for e,a in product(es,range(1,5)):
        v=signals(e,a,u,c)
        if v[6]>0 and (denied is None or denied==v[6]):
            worlds.append((int(v[r]==0),v))
    # q=7 is a typed observation of current LimitRange default, not a Pod.
    menu=[Query(j) for j in range(1,6)]+[Query(7)]
    ans,log=decide(worlds,menu,observe,'passive' if mode=='passive' else 'B',
                   1000,random.Random(0),allow_reference=True,ref=r)
    log.update(plan=ans,learned=len(es))
    return log

def calibration(c):
    hist=[]
    for a,u,limit in [(2,5,3),(1,2,3)]:
        s=Native(c,a,limit)
        initial=s.stable()
        hist.append((u,limit,[(x,s.probe(x,u)) for x in (1,2,4,6)]))
        assert s.stable()==initial
    return hist

def case(c,hist,a,u,limit,r):
    s=Native(c,a,limit)
    before=s.post('configmaps','ConfigMap','intent',data=dict(count=str(r),tag='old'))
    bad=s.patch(before,count='6')
    live=s.patch(bad,tag='new')
    actual=s.probe(int(live['data']['count']),u,False)
    assert actual>0
    initial=s.stable()
    def read(x):
        if x==7:return units(s.get('limitranges/resources')['spec']['limits'][0]['defaultRequest']['cpu'])
        return s.probe(x,u)
    start=time.perf_counter_ns()
    decision=policy(hist,u,limit,r,None,read,'B')
    latency=time.perf_counter_ns()-start
    # Independent baseline measurements occur only after B commits its decision.
    controls={'direct':dict(plan=int(read(r)==0),cost=1)}
    for mode in ('A','passive','full'):
        controls[mode]=policy(hist,u,limit,r,actual if mode=='full' else None,read,mode)
    assert initial==s.stable()
    if decision['plan'] is not None:
        s.patch(live,count=str(r))
        if decision['plan']:s.probe(r,u,False)
    final=s.snapshot()
    t=Native(c,a,limit)
    obj=t.post('configmaps','ConfigMap','intent',data=dict(count=str(r),tag='old'))
    t.patch(obj,tag='new')
    allowed=t.probe(r,u,False)==0
    goal=t.snapshot()
    return dict(settings=[a,u,limit,r],incident=actual,decision=decision,controls=controls,
                latency=latency,final=final,twin=goal,allowed=allowed)

def main(directory):
    out=Path('native')
    out.mkdir()
    c=Cluster(directory)
    def save(name,res):
        with (out/(name+'.json')).open('x') as f:json.dump(dict(result=res,trace=c.trace),f)
        c.trace=[]
    try:
        hist=calibration(c)
        save('training',hist)
        for i,(a,u,cap,r) in enumerate([(1,2,4,3),(2,2,4,3),(3,1,5,2),
                                        (2,3,5,2),(4,2,3,1),(1,4,3,2)]):
            row=case(c,hist,a,u,cap,r)
            save(str(i),row)
            print(i,row['decision'],row['allowed'],row['final']==row['twin'],flush=True)
    except Exception:
        save('incomplete',None)
        raise
if __name__=='__main__':main(sys.argv[1])
