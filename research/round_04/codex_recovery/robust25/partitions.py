from schedule import schedule
from adapter import value,g
from pathlib import Path
from itertools import product
from collections import Counter
import json
stats=Counter()
for j,(group,i,h,m,u,x,sensors) in enumerate(schedule(int(Path('seed.txt').read_text()))):
    def load(k):return json.loads(Path(f'episodes/case-{j}-{k}.json').read_text())
    b,y,*_=load('guard')
    z=[int(e[2]['data']['value']) for e in load('archive')[1]]
    def region(qs):
        return {value(a,1,v) for a,v in product(range(6),range(5)) if value(a,x,v)==b['y']
                and all((v,v+g(a,x))[q]==z[q] for q in qs)}
    goal=load('twin')[0]['y']
    if group!='outside':
        assert goal in region(sensors) and (len(region(sensors))==1)==(y is not None)
        if y is None:stats['missing sensor' if len(region([0,1]))==1 else 'collision']+=1
    else:
        stats['outside',m,'empty' if not region(sensors) else 'ambiguous' if y is None else 'ok' if y==goal else 'false']+=1
print(stats)
