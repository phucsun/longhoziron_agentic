from model import *
from generate import create
counts=Counter()
for r in map(json.loads,open('../representation13/fresh.jsonl')):
 a=r['R']['all'];m=r['regime']
 if m=='drift':
    tr,D,p,e,Q,l,Y,t,T=create(r['i'],6,m)
    counts['drift contradictions']+=not lookup(infer(tr[-1]),D[-1][:3])
    if a['bad']:
        counts['bad drift writes',a['writes']]+=1
        counts['bad healthy']+=l==t
        assert lookup(infer(tr[-1]),D[-1][:3])
 if m=='normal':
    counts['unique']+=max(r['num'])==1
    counts['all vs one',a['ok']-r['R']['one']['ok']]+=1
 if m=='hidden':counts['bad hidden']+=a['bad']
print(counts)
# paired actual cost interpolation via randomized policies chosen before case observation
rows=list(map(json.loads,open('held.jsonl')))
for key in ('joint','independent'):
 for b,c in [(0,3),(2,1),(2,3)]:
    z=[x for x in rows if x[2:6]==['recur',key,b,c]]
    print(key,b,c,sum(len(x[9]) for x in z),sum(len(x[8] or {}) for x in z),sum(x[8]!=None for x in z))
