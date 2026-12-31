"""Offline paired decompositions. No estimates of deployment risk."""
from collections import Counter
from fractions import Fraction
import csv
from forensic import panel,save
from check31 import programs,compatible,compare,read

def cross():
    decisions=read('traces.csv')
    records=panel()
    banks=programs()
    cross,sides=[],[]
    for i,j in enumerate(records):
        c=j['case']
        H,r=c['history'],c['r']
        sources={t['arm']:t for t in decisions if int(t['i'])==i and t['b']=='1'}
        pool=[v for vs in banks for v in vs if compatible(v,c['rows'])]
        narrow=[v for vs in banks if all(any(w[7]==u and compatible(w,rs) for w in vs) for rs,u in H)
                for v in vs if compatible(v,c['rows'])]
        for source in ('A','B','Pfirst','MI','EC2'):
            t=sources[source]
            obs=[(int(q),int(z),0 if q=='7' else c['error']) for q,z in zip(t['q'],t['answers'])]
            for support,models in [('R',pool),('P',narrow)]:
                ans=compare(models,obs,r)
                if (source,support) in [('A','R'),('B','P'),('Pfirst','R'),('MI','P'),('EC2','P')]:
                    assert ans==t['pred']
                cross.append(dict(i=i,source=source,certificate=support,ok=int(ans==t['truth']),
                                  wrong=int(bool(ans) and ans!=t['truth']),pred=ans,cost=t['cost']))
        if not any(d['pred'] for d in decisions if int(d['i'])==i and d['b']=='0' and d['arm']=='OrderUniform'):
            # Actual attainable release given one query per side. Labels stay in evaluator.
            from itertools import combinations_with_replacement
            monotone=[v for v in combinations_with_replacement(range(7),7) if compatible(v,c['rows'])]
            sides.append(tuple(any(compare(monotone,[(q,c['answers'][str(q)],c['error'])],r)
                            for q in c['allowed'] if q<7 and (q<r)==direction) for direction in [True,False]))
    print('actual attainable left/right among initially ambiguous',dict(Counter(sides)))
    save('cross.csv',cross)
    for source,cert in dict.fromkeys((a['source'],a['certificate']) for a in cross):
        s=[a for a in cross if (a['source'],a['certificate'])==(source,cert)]
        print(source,cert,*(sum(int(a[k]) for a in s) for k in ('ok','wrong','cost')))
    subset=read('identity.csv')
    paired=[]
    for arm,ref in [('B','A'),('Pfirst','A'),('Rfirst','A'),('FreqR','A'),('OrderGuided','OrderUniform'),
                    ('OrderGuided','OrderFixed'),('B','veto'),('B','MI'),('B','enum')]:
        for b in range(4):
            x,y=({d['i']:d for d in decisions if d['b']==str(b) and d['arm']==m} for m in [arm,ref])
            for group in ('all','P','R-P','out'):
                s=[t['i'] for t in subset if group=='all' or group==('P' if int(t['inP']) else 'R-P' if int(t['inR']) else 'out')]
                def total(z,k):
                    return sum(int(z[i][k]) for i in s)
                paired.append(dict(arm=arm,ref=ref,b=b,subset=group,n=len(s),
                                   ok=total(x,'ok'),wrong=total(x,'wrong'),cost=total(x,'cost'),
                                   refok=total(y,'ok'),refwrong=total(y,'wrong'),refcost=total(y,'cost'),
                                   win=sum(x[i]['ok']>y[i]['ok'] for i in s),loss=sum(x[i]['ok']<y[i]['ok'] for i in s),
                                   query_diff=sum(x[i]['q']!=y[i]['q'] for i in s),plan_diff=sum(x[i]['pred']!=y[i]['pred'] for i in s)))
    save('pairs.csv',paired)

def frontier():
    agg=read('panel.csv')
    rows=[]
    # Outcome-independent randomization, x is a pre-decision probability applied to every row.
    for arm in dict.fromkeys(d['arm'] for d in agg):
        pts=[tuple(int(d[k]) for k in ('correct','wrong','probes')) for d in agg if d['arm']==arm]
        for k,levels in [(2,(77,104)),(0,(26,34,44,49,65))]:
            for t in levels:
                opts=[]
                for b,(l,r) in enumerate(zip(pts,pts[1:])):
                    if l[k]==r[k]:continue
                    a=Fraction(t-l[k],r[k]-l[k])
                    if 0<=a<=1:
                        ok,bad,cost=[u+a*(v-u) for u,v in zip(l,r)]
                        opts.append((cost,-ok,bad,b,a))
                if not opts:continue
                cost,neg,bad,b,a=min(opts)
                rows.append(dict(arm=arm,match='cost' if k else 'correct',value=t,low=b,p_high=a,ok=float(-neg),
                                 wrong=float(bad),risk=float(bad/(bad-neg)),probes=float(cost)))
    save('frontier.csv',rows)
    for d in rows:
        if d['arm'] in ('A','B','MI','veto','OrderUniform','Pfirst'):
            print(d['arm'],d['match'],d['value'],' '.join(f"{d[k]:.3f}" for k in ['ok','wrong','risk','probes']))
if __name__=='__main__':
    cross()
    frontier()
