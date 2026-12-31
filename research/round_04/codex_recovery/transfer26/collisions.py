"""Exploratory analysis of opened #25. Never feed group, schedule or twin to a policy."""
import csv,json,sys
from collections import Counter
from pathlib import Path
from itertools import combinations
root=Path('../robust25')
sys.path.insert(0,str(root))
from adapter import g,value
from schedule import schedule
counts=Counter()
w=csv.writer(sys.stdout)
w.writerow('case group x u raw all_m_to_y divergent_pairs discriminating_inputs adjusted_history matches_any_if_recurrence recurrence_target valid_membership oracle_link_available allowed_sensors allowed_m_u_to_y common_exact safe_partial'.split())
for j,(group,i,h,m,u,x,sensors) in enumerate(schedule(int((root/'seed.txt').read_text()))):
    def get(k):return json.loads((root/f'episodes/case-{j}-{k}.json').read_text())
    if group=='outside':continue
    hist,obs=get('archive')
    u,z=[int(t[2]['data']['value']) for t in obs]
    b=get('guard')[0]
    xs={a:value(a,1,u) for a in range(6) if u+g(a,x)==z}
    if len(set(xs.values()))<=1:continue
    assert m in xs and xs[m]==get('twin')[0]['y']
    pairs=[(a,c) for a,c in combinations(xs,2) if xs[a]!=xs[c]]
    probes=[k for k in range(2,6) if all(g(a,k)!=g(c,k) for a,c in pairs)]
    adj=[tuple(raw-v for _,v,raw in pair) for pair in hist]
    possible={a for a in xs if (g(a,3),g(a,5)) in adj}
    targets={xs[a] for a in possible}
    t=next(iter(targets)) if len(targets)==1 else None
    valid=m in possible
    linked=valid and len({xs[a] for a in possible if (g(a,3),g(a,5))==(g(m,3),g(m,5))})==1
    counts[group]+=1
    counts['history']+=bool(hist)
    counts['linked']+=linked
    counts['membership']+=valid
    counts['unique']+=t is not None
    counts['justified_if_recurrence']+=valid and t is not None
    counts['wrong']+=t is not None and t!=xs[m]
    counts['falsepremise']+=t is not None and not valid
    counts['probe']+=bool(probes)
    counts['adjusted_discriminates']+=all((g(a,3),g(a,5))!=(g(c,3),g(c,5)) for a,c in pairs)
    w.writerow([j,group,x,u,z,xs,pairs,probes,adj,sorted(possible),t,valid,linked,sensors,{(a,v):value(a,1,v) for a in range(6) for v in range(5) if g(a,x)+v==z and (0 not in sensors or v==u)},False,'restore x only; retain tag'])
print(counts,file=sys.stderr)
