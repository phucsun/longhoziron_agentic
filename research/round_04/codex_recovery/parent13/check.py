from experiment import *
from collections import Counter
counts=Counter()
for L,ks,n,log,live,t in cases():
    patch,cert=plan(log,'C15')
    alt={i:x for i,x in plan(log,'C13')[0].items() if i==0 or not log[4][i-1]}
    counts['same_patch']+=alt==patch
    counts['tested']+=1
    assert project(log)==(patch,cert)
    if ks:
        for k in (0,1,2):
            assert all(truth(k,x,u)==OPS[k](x,u) for x in range(1,5) for u in range(1,5))
    assert all(ks[i] in [OPS.index(f) for f in h] for i,h in enumerate(feasible(log[5])))
    h=tuple(OPS[k] for k in ks)
    assert replay(t[0],log[3],h)==t[:-1]
# Out-of-class writer: equality gate differs on unseen value but fits a copy on observed high input.
for sig in (1,2,3,4):
    log=([1,0],[3,0],[3,3],[sig],[0],[[(3,sig,3)]],True,False)
    p,c=plan(log,'C15')
    # Hidden writer keeps high output even at x=1 while u=1.
    if sig==1:
        print('OOD',p,c,'true target [1,3]')
    if sig==3:
        assert 1 not in p and not c
    empty=list(log);empty[5]=[[(3,2,99)]]
    assert plan(empty,'C15')==({},False)
print(counts)
