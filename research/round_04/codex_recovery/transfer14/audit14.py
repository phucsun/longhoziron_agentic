from model import *
from collections import defaultdict
import statistics
rows=defaultdict(list)
for row in map(json.loads,open('held.jsonl')):
 seed,k,m,a,b,c,l,t,p,q,f,u,d,rss=row
 assert len(q)==len(set(q))<=b and len(p or {})<=c
 assert all(l[int(i)]!=v for i,v in (p or {}).items())
 rows[seed,k,m].append(row)
assert len(rows)==1200
equal=0
for seed in range(15000,15060):
 lib,h=build(seed)
 A=arms(h)
 # Independent comparison of equivalence relations, invariant to arbitrary color numbering.
 for ver,logs in enumerate(h):
    for j,z in enumerate(logs):
        alt=infer([z]);s=A['joint'][ver][j]
        def normal(G):
            X=[key for key in product(range(3),repeat=2)]
            return {(axes,tuple(m[x]==m[y] for x in X for y in X)) for axes,m in G}
        equal+=normal(alt)==normal(s)
 for k in range(4):
    for m in ['latest','recur','mixed','novel','hidden']:
        L=rows[seed,k,m]
        assert len({tuple(z[3:6]) for z in L})==22
        args,l,Y,T=episode(lib,seed*10+k,m)
        D,orig,extra,Q=args
        idx={'latest':[1]*3,'recur':[0]*3,'mixed':[0,1,0],'novel':[2]*3,'hidden':[1]*3}[m]
        # Reconstruct possible CF via independent Cartesian enumeration of local parameter vectors.
        start=D[0][0][0][0]
        paths={()}
        for j,version in enumerate(idx):
            s,d=lib[version][j]
            def at(x):return d[tuple(x[i] for i in s)]
            obs=D[j]+list(zip(Q[j],Y[sum(map(len,Q[:j])):]))
            assert D[j][0]==((start,*l[:j],*extra),l[j])
            ok=[v for v in product(range(3),repeat=3) if all(v[at(x)]==y for x,y in obs)]
            paths={prefix+(v[at((orig,*prefix,*extra))],) for v in ok for prefix in paths}
        assert (T if m!='hidden' else (*T[:2],(T[2]-1)%3)) in paths
        for row in L:
            assert tuple(row[6])==l and tuple(row[7])==T
        if m=='hidden':
            assert [x[8:10] for x in L[:-1]]==[x[8:10] for x in rows[seed,k,'latest'][:-1]]
        if m in ('latest','recur','mixed'):
            G=bind(A['joint'],idx)
            assert (T,tuple(Y)) in belief(G,*args)
            assert (T,tuple(Y)) in belief(A['independent'],*args)
print('equivalent epoch signature vs v13',equal,'/360')
print('1200 episodes consistent. 720 paired support checks. 240 twins.')
print('mean combined fit ms',statistics.mean(rows[i,0,'latest'][0][10] for i in range(15000,15060))*1000)
