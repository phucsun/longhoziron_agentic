"""Post hoc DEV. Reconstruct only factual observations from always-read records."""
import json
from pathlib import Path
from core import compatible
from partial import certified_edits

models=[lambda x,u,a=a:min(4,a*x+u) for a in (0,1)]
for robust in (False,True):
    exact=harm=residual=edits=empty=0
    for path in sorted(Path('raw').glob('*-always.json')):
        current,_,_,_,_,_,trace=json.loads(path.read_text())
        u=next(obj['data']['demand'] for op,_,obj in trace if 'demand' in obj['data'])
        initial=trace[0][2]['data']
        rows=[(int(obj['data']['x']),int(obj['data']['y']),int(u))
              for op,req,obj in trace if op=='PATCH' and 'y' in req['data'] and 'x' not in req['data']]
        x=int(initial['x'])
        worlds=compatible(models,range(5),rows)
        targets=[dict(current,x=x,y=f(x,v)) for f,v in worlds]
        if robust:
            # Monotonicity alone bounds the response at the lower reference.
            assert all(x<=z for z,_,_ in rows)
            targets=[dict(current,x=x,y=y) for y in range(1+min(r[1] for r in rows))]
        empty+=not targets
        delta=certified_edits(current,targets,current)
        after=current|delta
        goal=json.loads(path.with_name(path.name.replace('always','twin')).read_text())[0]
        exact+=after==goal
        harm+=any(current[k]==goal[k]!=after[k] for k in current)
        residual+=after['x']!=goal['x']
        edits+=len(delta)
    print('monotone' if robust else 'finite',exact,harm,residual,edits,empty)
