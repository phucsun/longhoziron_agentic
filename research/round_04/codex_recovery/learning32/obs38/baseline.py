import json,time,statistics,hashlib,os,tempfile
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import tiktoken
def tokens():
    cache=tempfile.TemporaryDirectory()
    os.environ['TIKTOKEN_CACHE_DIR']=cache.name
    url='https://openaipublic.blob.core.windows.net/encodings/cl100k_base.tiktoken'
    p=Path(cache.name)/hashlib.sha1(url.encode()).hexdigest()
    data=Path('/tmp/lhai38.tiktoken').read_bytes()
    assert hashlib.sha256(data).hexdigest()=='223921b76ee99bde995b7ff738513eef100fb51d18c93597a113bcffe865b2a7'
    p.write_bytes(data)
    return tiktoken.get_encoding('cl100k_base')
def pack(o):return json.dumps(o,separators=(',',':'),sort_keys=True)
def of(D,k):return [r for r in D if r[0]==k]
def state(D):
    cm,q=of(D,'late')
    return [{o['metadata']['name']:o['data'] for o in cm[5]['items'] if o['metadata']['name']!='kube-root-ca.crt'},int(q[5]['spec']['hard']['configmaps'])]
def split(d):
    # public executor actions and responses only, no sync or other writers
    return [r for r in d if r[0] in ('agent','intent')]
def examples():
    for x in (2,3):
        for h,m in product([3,4],['blue','green']):
            def read(k):return json.loads(Path(f'raw/{h}-{m}-{x}-{k}.json').read_text())
            d=read('none')
            yield x,d,{k:state(read(k)) for k in ('mode','quota','none')}
def old(r):
    o=r[5]
    return o['data']['mode'] if 'data' in o else int(o['spec']['hard']['configmaps'])
def echo(r):return int(r[5]['status']['hard']['configmaps'])
def memory(d,method):
    pre=of(d,'before')
    actions=split(d)
    cmds=[r[1:4] for r in actions]
    # keep first attempt per logical intent to reconstruct replay order
    intents=list({r[3]['metadata']['name']:r[3]['data'] for r in of(d,'intent')}.items())
    if method=='responses':return [r[5] for r in actions]
    if method=='history':return [r[1:6] for r in actions]
    if method=='all':return [r[:6] for r in d if r[0] in ('before','after','agent','intent')]
    if method=='stack':return [[a[1:4],b[5]] for a,b in zip(of(d,'agent'),pre)]
    if method=='snapshot':return [r[5] for r in pre]
    opts={'schema':(1,1,0),'dep':(0,1,1),'first':(1,0,1),'passive':(0,0,1),'lateOnly':(0,0,0),'firstBare':(1,0,0)}
    a,b,e=opts[method]
    return [old(pre[0]) if a else None,old(pre[1]) if b else echo(of(d,'agent')[1]) if e else None,intents]
def decode(mem,method):
    if method in ('responses','history','all'):
        if method=='all':
            before=[r for r in mem if r[0]=='before']
            obs=[r[5] for r in mem if r[0] in ('agent','intent')]
        else:obs=mem if method=='responses' else [r[4] for r in mem]
        a=before[0][5]['data']['mode'] if method=='all' else None
        b=int(obs[1]['status']['hard']['configmaps'])
        if method=='all':b=old(before[1])
        # Known create schema. k8s status.details.name may identify quota rather than intent.
        return a,b,contract()
    if method in ('stack','snapshot'):
        a,b=mem if method=='snapshot' else [z[1] for z in mem]
        return a['data']['mode'],int(b['spec']['hard']['configmaps']),contract()
    return mem
def contract():return [(f'intent-{j}',{'index':str(j)}) for j in range(4)]
def plan(current,record,k):
    C,H=current
    C={name:item.copy() for name,item in C.items()}
    a,b,intents=record
    if k=='mode':
        if a is None:return None
        C['settings']['mode']=a
    if k=='quota':
        if b is None:return None
        H=b
        for key,data in intents:
            if key not in C and len(C)+1<H:C[key]=data
    return [C,H]
def api(d,m):
    pick={'all':['before','after'],'stack':['before'],'snapshot':['before'],'schema':['before']}
    if m in ('first','dep','firstBare'):return [of(d,'before')[int(m=='dep')]]
    return [r for r in d if r[0] in pick.get(m,[])]
def report(methods,select=lambda x:True):
    enc=tokens()
    for m in methods:
        Z=[]
        for x,d,truth in examples():
            if not select(x):continue
            cur=state(d)
            extra=api(d,m)
            t=time.process_time_ns()
            for _ in range(50):s=pack(memory(d,m))
            log=(time.process_time_ns()-t)/50000
            for k,goal in truth.items():
                t=time.process_time_ns()
                for _ in range(50):pred=plan(cur,decode(json.loads(s),m),k)
                cpu=(time.process_time_ns()-t)/50000
                Z.append([pred==goal,pred is None,pred is not None and pred!=goal,goal==cur,len(s.encode()),len(enc.encode_ordinary(s)),len(extra),sum(r[-1] for r in extra),log,cpu,sum(r[-1] for r in of(d,'late'))])
        print(m,*[sum(a) if i<4 else round(statistics.mean(a),2) for i,a in enumerate(zip(*Z))])
if __name__=='__main__':
    report('lateOnly stack snapshot history responses all schema dep first passive firstBare'.split())
    for x,d,t in examples():
        cur=state(d)
        assert all(v[0]['settings']['revision']=='two' for v in t.values())
        assert list(dict.fromkeys(r[3]['metadata']['name'] for r in of(d,'intent')))==[k for k,_ in contract()]
        print(x,len(split(d)),len(of(d,'intent'))-4,round(sum(r[-1] for r in split(d)),2),echo(of(d,'agent')[1]),cur==t['quota'])
