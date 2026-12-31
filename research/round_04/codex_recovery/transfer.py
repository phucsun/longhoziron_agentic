from witness import *
from mutate import source,check
from replay import Graph,apply
from collections import Counter
def transfer(s,t):
    world=I.J(I.E.nw(I.M.rules(s)[0],t))
    x=world['s0']
    for j,e in enumerate(world['E']):
        if e['writer']=='agent':break
        x=apply(x,e['writes'])
    E=world['E'][j:]
    src=source(s)
    h=model(src)
    try: factual=check(h,x,E)
    except (AssertionError,KeyError,TypeError,ValueError,IndexError):
        return dict(seed=s,trace=t,status='mismatch')
    assert factual==world['st']
    scores,_,base=evidence(src,x,E)
    W,stats,peak=influence(src,x,E,scores,base)
    opts=select(W,scores,s,peak)
    lab=Graph(x,E,[h,I.M.rules(s)[0]])
    assert lab.states[lab.base]==base and lab.states[lab.targets[1]]==world['rt']
    def error(Q):return lab.distance(lab.run(1,Q),lab.targets[1])
    metrics={n:[sum(map(error,opts[n,b]))/20 for b in (1,2,3)] for n,b0 in opts if b0==1}
    return dict(seed=s,trace=t,status='ok',damage=loss(factual,world['rt']),base=error(()),arms={'h0':metrics})
if __name__=='__main__':
    for s in range(1300,1312):
        for t in range(30000,30020):print(json.dumps(transfer(s,t)),flush=True)
