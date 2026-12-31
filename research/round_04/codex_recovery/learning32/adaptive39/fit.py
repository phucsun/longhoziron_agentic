from core import Agent
from itertools import product
import json
from pathlib import Path
states=[(1,1),(2,1),(2,2)]
queries=[(),(1,),(2,),(1,2)]
def utility(p):
    score=cost=0
    for f in sorted(Path('dev').glob('*.json')):
        log=json.loads(f.read_text())['log']
        a=Agent(p)
        for role,_,tail,payload,_,obj,_ in log:
            if role=='create':a.start(payload['metadata']['name'])
            if role=='before' and a.ask(tail[1:]):a.passive(tail[1:],obj['data']['track'])
        goal={r[3]['metadata']['name']:r[3]['data']['track'] for r in log if r[0]=='setup'}
        for q in queries:
            ids=[a.seen[i-1] for i in q]
            score+=a.plan(ids)=={k:v for k,v in goal.items() if k in ids}
        cost+=a.spent
    return score,-cost
if __name__=='__main__':
    policies=[dict(zip(map(str,states),b)) for b in product([False,True],repeat=3)]
    for p in policies:print(p,utility(p))
    best=max(policies,key=utility)
    static=max(['at1','at2','none'],key=utility)
    Path('model.json').open('x').write(json.dumps(dict(policy=best,fixed=static)))
