"""Second implementation from first principles. Only stdlib and serialized artifacts."""
from collections import Counter,defaultdict
import csv,json
from itertools import combinations,combinations_with_replacement,product
from pathlib import Path
from operator import add,mul
from math import log

def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))

def programs():
    # No imports from the generator, evaluator, registered grammar or policies.
    candidates=[]
    for j in range(3):
        candidates.append(lambda t,j=j:t[j])
    for i,j in combinations(range(3),2):
        for op in (max,min,mul,add):
            pair=lambda t,i=i,j=j,op=op:op(t[i],t[j])
            candidates.append(pair)
            for top in (max,min,mul,add):
                candidates.append(lambda t,pair=pair,top=top,k=3-i-j:top(t[k],pair(t)))
    assert len(candidates)==63
    return [[tuple(min(6,f((x,a,u))) for x in range(7))+(u,) for a,u in product(range(7),repeat=2)] for f in candidates]

def compatible(v,rows):
    return all(y-e<=v[q]<=y+e for q,y,e in rows)

def compare(v,rows,r):
    ts={w[r] for w in v if compatible(w,rows)}
    return str(next(iter(ts))) if len(ts)==1 else ''

def rank(pool,r,qs,noise,rule):
    # Weights in sixths suffice for the entire panel, even at clipped boundaries.
    if len({v[r] for v in pool})<=1:
        return [None]
    scores={}
    for q in qs:
        e=noise if q<7 else 0
        bins=defaultdict(lambda:defaultdict(Counter))
        for v,weight in pool.items():
            poss=[y for y in range(7) if abs(y-v[q])<=e]
            for z in poss:
                for name,n in weight.items():
                    bins[z][v[r]][name]+=n*(6//len(poss))
        pure=[next(iter(d.values())) for d in bins.values() if len(d)==1]
        if rule in ('Pfirst','Rfirst'):
            scores[q]=tuple(sum(z[key] for z in pure) for key in ('PR' if rule=='Pfirst' else 'RP'))
        else:
            scores[q]=(sum(z[rule] for z in pure),)
    return [q for q in qs if scores[q]==max(scores.values())] if qs and any(max(scores.values())) else [None]

def verify():
    bank=programs()
    monotone=list(combinations_with_replacement(range(7),7))
    src=Path('../active30/confirmation.jsonl')
    cases=[json.loads(line)['case'] for line in src.read_text().splitlines()]
    traces=read('traces.csv')
    groups=defaultdict(list)
    for t in traces:
        groups[int(t['i'])].append(t)
    assert len(traces)==len({(t['i'],t['arm'],t['b']) for t in traces})==96*18*4
    checks=0
    false_cert=Counter()
    opportunity=Counter()
    for i,c in enumerate(cases):
        r,rows,qs,H=c['r'],c['rows'],c['allowed'],c['history']
        a,u=c['a'],c['u']
        def response(x):
            ax=sum(a for _ in range(x))
            y={'sum':u+ax,'reverse':a+sum(u for _ in range(x)),'outside':u+(a if x>1 else 0),
               'interaction':ax+len(range(min(x,u))),'peak':u if u>ax else ax}[c['kind']]
            return min(6,y)
        y=response(r)
        allx=tuple(map(response,range(7)))
        assert allx in monotone and compatible(allx,rows)
        counts=defaultdict(Counter)
        for fs in bank:
            n=sum(any(v[7]==meter and compatible(v,obs) for v in fs) for obs,meter in H)
            for v in fs:
                if compatible(v,rows):
                    counts[v].update({'R':1,'P':int(n==len(H)),'F':1+n})
        ref=[v for v in monotone if compatible(v,rows)]
        def measurement(q):
            return q,c['answers'][str(q)],c['error'] if q!=7 else 0
        tests=[measurement(q) for q in qs if q!=7]
        limits=[bool(compare(ref,[],r)),any(compare(ref,[t],r) for t in tests),bool(compare(ref,tests,r))]
        cache={}
        for d in groups[i]:
            m,b=d['arm'],int(d['b'])
            qseq=list(map(int,d['q']))
            pred=d['pred']
            assert len(qseq)==int(d['cost'])==len(set(qseq))<=b
            assert r not in qs and all(q in qs for q in qseq)
            assert d['answers']==''.join(str(measurement(q)[1]) for q in qseq)
            assert int(d['truth'])==y and int(d['ok'])==(pred==str(y))
            assert int(d['wrong'])==(pred!='' and pred!=str(y))
            assert int(d['harm'])==(bool(int(d['wrong'])) and response(rows[-1][0])==y)
            assert limits[min(2,b)]==int(d['order_bound'])
            obs=[measurement(q) for q in qseq]
            qshape=[t for t in obs if t[0]!=7]
            cert=compare(ref,qshape,r)
            if m.startswith('Order'):
                assert pred==cert
                continue
            if pred and cert!=pred:
                false_cert[m,b]+=1
            narrow=m not in ('A','A.enum','Ascan','FreqR','Pfirst','Rfirst')
            curr=counts
            if narrow:
                # Multiple formulas may share a vector. Count only retained derivations.
                curr={v:{'R':w['P'],'F':w['P']*(1+len(H))}
                      for v,w in counts.items() if w['P']}
            expected=compare(curr,obs,r)
            if m=='veto' and compare(counts,obs,r)!=expected:
                expected=''
            assert pred==expected,(i,b,m,pred,expected)
            if m in ('EC2','MI'):
                continue  # Label and feasibility only. Original b=1 transcript verified separately.
            method=m if m in ('Pfirst','Rfirst') else 'F' if m.startswith('Freq') else 'R'
            for t in range(min(len(qseq)+1,b)):
                key=(narrow,method,tuple(qseq[:t]))
                if key not in cache:
                    rest=[q for q in qs if q not in qseq[:t]]
                    subset={v:w for v,w in curr.items() if compatible(v,obs[:t])}
                    cache[key]=rank(subset,r,rest,c['error'],method)
                ties=cache[key]
                q=qseq[t] if t<len(qseq) else None
                assert q in ties,(i,b,m,ties,qseq)
                if q!=ties[0]:
                    assert c['error'] and m in ('A','A.enum','B','enum','veto')
                    if m=='A' and b==3:
                        print('tie, A',i,t,ties,'picked',q)
                checks+=1
        # Which side can one exact query identify from a monotone reference?
        sides={q<r for q in qs if q!=7 and any(compare(ref,[(q,z,c['error'])],r) for z in range(7))}
        if not limits[0]:
            opportunity[len(sides)]+=1
    agg=read('panel.csv')
    for d in agg:
        g=[t for t in traces if (t['arm'],t['b'])==(d['arm'],d['b'])]
        assert len(g)==96
        for k,k0 in [('correct','ok'),('wrong','wrong'),('harm','harm'),('probes','cost'),('order_ceiling','order_bound')]:
            assert int(d[k])==sum(int(t[k0]) for t in g)
    print('independent traces / finite query and stop checks',len(traces),checks)
    print('ambiguous at b=0 by number of sides with some pure answer',dict(opportunity))
    print('issued decisions with an alternative monotone target on same transcript')
    for m in ('A','B','veto','Pfirst','Rfirst'):
        print(m,[false_cert[m,b] for b in range(4)])
    scale=read('scale.csv')
    assert len(scale)==18*15+4*13
    for row in scale:
        if row['cell'].startswith('archive'):
            m={'scan':'B','indexed':'B'}.get(row['arm'],row['arm'])
            d=next(a for a in agg if a['b']==row['budget'] and a['arm']==m)
            assert [d[k] for k in ['correct','wrong','probes']]==[row[k] for k in ['ok','wrong','probes']]
        assert 0<=int(row['ok'])<=int(row['n']) and 0<=int(row['probes'])<=int(row['n'])*int(row['budget'])
        assert abs(float(row['cpu_100'])-float(row['us'])-(float(row['train_us'])+float(row['build_us']))/100)<1e-6
    print('profile consistency',len(scale))
if __name__=='__main__':verify()
