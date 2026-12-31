"""Post hoc only. Partition decisions using factual observations before opening twins."""
from collections import Counter, defaultdict
from pathlib import Path
import json

def record(i,arm):
    return json.loads(Path(f'raw/{i:03}-{arm}.json').read_text())

def identified(rows,u,ref,k):
    # Unknown nonnegative integer slope. Inputs, outcomes and shock are nonnegative integers.
    positive=[(x,y) for x,y,_ in rows if x>0]
    if any(y<k for _,y in positive):
        return True
    lower=max(((k-u+x-1)//x for x,_ in positive),default=0)
    return ref==0 or u+lower*ref>=k

indist=defaultdict(list)
ambiguous=[]
plans=[]
for i in range(120):
    r=record(i,'envelope')
    p=r['features']
    # Only the acquired sensor is used here. No missing observation is imputed.
    if r['reads']:
        u,=r['reads']
        assert identified(p['rows'],u,p['ref'],p['cap'])==(r['y'] is not None)
        key=json.dumps([p['rows'],p['history'],p['ref'],p['cap'],u])
        indist[key].append(i)
    if r['y'] is None:
        assert r['reads']
        ambiguous.append(i)
    before=r['initial']
    partial=before | {'x':p['ref']}
    if r['y'] is not None:
        partial['y']=r['y']
    plans.append((before,partial))
goals=[record(i,'twin')['goal'] for i in range(120)]
loss=0
for ids in indist.values():
    targets=Counter(goals[i]['y'] for i in ids)
    if len(targets)>1:
        loss+=len(ids)-max(targets.values())
        print('same input including history and demand, different twins',ids,dict(targets))
print('minimum errors witnessed by collisions',loss)
print('envelope undecided',ambiguous)
print('partial replay only',sum(p==g for (_,p),g in zip(plans,goals)),
      'harm',sum(any(b[k]==g[k]!=p[k] for k in b) for (b,p),g in zip(plans,goals)),
      'extra root edits',len(ambiguous))
