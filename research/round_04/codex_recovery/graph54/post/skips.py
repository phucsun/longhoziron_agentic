"""T7 check: every run saved by active_b1 against rerun_memo must be a write whose value the certified outputs do not depend on.
Test: replace the true output of each skipped (m,x') by every other value; the committed coordinates must not change in a full rerun."""
import sys; sys.path.insert(0,'.')
from active54 import *
seed,N=sys.argv[1],int(sys.argv[2]); T=defaultdict(int)
class Rec(Lab):
    def run(s,j,x): y=Lab.run(s,j,x); s.log[(s.I.events[j].cands[0][0],x)]=y; return s.fake.get((s.I.events[j].cands[0][0],x),y)
for c in ('branch_det','long_det','fan_det','none_det'):
    R=random.Random(f'{seed}/{c}')
    for _ in range(N):
        L=Rec(R,COND[c][0],**COND[c][1]); L.fake={}
        L.n,L.log=0,{}; a=active(L,1); A=dict(L.log)
        L.n,L.log=0,{}; b=rerun(L,True); B=dict(L.log)
        T[c,'agree']+=a==b; T[c,'cases']+=1; T[c,'extra runs in active']+=len(A.keys()-B.keys())
        for q in B.keys()-A.keys():
            T[c,'skipped']+=1; ok=True
            for w in range(D): L.fake={q:w}; ok&=rerun(L,True)==b
            L.fake={}; T[c,'absorbed']+=ok
print(dict(T))
