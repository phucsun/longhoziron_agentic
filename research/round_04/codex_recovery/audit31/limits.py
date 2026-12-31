"""Finite checks of the order limit, adverse witnesses, and a deterministic deeper planning control."""
from itertools import combinations_with_replacement,product
from collections import Counter
from policy31 import envelope,counts_at,order,agrees,compress,fit,materialize
from engines import tree
from forensic import panel,save,actual
from replay import BANK
import csv

def exhaust(k=3):
    curves=list(combinations_with_replacement(range(k+1),k+1))
    tests=0
    for r in range(k+1):
        args=[x for x in range(k+1) if x!=r]
        for roles in product(range(3),repeat=k):
            qs=[x for x,role in zip(args,roles) if role==1]
            coords=[x for x,role in zip(args,roles) if role==2]
            for v in curves:
                rows=[(x,v[x],0) for x in coords]
                R=[w for w in curves if agrees(w,rows)]
                E=envelope(rows,k)
                assert E[0][r]==min(w[r] for w in R) and E[1][r]==max(w[r] for w in R)
                for q in qs:
                    assert Counter(w[q] for w in R)==counts_at(E,q,k)
                target={w[r] for w in R if all(v[q]==w[q] for q in qs)}
                for mode in ('fixed','uniform','guided'):
                    visits=[]
                    def ask(q):
                        assert q in qs and q not in visits
                        visits.append(q)
                        return v[q]
                    # Deliberately arbitrary potentially incorrect proposal under guided scheduling.
                    pred=order(rows,[(R[0],1,1,1)],r,qs,{q:0 for q in qs},k,2,ask,mode)
                    assert pred==(v[r] if len(target)==1 else None)
                    assert len(visits)<=2
                tests+=1
    print('two probes vs complete menu, all k=3 instances',tests)
    # The unrestricted world and the constant world return identical authorized answers.
    v=(1,1,2,1)
    case=order([(1,1,0),(3,1,0)],[],2,[0],{0:0},3,1,lambda q:v[q],'uniform')
    assert case==1 and case!=v[2]
    print('nonmonotonic intervention',v,'pred',case,'truth',v[2])

def witnesses():
    data=panel()
    rivals=[]
    # Explicit alternative completion on each accepted factual transcript.
    for t in csv.DictReader(open('traces.csv')):
        if not t['pred'] or t['arm'] not in ('B','A','veto','Pfirst','Rfirst','OrderGuided'):continue
        c=data[int(t['i'])]['case']
        rows=c['rows']+[(int(q),int(z),c['error']) for q,z in zip(t['q'],t['answers']) if q!='7']
        lo,hi=envelope(rows,6)
        r=c['r']
        for alt in (lo,hi):
            if alt[r]!=int(t['pred']):
                assert agrees(alt,rows) and alt==sorted(alt) and t['arm']!='OrderGuided'
                rivals.append(dict(i=t['i'],arm=t['arm'],b=t['b'],q=t['q'],r=r,plan=t['pred'],
                                   alternative=''.join(map(str,alt)),meter=c['u'] if '7' in t['q'] else 'free'))
                break
    save('witnesses.csv',rivals)
    print('alternative witnesses',len(rivals))

def depth():
    results=[]
    for j in panel():
        c=j['case']
        if c['error']:continue
        r,qs,H=c['r'],c['allowed'],c['history']
        for name in ('A','B'):
            ws=list(materialize(BANK,fit(BANK,H),len(H),c['rows'],name=='B'))
            comp=compress(ws,r,qs)
            for b in (1,2,3):
                def run(engine):
                    calls=[]
                    def read(q):
                        assert q in qs and q not in calls and q!=r and len(calls)<b
                        calls.append(q)
                        return c['answers'][str(q)]
                    return tree(comp,r,qs,b,read,engine),calls
                v,trace=run('depthEnum')
                assert (v,trace)==run('depthDRD')
                if b==1:
                    d=j['decisions'][name]
                    assert v==d['plan'] and trace==([] if d['q']==None else [d['q']])
                y=actual(c['kind'],c['a'],c['u'],r)
                results.append(dict(i=j['i'],arm=name,b=b,plan=v,truth=y,queries=''.join(map(str,trace)),
                                    ok=int(v==y),wrong=int(v is not None and v!=y),cost=len(trace)))
    save('depth.csv',results)
    for m,b in product('AB',(1,2,3)):
        rows=[d for d in results if d['arm']==m and d['b']==b]
        greedy=[d for d in csv.DictReader(open('traces.csv')) if d['arm']==m and int(d['b'])==b and d['group']!='noisy']
        assert len(rows)==len(greedy)==84
        print('depth',m,b,'ok/wrong/cost',*(sum(int(t[k]) for t in rows) for k in ('ok','wrong','cost')),
              'greedy',*(sum(int(t[k]) for t in greedy) for k in ('ok','wrong','cost')),
              'changed traces',sum(l['queries']!=r['q'] for l,r in zip(rows,greedy)))
if __name__=='__main__':
    exhaust()
    witnesses()
    depth()
