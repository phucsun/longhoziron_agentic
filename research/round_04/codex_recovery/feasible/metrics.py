from common import *
from c5 import Cube,audit,orders,pick
def risk(points,cov):
    groups=collections.defaultdict(list)
    for y,v in points:groups[v].append(y)
    left=n=len(points)*cov;e=0
    for v in sorted(groups,reverse=True):
        z=groups[v];u=min(left,len(z))
        e+=u*statistics.mean(z);left-=u
    return 100*e/n
def base(s,w,arms,v4):
    lab=Cube(w,[arms['DIV'][0][0],I.M.rules(s)[0]])
    assert lab.states[lab.targets[1]]==w['rt']
    zero=report(0,w['rt'],w)
    assert zero['inv']==zero['loss']==zero['bad']==0
    out=dict(h0=[report(0,lab.states[lab.base],w)])
    for n in ('support','early','cover','constrained','union'):
        out[n]=audit(lab,w,[v4['plans'][n+'-'+str(b)] for b in range(1,4)])
    ranks=orders(lab.ids,s)
    for n in ('DIV','TGTA'):
        g=Cube(w,[h for h,_ in arms[n]])
        D={q:g.effect(q)[0] for q in g.ids}
        out[n]=audit(lab,w,[[sorted(p,key=lambda i:(D[i],p[i]),reverse=True)[:b] for p in ranks] for b in (1,2,3)])
    return out
def build():
    old=rows('../v4_sau.jsonl')
    a5=rows('c5.jsonl');a6=rows('c6.jsonl');a7=rows('c7.jsonl')
    v1=rows('../v1.jsonl')
    for args,o,r,p,u,d in zip(load(),old,a5,a6,a7,v1,strict=True):
        s,w,arms=args
        assert all(z['seed']==s for z in (o,r,p,u,d))
        m=base(s,w,arms,o)
        for k in ('DIV','TGTA'):assert [x['loss'] for x in m[k]]==d['arms'][k]['D']
        for k in ('support','early','cover','constrained','union'):assert [x['loss'] for x in m[k]]==o['arms']['h0'][k]
        for k,z in r['arms'].items():m[k]=z['metrics']
        assert [x['loss'] for x in m['bundle']]==d['arms']['DIV']['joint']
        for k,z in p['arms'].items():m[k]=z['metrics'];m[k+'-mbr']=[z['mbr']]
        assert m['guard']==u['arms']['old-hybrid']
        m.update(u['arms'])
        assert m['product']==m['bundle']
        print(json.dumps(dict(seed=s,damage=r['damage'],m=m)))
def show():
    data=rows('metrics.jsonl')
    assert len(data)==12
    def avg(r,n,k='loss'):return statistics.mean(x[k] for x in r['m'][n])
    for k in data[0]['m']:
        sums=[sum(avg(x,k,n) for x in data) for n in ('loss','bad','broken','lost','inv','legit')]
        print(k,*[round(v,3) for v in (100*(1-sums[0]/151),*sums)])
    for a,b in [('product','constrained'),('guard','plain'),('guard','constrained'),('new-update','guard'),('new-update','constrained')]:
        print(a,b,ci(data,lambda x:avg(x,b)-avg(x,a)),[x['seed'] for x in data if avg(x,b)>avg(x,a)],[x['seed'] for x in data if avg(x,b)<avg(x,a)])
    for k in ('plain','guard'):
        z=rows('c6.jsonl');points=[x for r in z for x in r['arms'][k]['risk']]
        print(k,len(points),[risk(points,c) for c in (.5,.75,1)],sum(r['arms'][k]['seconds'] for r in z),sum(r['arms'][k]['build'] for r in z))
    for r in ['bundle','product']:print(r,sum(x['arms'][r]['seconds'] for x in rows('c5.jsonl')))
    print('c7',sum(x['seconds'] for x in rows('c7.jsonl')))
if __name__=='__main__':
    if len(sys.argv)==1:build()
    else:show()
