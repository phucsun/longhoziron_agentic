from pathlib import Path
import json,csv
from design import cases
from model import methods,solve,action

def records():
    for i,(group,profiles,offsets,history,p,b,x,u,h) in enumerate(cases(int(Path('seed.txt').read_text()))):
        def load(k):
            return json.loads(Path(f'episodes/c{i}-{k}.json').read_text())
        hist,pp,bb,arch=load('archive')
        goal=load('twin')[0]
        z=[int(e[2]['data']['value']) for e in arch[-2:]]
        sensors=[1] if group=='partial' else [0,1]
        data,ys,*_=load('owner')
        assert goal['x']==1 and goal['tag']==data['tag']==1 and data['x']==x
        assert goal['total']==sum(min(5,profiles[p][0]+offsets[b]+u+t%3) for t in range(h))
        obs=(pp,bb,x,tuple(ys),hist,sensors)
        for method in methods+['oracle','prob']:
            if method in methods:
                before,seq,reads,plan,after,cpu,ms,trace=load(method)
                assert (before,seq)==(data,ys)
                assert [int(o['data']['value']) for op,r,o in trace if op=='GET' and 'value' in o['data']]==[z[q] for q in reads]
            for budget in range(3):
                log=[]
                def read(q):
                    assert q in sensors and q not in log and len(log)<budget
                    log.append(q)
                    return z[q]
                if method=='oracle':
                    # correct current response offsets at reference and factual x
                    f=profiles[p][x-1]+offsets[b]
                    r=profiles[p][0]+offsets[b]
                    us=[v for v in range(4) if min(5,f+v)==ys[0]]
                    targets={action(r+v,h) for v in us}
                    if len(targets)>1 and budget:
                        q=sensors[0]
                        targets={action(r+read(q)-(f if q else 0),h)}
                    pred=next(iter(targets)) if len(targets)==1 else None
                else:
                    pred=solve(method,obs,read,budget)
                conf=1
                if method=='prob':pred,conf=pred
                result=data if pred is None else dict(data,x=1,y=pred[0],total=pred[1])
                live=method in methods and budget==2
                if live:
                    assert (log,result,list(pred) if pred else None)==(reads,after,plan)
                yield dict(case=i,group=group,method=method,budget=budget,confidence=conf,
                     commit=int(pred is not None),ok=int(result==goal),harm=int(any(data[k]==goal[k]!=result[k] for k in goal)),
                     preserve=int(result['tag']==goal['tag']),cost=len(log),
                     cpu_us=cpu/1000 if live else '',ms=ms/1e6 if live else '')

if __name__=='__main__':
    rows=list(records())
    with open('metrics.csv','w') as fp:
        w=csv.DictWriter(fp,rows[0].keys())
        w.writeheader()
        w.writerows(rows)
