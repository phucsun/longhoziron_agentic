import json,csv
from pathlib import Path
from collections import defaultdict,Counter
def table(name):
    return [x.split() for x in Path(name+'22.txt').read_text().splitlines()[1:]]
records={}
for base in ['pilot17','live18','audit19','unified20']:
    for f in Path('..',base).rglob('*.json*'):
        if f.suffix not in ['.jsonl','.json']:continue
        rows=map(json.loads,f.read_text().splitlines()) if f.suffix=='.jsonl' else [json.loads(f.read_text())]
        for r in rows:
            if not isinstance(r,dict) or 'namespace' not in r:continue
            n=r['namespace']
            assert n not in records,n
            records[n]=(str(f),r)
pods=defaultdict(list)
objs=defaultdict(list)
for n,name,uid,*_ in table('pods'):pods[n].append(uid)
for n,*o in table('objects'):objs[n].append(o)
tot=Counter()
with open('audit22.csv','w') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow(['namespace','uid','status','pods','deployments','rs','configmaps','evidence'])
    for n,uid,state in table('namespaces'):
        f,r=records.get(n,('',{}))
        counts=Counter(o[0] for o in objs[n])
        if n in ('default','kube-system','kube-public','kube-node-lease','local-path-storage'):group='protected'
        elif n.startswith('lhai-'):group='review-smoke'
        elif not f:group='hold-no-record'
        elif 'error' in r:group='hold-error'
        elif 'import_failure' in f:group='hold-duplicate'
        elif 'agent/' in f or 'bounded/' in f or 'task' in f:group='review-local'
        elif not any(o[0]=='ConfigMap' and o[1]=='demo' and o[2]==r.get('end',{}).get('uid') for o in objs[n]):group='hold-check-uid'
        elif pods[n]:
            ids={o['uid'] for o in (r.get('pod_end') or {}).get('objects',[])}
            group='finished-running' if set(pods[n])<=ids and r.get('finish') else 'hold-active'
        elif r.get('finish') and all(o[3]=='0' for o in objs[n] if o[0] in ['Deployment','ReplicaSet']):group='finished-idle'
        else:group='review'
        tot[group,'ns']+=1
        tot[group,'pods']+=len(pods[n])
        w.writerow([n,uid,group,len(pods[n]),counts['Deployment'],counts['ReplicaSet'],counts['ConfigMap'],f])
print(tot)
