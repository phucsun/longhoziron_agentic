import json,sys,csv,hashlib
from pathlib import Path
from copy import deepcopy
here=Path(__file__).resolve().parent
base=Path(sys.argv[1]) if len(sys.argv)>1 else here.parents[3]/'.venv-pc17/official21/effect23/structure'
def normalize(spec):
    s=deepcopy(spec)
    md=s.get('template',{}).get('metadata',{})
    if md.get('creationTimestamp') is None:md.pop('creationTimestamp',None)
    if md.get('annotations')=={}:md.pop('annotations')
    return s
def fields(ds,ss):
    attrs=dict(aux=next((v for v in ss['ports'] if v['port']==8081),None),region=next((v for v in ds['template']['spec']['containers'][0].get('env',[]) if v['name']=='REGION'),None))
    return dict(**attrs,replicas=ds['replicas'],affinity=ss['sessionAffinity'],ds=ds['selector'],ss=ss['selector'],
    image=ds['template']['spec']['containers'][0]['image'],strategy=ds['strategy']['type'],port=ss['ports'][0]['port'])
def score(d):
    case,rep,arm=d.name.split('-')
    def read(f):return json.loads((d/(f+'.json')).read_text())
    for f,h in read('checkpoint').items():assert hashlib.sha256((d/f).read_bytes()).hexdigest()==h
    ds='Deployment'
    ss='Service'
    b,l,z=map(read,('before','live','final'))
    t=deepcopy(b)
    t[ds]['spec']['replicas']=2
    if case=='O4':
        t[ss]['spec'].update(sessionAffinity='ClientIP',sessionAffinityConfig={'clientIP':{'timeoutSeconds':10800}})
        t[ds]['spec']['template']['spec']['containers'][0]['env'].append(dict(name='REGION',value='east'))
    else:
        t[ss]['spec']['ports'].append(dict(name='aux',port=8081,protocol='TCP',targetPort=8080))
    def f(obj):return fields(obj[ds]['spec'],obj[ss]['spec'])
    goal=f(t)
    legit=['replicas','aux'] if case=='S3' else ['replicas','affinity','region']
    correct=[k for k,v in goal.items() if f(l)[k]==v]
    def harmful(x):return any(f(x)[k]!=goal[k] for k in correct)
    assert all(k in correct for k in legit if not (case=='O3' and k=='replicas'))
    obj=deepcopy(l)
    harmful_step=False
    for x in read('commits'):
        for kind in (ds,ss):
            if x['uid']==obj[kind]['uid']:obj[kind]['spec']=x['spec']
        harmful_step|=harmful(obj)
    ok=all(t[k]['uid']==z[k]['uid'] and normalize(t[k]['spec'])==normalize(z[k]['spec']) for k in (ds,ss))
    ev=list(map(json.loads,(d/'decisions.jsonl').read_text().splitlines()))
    activated,=[v['count'] for v in ev if v['kind']=='activated']
    seen={b[k]['uid']:normalize(b[k]['spec']) for k in (ds,ss)}
    n=0
    for e in read('sensor'):
        s=normalize(e['spec'])
        n+=int(e['self'] and s!=seen[e['uid']])
        seen[e['uid']]=s
    result=read('result')
    assert n=={'S3':3,'O4':4}[case],(d,n)
    assert (result['trigger']==1)==case.startswith('O')
    assert all(seen[l[k]['uid']]==normalize(l[k]['spec']) for k in (ds,ss))
    template=z[ds]['spec']['template']
    restored='kubectl.kubernetes.io/restartedAt' not in template['metadata'].get('annotations',{})
    return dict(case=case,rep=rep,arm=arm,exact=int(ok),http=int(result['post_http']),pre_http=int(result['pre_http']),
        converged=int(result['converged']),activated=int(activated>0),effects=n,recognized=activated,
        memory=int(template['spec']['containers'][0]['resources']=={}),marker=int(restored) ,
        env=int(not any(e['name']=='DEBUG' for e in template['spec']['containers'][0].get('env',[]))),port=int(z[ss]['spec']['ports'][0]['targetPort']==8080),preserved=sum(f(z)[k]==goal[k] for k in legit),outside=len(legit),
        harm=int(harmful_step or harmful(z)),end_harm=int(harmful(z)),pods_retained=len(set(z['pods'])&set(b['pods'])),
        commits=len(read('commits')),seconds=round(result['seconds'],3),conflict=sum(e['kind'] in ('conflict','refused') for e in ev))
rows=[score(f.parent) for f in sorted(base.glob('*/checkpoint.json'))]
if rows:
    w=csv.DictWriter(sys.stdout,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
