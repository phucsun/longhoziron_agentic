"""Post-hoc paired comparisons with new budgets. All prediction routines are label blind."""
from policy31 import active,fit,materialize,compress,finite,order,agrees,singleton,envelope
from forensic import panel,save,actual
from collections import Counter
BANK=tuple(tuple(v+(u,) for a,u,v in active.curves(e,6)) for e in active.GRAMMAR)
NAMES='A A.enum Ascan B enum fast grouped FreqP FreqR MI EC2 veto Pfirst Rfirst OrderFixed OrderUniform OrderAll OrderGuided'.split()

def decide(name,history,rows,r,qs,err,b,read):
    narrow=name not in ('A','A.enum','Ascan','FreqR','Pfirst','Rfirst')
    counts=fit(BANK,history)
    ws=list(materialize(BANK,counts,len(history),rows,narrow))
    if name.startswith('Order'):
        return order(rows,ws,r,qs,err,6,b,read,name[5:].lower())
    if name=='grouped':
        ws=compress(ws,r,qs)
    if name=='veto':
        new=list(rows)
        def record(q):
            z=read(q)
            new.append((q,z,err[q]))
            return z
        out=finite(ws,r,qs,err,6,b,record,'B')
        if out is not None and singleton(v[r] for vs in BANK for v in vs if agrees(v,new))==out:
            return out
        return None
    rule={'A':'B','A.enum':'enum','FreqP':'freq','FreqR':'freq'}.get(name,name)
    return finite(ws,r,qs,err,6,b,read,rule)

def replay(j,name,b):
    c=j['case']
    qs,r=c['allowed'],c['r']
    err={q:c['error'] if q!=7 else 0 for q in qs}
    assert r not in qs and len(set(qs))==len(qs)
    trace={}
    def read(q):
        assert q in qs and q not in trace and len(trace)<b
        trace[q]=c['answers'][str(q)]
        return trace[q]
    out=decide(name,c['history'],c['rows'],r,qs,err,b,read)
    if b==1 and name in ('B','A','enum','EC2','MI'):
        old=j['decisions'][name]
        assert (out,list(trace))==(old['plan'],[] if old['q']==None else [old['q']])
    if b==0 and name=='B':
        assert out==j['decisions']['passive']['plan']
    v=[actual(c['kind'],c['a'],c['u'],x) for x in range(7)]
    y=v[r]
    wrong=int(out is not None and out!=y)
    # Evaluator-only upper certificate given all authorized answers, or any one.
    def cert(test):
        E=envelope(c['rows']+[(q,c['answers'][str(q)],err[q]) for q in test if q<=6],6)
        assert E and E[0][r]<=y<=E[1][r]
        return E[0][r]==E[1][r]
    bound=cert([]) if not b else any(cert([q]) for q in qs) if b==1 else cert(qs)
    if name.startswith('Order'):
        assert not wrong and int(out!=None)<=int(bound)
        if b>=2 and not c['error']:
            assert (out!=None)==bound,(j['i'],b,name)
    return dict(i=j['i'],group=c['group'],b=b,arm=name,q=''.join(map(str,trace)),answers=''.join(map(str,trace.values())),
                cost=len(trace),pred=out,truth=y,ok=int(out==y),wrong=wrong,harm=int(wrong and v[c['rows'][-1][0]]==y),
                order_bound=int(bound))

def run():
    cases=panel()
    out=[]
    for j in cases:
        for b in range(4):
            group={name:replay(j,name,b) for name in NAMES}
            for names in (['B','enum','fast','grouped','FreqP'],['A','A.enum']):
                assert len({(group[n]['q'],group[n]['pred']) for n in names})==1,(j['i'],b,names)
            out.extend(group.values())
    save('traces.csv',out)
    agg=[]
    for b in range(4):
        for name in NAMES:
            s=[x for x in out if x['arm']==name and x['b']==b]
            right,wrong,harm,cost,bound=[sum(x[k] for x in s) for k in ('ok','wrong','harm','cost','order_bound')]
            n=right+wrong
            agg.append(dict(b=b,arm=name,correct=right,wrong=wrong,harm=harm,abstain=len(s)-n,probes=cost,
                         accuracy=right/len(s),risk=wrong/n if n else '',coverage=n/len(s),order_ceiling=bound))
    save('panel.csv',agg)
    for name in NAMES:
        print(f'{name:14}',*[f"{q['correct']:2}/{q['wrong']}/{q['harm']}/{q['probes']:3}" for q in agg if q['arm']==name])
    print('order ceiling', [q['order_ceiling'] for q in agg if q['arm']=='B'])
if __name__=='__main__':run()
