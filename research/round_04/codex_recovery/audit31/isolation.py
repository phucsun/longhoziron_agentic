"""Replay from redacted inputs, precommitted answer stream and no endpoint fields."""
import csv,json
from pathlib import Path
from replay import decide
from inputs import grid,build,workload
from policy31 import order,fit,materialize

def public():
    rows=[]
    for line in Path('../active30/confirmation.jsonl').read_text().splitlines():
        c=json.loads(line)['case']
        qs=c['allowed']
        rows.append((c['history'],c['rows'],c['r'],qs,{q:0 if q==7 else c['error'] for q in qs}))
    return rows

class Tape:
    def __init__(self,qs,answers):
        self.pending=list(zip(map(int,qs),map(int,answers),strict=True))
    def __call__(self,q):
        x,y=self.pending.pop(0)
        assert q==x
        return y

def masked():
    data=public()
    done=0
    points={}
    for t in csv.DictReader(open('traces.csv')):
        i,name,b=int(t['i']),t['arm'],int(t['b'])
        tape=Tape(t['q'],t['answers'])
        expected=int(t['pred']) if t['pred'] else None
        y=decide(name,*data[i],b,tape)
        assert y==expected and not tape.pending
        points[i,b,name]=(t['q'],y)
        done+=1
    assert all(points[i,b,'Rfirst']==points[i,b,'Ascan'] for i in range(96) for b in range(4))
    print('redacted replays',done,'Rfirst equals rational unweighted R',96*4)

def schedule_control():
    # Follow up on the small variation in scheduling on algebra workloads.
    for c in grid():
        if c.label not in ('base','variables3','variables4','budget2','archive'):continue
        bank,_=build(c)
        res={}
        for kind in ('fixed','uniform','cold','guided'):
            n=ok=cost=wrong=0
            for h,tests in workload(c):
                history=[] if kind=='cold' else h
                counts=fit(bank,history)
                for rows,r,qs,e,answers,y in tests:
                    ws=list(materialize(bank,counts,len(history),rows,True))
                    called=[]
                    def ask(q):
                        assert q in qs and q!=r and q not in called and len(called)<c.budget
                        called.append(q)
                        return answers[q]
                    pred=order(rows,ws,r,qs,e,6,c.budget,ask,'guided' if kind=='cold' else kind)
                    n+=1
                    ok+=pred==y
                    wrong+=pred is not None and pred!=y
                    cost+=len(called)
            assert not wrong
            res[kind]=(ok,cost)
        print(c.label,n,res)
if __name__=='__main__':
    masked()
    schedule_control()
