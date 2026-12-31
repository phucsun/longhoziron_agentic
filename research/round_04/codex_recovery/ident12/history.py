"""Descriptive response bounds per controller/context and horizon. Incomplete observation is not failure."""
from collections import defaultdict
import json,sys
def estimate(history,tau):
    groups=defaultdict(list)
    for x in history:
        g=(x['controller'],x['context'])
        # Interval (last known incomplete, first witnessed complete].
        left,right=x['left'],x['right']
        groups[g].append((left,right))
    for g,z in groups.items():
        yes=sum(b is not None and b<=tau for a,b in z)
        no=sum(a>=tau for a,b in z)
        yield g,yes,len(z)-no,len(z)
def read(path):
    # First observed completion, not first actual internal reconciliation.
    track={}
    for row in map(json.loads,open(path)):
        if 'expected_uid' not in row:continue
        key=row['expected_uid'],row['expected_generation']
        v=track.setdefault(key,dict(controller=key[0],context=str(row['n']),left=0,right=None))
        if row['label']=='observed_complete':v['right']=row['elapsed']
        if row['label']=='unresolved':v['left']=row['elapsed']
    return list(track.values())
if __name__=='__main__':
    if len(sys.argv)>1:
        print(list(estimate(read(sys.argv[1]),float(sys.argv[2]))))
    else:
        for f in ['dev.jsonl','new.jsonl']:
            for mode in ['tables','shift']:
                rows=[r for r in map(json.loads,open(f)) if r['mode']==mode]
                # Sample at ticks 2,4,6,8,10 then right-censor.
                history=[]
                for r in rows:
                    time=next((t for t in range(2,11,2) if t>=r['delay']),None)
                    history.append(dict(controller='first',context='pooled',left=time-2 if time else 10,right=time))
                print(f,mode,list(estimate(history,5)),sum(r['done'] for r in rows))
