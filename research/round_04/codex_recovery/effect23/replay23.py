"""Post-hoc trace ablation. No cluster calls. Compare the plan, not a new episode."""
import json,sys,csv
from pathlib import Path
from effects import Journal,normalize
from keyed import Keyed
root=Path(__file__).resolve().parent
work=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root.parents[3]/'.venv-pc17/official21/effect23'
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow(['setting','case','rep','arm','object','plan_matches_logged_end','owner_equals_shadow','own_records','other_records'])
for suite in ('runs','structure'):
    for d in sorted((work/suite).glob('*-ours*')):
        case,rep,arm=d.name.split('-')
        def read(n):return json.loads((d/(n+'.json')).read_text())
        before,live,end=[read(n) for n in ('before','live','final')]
        objects=[dict(kind=k,**before[k]) for k in ('Deployment','Service')]
        j=(Keyed if arm.endswith('K') else Journal)(objects)
        stream=read('sensor')
        for e in stream:j.observe(e)
        for k in ('Deployment','Service'):
            u=live[k]['uid']
            x=live[k]['spec']
            ours=j.goal(u,x,'ours',None)
            simple=j.goal(u,x,'owner',None)
            assert ours==normalize(end[k]['spec']),(d,k)
            writer.writerow([suite,case,rep,arm,k,1,int(simple==ours),sum(e['uid']==u and e['self'] for e in stream),sum(e['uid']==u and not e['self'] for e in stream)])
