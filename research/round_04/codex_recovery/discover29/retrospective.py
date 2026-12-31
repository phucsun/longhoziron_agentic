"""Diagnostic replay of conventional acquisition criteria on the stored prefix.
Separate budget for retrospective lookups. Does not alter the two candidates."""
from stream import *
from evidence import Missing
from math import log
from collections import defaultdict

def scores(pool,h,k):
    # Uniform over expressions then over feasible local assignments per expression.
    bins=defaultdict(Counter)
    conditional=0
    for e in pool:
        c=Counter(u for a,u in responses(e,h,k))
        for u,n in c.items():
            p=n/c.total()
            bins[u][e]=p
            conditional-=p*log(p)/len(pool)
    entropy=0
    remain=0
    for c in bins.values():
        p=c.total()/len(pool)
        entropy-=p*log(p)
        remain+=p*(c.total()**2-sum(x*x for x in c.values()))
    return dict(info=entropy-conditional,ec2=len(pool)*(len(pool)-1)-remain,
                guaranteed=gain(pool,h,k))

def replay(mode,budget):
    pool=tuple(library(3))
    data={}
    paid=[]
    rows_out=[]
    for i in range(120):
        (hist,rows,r,k),meter,_=factual28(i)
        for h in hist:
            pool=constrain(pool,snapshot(h),k)
        choices={j:scores(pool,h,k)[mode] for j,h in data.items() if j not in paid}
        if choices and len(paid)<budget:
            j=max(choices,key=choices.get)
            if choices[j]>1e-10:
                assert j<i
                pool=constrain(pool,data[j],k,factual28(j)[1](0))
                paid.append(j)
        m=scalar(pool,rows,k,r)
        assert m
        qs=[]
        def read(q):
            qs.append(q)
            return meter(q)
        try:plan=solve('candidate',m,rows[-1][1],[0],read,1)
        except Missing:plan='missing'
        rows_out.append((i,plan,len(qs),len(pool)))
        pool=constrain(pool,snapshot(rows),k)
        if available(i):data[i]=snapshot(rows)
    return rows_out,paid

if __name__=='__main__':
    from evidence import load28
    ids=set(map(int,Path('cases.txt').read_text().split()))
    print('criterion budget charged current attempts_full solved_full missing_full solved_drift missing_drift final_fit selected')
    for b in [1,4,12,54]:
        for m in ('guaranteed','info','ec2'):
            rows,paid=replay(m,b)
            for i,v,_,_ in rows:
                if isinstance(v,int):assert v==load28(i,'twin')['goal']['y']
            print(m,b,len(paid),sum(n for i,v,n,k in rows),
                  *[sum(test(v) for i,v,_,_ in rows if i in group)
                    for group in (range(120),ids) for test in (lambda v:isinstance(v,int),lambda v:v=='missing')],
                  rows[-1][-1],paid)
