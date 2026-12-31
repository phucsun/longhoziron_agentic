"""Sensitivity: old episodes also count as precedents, for both policies (valid only where the mechanism did not change: not for `stale`)."""
import sys; sys.path.insert(0,'.')
from active54 import *
seed,N=sys.argv[1],int(sys.argv[2]); T=defaultdict(int)
for c in ('none_det','branch_det','long_det','fan_det'):
    R=random.Random(f'{seed}/{c}')
    for _ in range(N):
        L=Lab(R,COND[c][0],**COND[c][1]); L.I.prefix=list(L.I.history)+list(L.I.prefix)
        for p in ('active_b0','active_b1','rerun_memo'): L.n=0; a=POL[p](L); T[f'{c}/{p}']+=L.n; T['wrong']+=sum(a[v] is not None and a[v]!=L.t.target[v] for v in a); T['refused']+=sum(v is None for v in a.values())
print(json.dumps(dict(part='x',seed=seed,**T)))
