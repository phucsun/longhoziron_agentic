"""Independent enumeration of binary syntax and legacy support. No setup response."""
from itertools import combinations,product
from operator import add,mul
from collections import Counter
from pathlib import Path
import csv,sys
from evidence import load27,load28,factual27,factual28,base
from induction import vector_worlds,scalar_worlds
from stream import practice,scalar
sys.path.insert(0,str(base/'consolidate27'))
from audit import __file__ as imported
# Avoid ambiguity with the local diagnostic.
assert Path(imported).resolve()==(base/'consolidate27/audit.py').resolve()
from audit import brute

def functions():
    ops=(add,mul,min,max)
    for j in range(3):
        yield lambda t,j=j:t[j]
    for i,j in combinations(range(3),2):
        for f in ops:
            yield lambda t,i=i,j=j,f=f:f(t[i],t[j])
            for g in ops:
                yield lambda t,i=i,j=j,f=f,g=g:g(f(t[i],t[j]),t[3-i-j])

def old():
    result=Counter()
    with open('rights.csv','w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow('id no_reads load raw both'.split())
        for i in range(24,60):
            h,p,b,_=load27(i,'archive')
            s=load27(i,'newall')[0]
            values=[int(o['data']['value']) for op,_,o in load27(i,'newall')[-1]
                    if op=='GET' and 'value' in o['data']]
            assert len(values)==2
            counts=[]
            opts=brute(h,p,b,s['x'])
            for mode in ((),(0,),(1,),(0,1)):
                possible={min(5,r+u) for r,f in opts for u in range(4)
                        if min(5,f+u)==s['y'] and all((u,f+u)[j]==values[j] for j in mode)}
                counts.append(len(possible))
                result[mode]+=len(possible)==1
                assert load27(i,'twin')[0]['y'] in possible
            w.writerow([i,*counts])
    print('historical rights',dict(result))

def test27():
    for i in range(24,60):
        args,read,_=factual27(i)
        h,x,y,ref,k,p,b=args
        candidates=[(f,j) for f in functions() for j in range(5)
                    if all(f((a[(j or z)-1],c,d))==v for a,c,d,z,v in h)]
        independent=Counter()
        for f,j in candidates:
            for a,c,d in product([p] if p is not None else product(range(5),repeat=4),
                                 [b] if b is not None else range(3),range(4)):
                raw=f((a[(j or x)-1],c,d))
                if min(k,raw)==y:
                    independent[min(k,f((a[(j or ref)-1],c,d))),(d,raw,a,c)]+=1
        fits,m=vector_worlds(*args)
        assert m==independent and len(fits)==len(candidates)
        actual=tuple(map(read,range(4)))
        assert (load27(i,'twin')[0]['y'],actual) in m
    print('independent program and world enumeration 27 OK')

def test28():
    for mode in ('none','all','active'):
        candidates=list(functions())
        for i,pool,rows,r,k,get,paid,_ in practice(mode):
            hist=factual28(i)[0][0]
            def filter_by(obs,known=None):
                ts=range(k+1)
                candidates[:]=[f for f in candidates if any(
                    all(min(k,f((x,c,d)))==y for x,y,_ in obs)
                    for c,d in product(ts,[known] if known is not None else ts))]
            for h in hist:filter_by(h)
            for j in paid:
                assert j<i
                args,reader,_=factual28(j)
                filter_by(args[1],reader(0))
            assert len(pool)==len(candidates)
            filter_by(rows)
            m=Counter((min(k,f((r,c,d))),(d,)) for f in candidates for c,d in product(range(k+1),repeat=2)
                    if all(min(k,f((x,c,d)))==y for x,y,_ in rows))
            assert m==scalar(pool,rows,k,r)
            assert load28(i,'twin')['goal']['y'] in {w[0] for w in m}
    print('independent program and world enumeration 28 OK')
if __name__=='__main__':
    old()
    test27()
    test28()
