"""Maintain only feasible programs across invocations, marginalize local state."""
from collections import Counter
from itertools import product
from functools import lru_cache
from induction import library, responses, value, lookup
from evidence import factual28,load28,load27
from run import trial
from policies import solve,direct
from pathlib import Path
import csv,time

@lru_cache(None)
def eligible(e,rows,k):
    return frozenset(u for a,u in responses(e,rows,k))
def snapshot(rows):
    return tuple((x,y,None) for x,y,_ in rows)
def constrain(fits,rows,cap,v=None):
    return tuple(e for e in fits if (eligible(e,rows,cap) if v is None else
                                     v in eligible(e,rows,cap)))
def scalar(fits,rows,k,ref):
    worlds=Counter()
    for e in fits:
        for a,u in responses(e,rows,k):
            worlds[min(k,value(e,(ref,a,u))),(u,)]+=1
    return worlds

def gain(pool,h,cap):
    scores=Counter()
    for e in pool:
        scores.update(eligible(e,h,cap))
    return len(pool)-max(scores.values(),default=len(pool))

def available(i):
    return any(row[0]=='GET' for row in load28(i,'twin')['meter'])

def practice(mode):
    pool=tuple(library(3))
    paid=set()
    archives={}
    for i in range(120):
        (history,rows,ref,k),meter,_=factual28(i)
        for h in history:
            pool=constrain(pool,snapshot(h),k)
        # Choose only from previously completed invocations with a logged reading.
        selects=[]
        unused=[j for j in archives if j not in paid]
        if mode=='all':selects=unused
        if mode=='active' and unused:
            j=max(unused,key=lambda j:gain(pool,archives[j],k))
            if gain(pool,archives[j],k)>0:selects=[j]
        for j in selects:
            assert j<i
            pool=constrain(pool,archives[j],k,factual28(j)[1](0))
            paid.add(j)
        assert pool, 'changed interpreter or erroneous observations'
        yield i,pool,rows,ref,k,meter,tuple(sorted(paid)),len(archives)
        pool=constrain(pool,snapshot(rows),k)
        if available(i):archives[i]=snapshot(rows)

def stream28(mode):
    from evidence import Missing
    from run import bounds
    counts=Counter()
    for i,pool,rows,ref,k,meter,paid,stored in practice(mode):
        start=time.process_time_ns()
        worlds=scalar(pool,rows,k,ref)
        cost=time.process_time_ns()-start
        assert worlds
        weights={w:n*(1+counts[w[0]]) for w,n in worlds.items()}
        for budget in (0,1):
            for method in ('candidate','enum','ec2','targetMI','frequency','weighted','direct'):
                reads=[]
                def read(q):
                    assert q==0 and len(reads)<budget
                    reads.append(q)
                    return meter(0)
                missing=0
                start=time.process_time_ns()
                try:
                    if method=='direct':plan=bounds(rows,ref,k,read,budget)
                    else:plan=solve(method,weights if method in ('weighted','frequency') else worlds,
                                    rows[-1][1],[0],read,budget)
                except Missing:
                    plan=None
                    missing=1
                yield dict(source=28,i=i,rights=mode,b=budget,method=method,plan=plan,
                           missing=missing,q=''.join(map(str,reads)),cache=len(paid),fit=len(pool),
                           support=len(worlds),targets=len({w[0] for w in worlds}),
                           fit_us=cost/1e3,policy_us=(time.process_time_ns()-start)/1e3,
                           stored=stored,paid=' '.join(map(str,paid)))
        counts.update(y for x,y,_ in rows)

def equivalent(fits):
    # Sufficient and necessary when selection is identical. Otherwise evaluate
    # at one value per distinct selected coordinate, including collisions.
    if not fits:return False
    first=fits[0]
    for e,s in fits[1:]:
        for x in range(1,5):
            pair=tuple(sorted({x-1 if j is None else j for j in [s,first[1]]}))
            for vals in product(range(5),repeat=len(pair)):
                p=dict(zip(pair,vals))
                for b,d in product(range(3),range(4)):
                    if lookup(e,s,p,b,d,x)!=lookup(*first,p,b,d,x):return False
    return True

def stream27():
    from induction import fit
    from evidence import factual27
    data=[]
    paid=set()
    for i in range(24,60):
        # Independent windows. Use only historical calls needed for calibration.
        hist,p,b,archive=load27(i,'archive')
        gets=[o for op,_,o in archive if op=='GET'][:2*len(hist)]
        if not data or not equivalent(fit(data,4)):
            for j,(a,c,x,d,y,e) in enumerate(hist):
                v,s=gets[2*j:2*j+2]
                assert (v['metadata']['uid'],s['metadata']['uid'])==(a,c) and not e
                assert v['immutable'] and s['immutable']
                paid.update((a,c))
                data.append((tuple(int(v['data'][str(k)]) for k in range(1,5)),int(s['data']['base']),d,x,y))
                if equivalent(fit(data,4)):break
        # Optional current observations use the same UID-checked factual GETs.
        # Drop all episode-level cached configuration values from the feature vector.
        args,read,_=factual27(i)
        for r in trial(i,27,(data,*args[1:5],None,None),read,len(paid)):
            if r['rights']=='plus':
                r.update(rights='carry',stored=len(data),paid='')
                yield r

if __name__=='__main__':
    import sys
    with open(sys.argv[1],'x',newline='') as f:
        w=None
        for seq in (stream28('none'),stream28('active'),stream28('all'),stream27()):
            for r in seq:
                if w is None:
                    w=csv.DictWriter(f,list(r),lineterminator='\n')
                    w.writeheader()
                w.writerow(r)
            f.flush()
