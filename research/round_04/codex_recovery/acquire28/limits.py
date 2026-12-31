"""Exploratory, not training. Only the diagnostic evaluator reads true contrasts."""
import csv,sys,json
from collections import Counter
from pathlib import Path
sys.path.insert(0,'../consolidate27')
from audit import brute
stats=Counter()
writer=csv.writer(sys.stdout)
writer.writerow('id group x history_only u_only raw_only both minimum_real_access action_targets projected_pairs_after_sensors privileged_delta removed_pairs_delta removed_pairs_ref surviving_pairs_delta extra_evidence old_API intervention'.split())
for i in range(24,60):
    def read(m):return json.loads(Path(f'../transfer26/episodes/c{i}-{m}.json').read_text())
    h,p,b,trace=read('archive')
    state=read('ours')[0]
    x=state['x']
    u,z=[int(row[-1]['data']['value']) for row in trace[-2:]]
    worlds=[(r,f,v) for r,f in sorted(brute(h,p,b,x)) for v in range(4) if min(5,f+v)==state['y']]
    def feasible(s):
        return [(r,f,v) for r,f,v in worlds if ('u' not in s or v==u) and ('z' not in s or v+f==z)]
    def targets(W):return sorted({min(5,r+v) for r,f,v in W})
    sizes=[len(targets(feasible(s))) for s in ('','u','z','uz')]
    choice=next((q for q,k in zip(['none','load','raw','both'],sizes) if k==1),'impossible')
    both=feasible('uz')
    # Privileged contrast from #27 diagnostic, never passed to a deployable policy.
    P=next(o['data'] for op,r,o in trace if op=='POST' and o['metadata']['uid']==p)
    B=next(o['data'] for op,r,o in trace if op=='POST' and o['metadata']['uid']==b)
    delta=int(P['1'])-int(P[str(x)])
    ref=int(P['1'])+int(B['base'])
    kept=[(r,f,v) for r,f,v in both if r-f==delta]
    assert targets(kept)==[read('twin')[0]['y']]
    assert kept==[(r,f,v) for r,f,v in both if r==ref]
    group=('structural','parameter','unseen')[i//12-2]
    stats[group,choice]+=1
    for j,n in enumerate(sizes):stats['total',j]+=int(n==1)
    writer.writerow([i,group,x,*sizes,choice,targets(both),[w[:2] for w in both],delta,
        [w[:2] for w in both if w not in kept],[w[:2] for w in both if w[0]!=ref],
        [w[:2] for w in kept],'not required' if choice!='impossible' else 'matched current response contrast',
        'load/raw only','not implemented by #26; requires isolated callable writer'])
print(stats,file=sys.stderr)
