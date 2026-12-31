"""Replay the adapter's certificate gate before submitting any field change.
No transport errors or independent health validation are modeled."""
from data import *
from collections import Counter
from decision import end
S=Counter()
for line in open('panel.jsonl'):
 d=json.loads(line);x=d['x'];v=x['v']
 for name in ['robust','modelGuard','decision2','ec22fixed']:
    z=d['R'][name]
    if name=='robust':
        p,c,q=choose(x['root'],v,x['u'],x['archive'],2,x['answers'].__getitem__)
        assert c==z['c'] and q==z['a'] and {str(j):b for j,b in p.items()}==z['p']
    patch={int(j):b for j,b in z['p'].items()} if z['c'] else {}
    for late in (False,True):
        h=[(k,99 if late else t) for k,t in x['hidden']]
        final=end(h,x['u'],v,patch)
        loss=sum(b!=t for b,t in zip(final,x['truth']))
        assert (loss==0)==(z['c'] and z['late' if late else 'stable']==0)
        print(json.dumps(dict(i=x['i'],method=name,late=late,submit=z['c'],writes=len(patch),loss=loss)))
