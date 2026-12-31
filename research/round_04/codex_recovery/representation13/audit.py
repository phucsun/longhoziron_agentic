import json,collections,sys
from pathlib import Path
sys.path.insert(0,str(Path('../ident12').resolve()))
from context import reference
A=collections.Counter()
with open('refusals.jsonl','w') as f:
 for x in map(json.loads,open('../ident12/new.jsonl')):
    if x['mode']!='pair':continue
    r=x['root'];Q=list(map(tuple,x['Q']));Y=x['Y'];p=x['out']['match']
    known={tuple(q):y for q,y in zip(Q,Y)}
    B={x['live'][0]} if x['done'] else {known[(0,r,None)]} if (0,r,None) in known else set(range(3))
    T=[(b,c) for b in sorted(B) for c in ([known[(1,r,b)]] if (1,r,b) in known else range(3))]
    assert tuple(x['target']) in T
    assert (len(T)==1)==p['cert']
    if p['cert']:continue
    j=x['target'][0] # scoring only
    missingF=len(B)>1;missingG=(1,r,j) not in known
    cause='both' if missingF and missingG else 'F' if missingF else 'G'
    # Positive control with oracle knowledge of the simulator's functional restriction, not parameters.
    K={(a+b)%3:y for (w,a,b),y in known.items() if w==1}
    a,b,c=x['old'];K[(a+b)%3]=c
    oracle=len(B)==1 and (r+j)%3 in K
    if oracle:assert K[(r+j)%3]==x['target'][1]
    A[cause,oracle]+=1
    print(json.dumps(dict(i=x['i'],cause=cause,targets=T,actual=x['target'],live=x['live'],done=x['done'],receipt_or_archive_B=sorted(B),oracle_family=oracle,reads=p['q'],parent=x['out']['parent'])),file=f)
print(A)
for key in ['both','F','G']:
 D=[x for x in map(json.loads,open('refusals.jsonl')) if x['cause']==key]
 print(key,len(D),sum(z['done'] for z in D),sum(z['live']==z['actual'] for z in D),sum(x['parent']['cert'] for x in D),sum(x['parent']['cert'] and x['parent']['loss']>0 for x in D))
