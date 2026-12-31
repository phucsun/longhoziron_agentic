"""Read-only audit of archived decisions. Truth is used here for diagnosis only."""
from pathlib import Path
import json, csv, sys
from collections import Counter, defaultdict
from itertools import product
from fractions import Fraction
ROOT=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(ROOT/'active30'),str(ROOT/'robust25')]
from independent import actual,all_f,vectors,matches
from compact import compact
from policy import plan,follow
import active

def save(name,rows):
    with open(name,'w',newline='') as f:
        w=csv.DictWriter(f,rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def panel():
    return [json.loads(line) for line in (ROOT/'active30/confirmation.jsonl').read_text().splitlines()]

def verdict(ws,r):
    return ''.join(map(str,sorted({v[r] for v in ws}))) or 'X'

def exact(ws,r,qs,error):
    # Independently recompute prior-weighted mass with rational arithmetic.
    scores={}
    for q in qs:
        groups=defaultdict(Counter)
        e=error if q!=7 else 0
        for v,n in Counter(ws).items():
            possible=range(max(0,v[q]-e),min(6,v[q]+e)+1)
            for z in possible:
                groups[z][v[r]]+=Fraction(n,len(possible))
        scores[q]=sum(sum(g.values()) for g in groups.values() if len(g)==1)
    if len({v[r] for v in ws})<=1 or not any(scores.values()):
        return None,scores
    return max(qs,key=scores.get),scores

def guard(ws,r,qs,read):
    worlds=[(v[r],v,i) for i,v in enumerate(ws)]
    weights={w:1 for w in worlds}
    # Guard's one-read optimum is invariant to every positive prior.
    visits=[]
    def ask(q):
        visits.append(q)
        return read(q)
    pred=compact(worlds,weights,1,qs,ask)
    full=plan(worlds,weights,1,qs,'guard')
    assert pred==follow(full,read)
    assert visits==([full[0]] if isinstance(full,tuple) else [])
    return f"{visits[0] if visits else '-'}>{pred if pred is not None else '-'}"

def inspect():
    table,errors,forcing=[],[],[]
    data=panel()
    metrics={int(d['i']):d for d in csv.DictReader(open(ROOT/'active30/metrics.csv')) if d['arm']=='B'}
    assert len(data)==len(metrics)==96 and len(all_f)==63
    for j in data:
        i,c,D=j['i'],j['case'],j['decisions']
        b=D['B']
        r,qs,h=c['r'],c['allowed'],c['history']
        def read(q):
            assert q in qs and q!=r
            return c['answers'][str(q)]
        act=tuple(actual(c['kind'],c['a'],c['u'],x) for x in range(7))+(c['u'],)
        y=act[r]
        assert matches(act,c['rows']) and int(metrics[i]['truth'])==y
        assert all(abs(act[q]-read(q))<=(0 if q==7 else c['error']) for q in qs)
        def fit(f):
            return sum(not any(v[7]==u and matches(v,rows) for v in vectors(f)) for rows,u in h)
        violations={f:fit(f) for f in all_f}
        by_f={f:[v for v in vectors(f) if matches(v,c['rows'])] for f in all_f}
        def pool(k):
            return [v for f in all_f if violations[f]<=k for v in by_f[f]]
        P,R=pool(0),pool(len(h))
        assert (act in P)==int(metrics[i]['support']) and (act in R)==int(metrics[i]['grammar'])
        assert Counter(P)==Counter(v+(u,) for e,a,u,v in active.compatible(
            active.transfer(active.GRAMMAR,h,6),c['rows'],6))
        q,scores=exact(P,r,qs,c['error'])
        assert q==b['q'], (i,q,b['q'],scores)
        z=None if q is None else read(q)
        after=P if q is None else [v for v in P if abs(v[q]-z)<=(0 if q==7 else c['error'])]
        ends=sorted({v[r] for v in after})
        derived=dict(q=q,cost=int(q!=None),answer=z,remaining=len(after),end=ends,
                     state='conflict' if not after else 'act' if len(ends)==1 else 'ambiguous',
                     actions=sorted({v[r] for v in P}),plan=ends[0] if len(ends)==1 else None,
                     worlds=len(P),history_fit=sum(not n for n in violations.values()),
                     syntax=sum(bool(by_f[f]) and not violations[f] for f in all_f))
        for key in ('B','enum','frequency','DRD'):
            assert all(D[key][k]==v for k,v in derived.items()),(key,i)
        route='separator' if b['separators'] else 'DRD' if b['drd'] else 'bounded' if len(b['actions'])>1 else 'stop'
        table.append(dict(i=i,route=route,truth=y,P=len(P),R=len(R),inP=int(act in P),inR=int(act in R),
                          queried=q,answer=z,plan=b['plan'],state=b['state'],best=max(scores.values()),
                          tied=sum(x==max(scores.values()) for x in scores.values()),matched=1))
        bad=b['plan']
        if bad is None or bad==y:continue
        assert not c['error']
        def after_q(ws,q):
            return ws if q is None else [v for v in ws if v[q]==read(q)]
        def show(ws):
            return verdict(after_q(ws,q),r)
        prefixes=[]
        for n in range(len(h)+1):
            es=active.transfer(active.GRAMMAR,h[:n],6)
            ws=active.compatible(es,c['rows'],6)
            prefixes.append(f"{len(es)}/{len(ws)}/{int(any(v+(u,)==act for e,a,u,v in ws))}")
        survivors=Counter((repr(e),a,u) for e,a,u,v in ws if q is None or (v+(u,))[q]==z)
        # Oracle inclusion test only. Hold the B trace fixed, union all parameterizations.
        extra=[v for a,u in product(range(7),repeat=2)
               if matches(v:=tuple(actual(c['kind'],a,u,x) for x in range(7))+(u,),c['rows'])]
        errors.append(dict(i=i,truth=act,r=r,rows=c['rows'],target=y,plan=bad,q=q,z=z,
                           prefix=prefixes,survivors=list(survivors),P=show(P),drop1=show(pool(1)),R=show(R),
                           P_plus_oracle=show(P+extra),oracle_only=show(extra),
                           guardP=guard(P,r,qs,read),guardDrop1=guard(pool(1),r,qs,read),guardR=guard(R,r,qs,read)))
        for x in qs:
            alt=after_q(P,x)
            forcing.append(dict(i=i,x=x,z=read(x),P=verdict(alt,r),R=verdict(after_q(R,x),r),
                                rejects_bad=int(all(v[r]!=bad for v in alt)),empty=int(not alt),
                                rescues=int(verdict(alt,r)==str(y)),rejects_final=int(not after_q(after_q(P,q),x))))
    assert len(errors)==5
    save('identity.csv',table)
    save('errors.csv',errors)
    save('forced.csv',forcing)
    print('matched B, enum, frequency, DRD',len(table),Counter(t['route'] for t in table))
    for a in errors:
        s=[v for v in forcing if v['i']==a['i']]
        print(a['i'],[(t['x'],t['P'],t['R']) for t in s], 'rejects final',[t['x'] for t in s if t['rejects_final']])
if __name__=='__main__':inspect()
