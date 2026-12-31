"""Post-lock exploratory decomposition. No fit or change to confirmation."""
import json
from collections import Counter
from pathlib import Path
from design import cases
from model import action,trajectory,pairs,constraints
tally=Counter()
for i,(group,tables,offs,hist,a,c,x,u,h) in enumerate(cases(int(Path('seed.txt').read_text()))):
    def load(key):
        return json.loads(Path(f'episodes/c{i}-{key}.json').read_text())
    history,p,b,_=load('archive')
    before,ys,queries,plan,*_=load('ours')
    options=list(pairs(*constraints(history,p,b,x)))
    truth=tables[a][0]+offs[c],tables[a][x-1]+offs[c]
    if group=='violated':
        tally['negative',bool(options),truth in options,any(t[-1] for t in hist)]+=1
        continue
    assert truth in options
    assert load('newfreq')[2:4]==[queries,plan]
    def region(qs):
        return [(r,f,v,action(r+v,h)) for r,f in options for v in range(4)
            if all((v,f+v)[q]==(u,truth[1]+u)[q] for q in qs) and list(trajectory(f+v,h))==ys]
    ws=region([1] if group=='partial' else [0,1])
    assert (len({w[-1] for w in ws})==1)==(plan is not None)
    if plan:
        real=region(queries)
        tally['multiple feasible signatures']+=len(real)>1
        tally['multiple target raw']+=len({r+v for r,f,v,_ in real})>1
        tally['multiple response pairs']+=len({(r,f) for r,f,v,_ in real})>1
        tally['absent direct row']+=not any(tuple(row[:3])==(p,b,1) for row in history)
        tally['vs key',bool(load('key')[3])]+=1
    else:
        tally['unresolved',group,'sensor' if len({w[-1] for w in region([0,1])})==1 else 'alias']+=1
print(tally)
