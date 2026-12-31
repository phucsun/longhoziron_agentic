"""Replay the frozen seed, deny unrequested data and test feasibility boundaries."""
from active import *
from comparisons import METHODS
from confirm import execute,fixtures
import json,random
class Access:
    def __init__(self,log):
        self.log=log
        self.read=[]
    def __getitem__(self,q):
        assert q==self.log['q'] and not self.read
        self.read.append(q)
        return self.log['answer']

def verify():
    cases=list(fixtures(int(Path('seed.txt').read_text())))
    assert len(cases)==96
    total=0
    for line,c in zip(open('confirmation.jsonl'),cases,strict=True):
        j=json.loads(line)
        assert json.loads(json.dumps(c))==j['case']
        for m in METHODS:
            d=j['decisions'][m].copy()
            d.pop('us')
            # No access to environment, answers, labels, coefficient or demand.
            features={k:c[k] for k in ('rows','r','history','allowed','error','seed')}
            if m=='oracle':features['kind']=c['kind']
            features['answers']=Access(d)
            replay=execute(features,m)
            replay.pop('us')
            assert d==replay
            total+=1
    w=[(0,(0,0)),(1,(1,1))]
    denied=[Query(0,allowed=False),Query(0,matched=False),Query(0,isolated=False),Query(0,cost=2)]
    for menu in [denied,[Query(1)]]:
        p,l=decide(w,menu,None,'B',1,random.Random(1),ref=1)
        assert p is None and l['cost']==0
    p,l=decide(w,[Query(0,cost=2),Query(1)],lambda x:1,'B',1,random.Random(1),budget=2)
    assert p==1 and l['cost']==1
    p,l=decide(w,[Query(0)],lambda x:9,'B',1,random.Random(1))
    assert p is None and l['state']=='conflict'
    print(total,'masked replays OK. Forbidden, mismatched, non-isolated, excessive cost, reference, price order and conflict tests OK.')
if __name__=='__main__':verify()
