"""Score after closure. Reconstruct target independently of design.response."""
from collections import Counter
from itertools import product
import json,csv
from active import *
def reference(g,x,a,u):
    v=dict(sum=sum([a]*x+[u]),peak=max(sum([a]*x),u),reverse=sum([u]*x+[a]),
           interaction=sum([a]*x)+len(range(min(x,u))),outside=u+(0 if x<2 else a))
    return min(6,v[g])

def score():
    out=[]
    for line in open('confirmation.jsonl'):
        j=json.loads(line)
        c=j['case']
        x=c['rows'][-1][0]
        real=tuple(reference(c['kind'],v,c['a'],c['u']) for v in range(7))
        assert all(abs(real[v]-z)<=eps for v,z,eps in c['rows'])
        truth=real[c['r']]
        def supported(es):
            return any(v==real and u==c['u'] for e,a,u,v in compatible(es,[],6))
        inside=supported(GRAMMAR)
        linked=supported(transfer(GRAMMAR,c['history'],6))
        for name,d in j['decisions'].items():
            pred=d['plan']
            wrong=int(pred is not None and pred!=truth)
            if d['q'] is not None:
                assert d['q'] in c['allowed'] and d['q']!=c['r']
                assert d['answer']==c['answers'][str(d['q'])]
            out.append(dict(i=j['i'],group=c['group'],arm=name,grammar=int(inside),support=int(linked),
                       ok=int(pred==truth),wrong=wrong,abstain=int(pred is None),harm=int(real[x]==truth and wrong),
                       conflict=int(d['state']=='conflict'),cost=d['cost'],truth=truth,pred=pred,q=d['q'],drd=int(d['drd'])))
    assert len(out)==96*14
    with open('metrics.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(out[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    groups=list(dict.fromkeys(r['group'] for r in out))
    print('policy',*groups,'| ok wrong abstain harm conflict cost DRD')
    for arm in dict.fromkeys(r['arm'] for r in out):
        s=[r for r in out if r['arm']==arm]
        print(arm,*(sum(r['ok'] for r in s if r['group']==g) for g in groups),'|',
              *(sum(r[k] for r in s) for k in 'ok wrong abstain harm conflict cost drd'.split()))
    print('B group grammar support ok wrong abstain harm conflict cost unsupported_detected')
    for g in groups:
        s=[r for r in out if r['arm']=='B' and r['group']==g]
        print(g,*(sum(r[k] for r in s) for k in 'grammar support ok wrong abstain harm conflict cost'.split()),
              sum(r['conflict'] for r in s if not r['support']))
    for other in ['A','passive','enum','direct','IG','EC2','DRD']:
        a,b=([r for r in out if r['arm']==arm] for arm in (other,'B'))
        print(other,'vs B',dict(Counter((l['ok'],r['ok']) for l,r in zip(a,b))),
              'changed plan',sum(l['pred']!=r['pred'] for l,r in zip(a,b)),
              'changed input',sum(l['q']!=r['q'] for l,r in zip(a,b)))
if __name__=='__main__':score()
