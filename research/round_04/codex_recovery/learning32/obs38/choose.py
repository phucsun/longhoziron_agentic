"""Discovery on source only. Adapter maps Kubernetes reply data/status into scalar candidates."""
from baseline import *
from math import log2
def entropy(a):
    return sum(n/len(a)*log2(len(a)/n) for n in Counter(a).values())
def leaves(o,path=()):
    for k,v in o.items():
        if k not in ('data','status') and not path:continue
        if isinstance(v,dict):yield from leaves(v,path+(k,))
        elif isinstance(v,str):yield path+(k,),v
def learn(train):
    # enumerate identity witnesses for each public operation slot, allow a future passive receipt
    fits=[]
    for j in range(2):
        A=[str(old(of(d,'before')[j])) for d,_ in train]
        Y=[dict(leaves(of(d,'agent')[j][5])) for d,_ in train]
        paths=[k for k in sorted(Y[0]) if len(set(A))>1 and all(y.get(k)==a for y,a in zip(Y,A))]
        fits.append((entropy(A),paths[0] if paths else None))
    return fits
def collect(d,chosen,paths):
    # decisions fixed before observing any response. No late state or task identifier.
    a=[None,None]
    raw=[]
    for r in d:
        if r[0] not in ('before','agent'):continue
        j=int(r[2].startswith('resourcequotas'))
        if r[0]=='before':
            if j in chosen:a[j]=old(r);raw.append(r[-1])
        elif j not in chosen and paths[j]:
            v=dict(leaves(r[5])).get(paths[j])
            if v!=None:a[j]=int(v) if j else v
    return a,raw
def evaluate(data,paths,chosen):
    score=[]
    for d,goals in data:
        a,_=collect(d,chosen,paths)
        for k,t in goals.items():
            p=plan(state(d),[*a,contract()],k)
            score.append((p==t,p==None,p!=None and p!=t,t!=state(d) and p==t))
    return tuple(map(sum,zip(*score)))
def main():
    train=[(d,g) for x,d,g in examples() if x==2]
    test=[(d,g) for x,d,g in examples() if x==3]
    fits=learn(train)
    paths=[p for _,p in fits]
    print('entropy, discovered',fits)
    masks=[(),(0,),(1,),(0,1)]
    # score without using anyone’s future query at execution
    U={a:evaluate(train,paths,a)[0] for a in masks}
    best=max([(0,),(1,)],key=lambda a:U[a])
    print('train utility',U,'chosen',best)
    assert best==(0,)
    enc=tokens()
    for a in masks:
        print('test',a,evaluate(test,paths,a))
    # offline counterfactual ablation of receipt access
    print('without reply',evaluate(test,[None,None],best))
    for a in masks:
        z=[]
        for d,g in test:
            t=time.process_time_ns()
            for _ in range(100):
                m,ms=collect(d,a,paths)
                s=pack(m)
            exe=(time.process_time_ns()-t)/100000
            cur=state(d)
            for k in g:
                t=time.process_time_ns()
                for _ in range(100):p=plan(cur,[*json.loads(s),contract()],k)
                z.append([len(s.encode()),len(enc.encode_ordinary(s)),sum(ms),exe,(time.process_time_ns()-t)/100000])
        print('compact',a,[round(statistics.mean(c),3) for c in zip(*z)])
    for name in ('first','dep','passive','schema','all','responses','history','stack','snapshot'):
        print('comparable',name)
        report([name],lambda x:x==3)
if __name__=='__main__':main()
