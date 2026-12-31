"""Offline assertions and paired scoring of completed traces only."""
from pathlib import Path
import json,hashlib,csv,sys
here=Path(__file__).resolve().parent
root=here.parents[3]/'.venv-pc17/official21/script22'
def view(ob):
    d=ob['Deployment']['spec']
    s=ob['Service']['spec']
    c=d['template']['spec']['containers'][0]
    r=c['resources']
    a=d['template']['metadata'].get('annotations',{})
    return dict(replicas=d['replicas'],affinity=s['sessionAffinity'],selectorD=d['selector'],selectorS=s['selector'],
                port=s['ports'][0]['port'],image=c['image'],strategy=d['strategy']['type'],
                target=s['ports'][0]['targetPort'],request=r.get('requests',{}).get('memory'),
                limit=r.get('limits',{}).get('memory'),restart=a.get('kubectl.kubernetes.io/restartedAt'))
rows=[]
seq=set()
for rep in range(1,4):
 for mode in ('create','apply'):
  for arm in ('original','ours'):
    name=f's22-{arm}-{mode}-{rep}'
    dr=root/name
    if arm=='ours':
        name=name.replace('s22-','c22-')
        dr=root.parent/'canonical22'/name
    def load(n):return json.loads((dr/(n+'.json')).read_text())
    for line in (dr/'SHA256SUMS').read_text().splitlines():
        sha,file=line.split()
        assert hashlib.sha256((dr/file).read_bytes()).hexdigest()==sha
    events=list(map(json.loads,(dr/'trace.jsonl').read_text().splitlines()))
    assert events[-1]['kind']=='finished' and events[0]['ns']==name
    actions=[e for e in events if e['kind']=='action']
    seq.add(tuple(x['command'].replace(name,'NS') for x in actions))
    assert len(actions)==3
    up=next(e['updates'] for e in events if e['kind']=='outside')
    overlap=max(u['start'] for u in up)<min(u['end'] for u in up)
    before,live,end=map(lambda n:view(load(n)),('before','live','final'))
    assert (before['request'],before['limit'],before['restart'])==(None,None,None)
    assert (live['request'],live['limit'],live['target'])==('256Mi','512Mi',9999) and live['restart']
    assert before['replicas']==1 and before['affinity']=='None' and before['target']==8080
    assert live['replicas']==2 and live['affinity']=='ClientIP'
    keep=('replicas','affinity','selectorD','selectorS','port','image','strategy')
    assert all(before[k]==live[k] for k in keep[2:])
    undos=[e for e in events if e['kind']=='undo']
    post=[view(load('undo'+str(i))) for i in range(len(undos))]+[end]
    harm=any(v[k]!=live[k] for v in post for k in keep)
    preserved=[live[k]==end[k] for k in keep[:2]]
    removed=[end[k] is None for k in ('request','limit','restart')]
    rows.append(dict(arm=arm,mode=mode,rep=rep,stack=actions[-1]['depth'],undos=len(undos),overlap=int(overlap),
        clean=int(all(removed)),removed=sum(removed),memory=int(all(removed[:2])),restart=int(removed[2]),
        lost=2-sum(preserved),harm=int(harm),preserved=sum(preserved),replicas=int(preserved[0]),affinity=int(preserved[1]),
        port=int(end['target']==before['target']),complete=int(all(removed) and all(preserved) and end['target']==before['target']),
        converged=int(not any(e['kind']=='rollout_failed' for e in events))))
assert len(rows)==12 and len(seq)==1
w=csv.DictWriter(sys.stdout,fieldnames=rows[0])
w.writeheader()
w.writerows(rows)
