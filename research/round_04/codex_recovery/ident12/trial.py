from context import match,reference
from bench import run,sample
import json
for mode in ['tables','wrong_parent','pair','memory','shift']:
 for i in range(1020000,1020480):
    root,old,live,Q,done,Y,t,d=sample(i,mode)
    data=run(i,mode)
    for key in ['match','reference','no_event','owned','one','record_first']:
        method=reference if key=='reference' else match
        if key=='record_first':
            # Same access. Spend both reads on the last two records first.
            p,_=match(root,old,live,Q,done,Y.__getitem__,budget=0,side=[(Q[j],Y[j]) for j in [4,5]])
            calls=[4,5]
        else:
            p,calls=method(root,old,live,Q,done and key!='no_event',Y.__getitem__,budget=1 if key=='one' else 2,writable=key!='owned')
        loss=sum((p or {}).get(j,x)!=t[j] for j,x in enumerate(live))
        if mode!='memory' and p!=None:assert not loss
        if key=='match':original=p
        if key=='reference':assert original==p
        data['out'][key]=dict(cert=p!=None,loss=loss,edits=len(p or {}),q=calls)
    print(json.dumps(data))
