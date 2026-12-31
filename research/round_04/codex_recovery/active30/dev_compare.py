from comparisons import *
from dev import contexts
import json,csv
def compare():
    out=[]
    for i,es,a,rows,r,k,meter in contexts():
        path=Path(f'matched/{i}.json')
        if not path.exists():continue
        run=json.loads(path.read_text())
        traces={int(x):tr for x,tr in json.loads(Path(f'matched/other-{i}.json').read_text()).items()}
        traces[run['meta']['q']]=run['clones'][0]
        assert sorted(traces)==[x for x in range(k+1) if x!=r and x not in {z[0] for z in rows}]
        def read(x):return int(traces[x][-1][4]['y'])
        def oracle():return compatible(((0,(1,0,1),2),),rows,k)
        menu=[Query(x) for x in sorted(traces)]
        for name in METHODS:
            used=a if name=='A' else es
            if name=='A':
                log=choose('B',used,rows,k,r,menu,read,i,oracle)
            else:log=choose(name,used,rows,k,r,menu,read,i,oracle)
            if name=='B':
                assert log['q']==run['meta']['q'] and log['plan']==run['y']
            out.append(dict(i=i,arm=name,q=log['q'],observed=log['answer'],pred=log['plan'],
                            exact=int(log['plan']==run['goal']['y']),cost=log['cost']))
        # Exact average over the uniform random single probe, without label-driven inputs.
        mass=0
        for q in menu:
            log=choose('random',es,rows,k,r,[q],read,i)
            mass+=int(log['plan']==run['goal']['y'])/len(menu)
        out.append(dict(i=i,arm='uniform_mean',exact=mass,cost=1))
    with open('matched.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(out[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    for name in METHODS+['uniform_mean']:
        print(name,sum(o['exact'] for o in out if o['arm']==name),sum(o['cost'] for o in out if o['arm']==name))
if __name__=='__main__':compare()
