"""Extract only factual inputs. Never expose an ID, trace object or label to the policy."""
import json
from pathlib import Path

base=Path(__file__).resolve().parent.parent

def load27(i,method):
    return json.loads((base/'transfer26/episodes'/f'c{i}-{method}.json').read_text())

def load28(i,method):
    return json.loads((base/'verify24/raw'/f'{i:03}-{method}.json').read_text())

def factual27(i):
    hist,p,b,archive=load27(i,'archive')
    trace=load27(i,'newall')[-1]
    prior=[o for op,_,o in archive if op=='GET'][:2*len(hist)]
    seen={}
    def unpack(o,key):
        assert o['metadata']['uid']==key and o['immutable']
        v=o['data']
        return int(v['base']) if 'base' in v else tuple(int(v[str(j)]) for j in range(1,5))
    rows=[]
    for j,(a,c,z,d,y,e) in enumerate(hist):
        assert not e
        for k,t in enumerate((a,c)):
            v=unpack(prior[2*j+k],t)
            assert seen.setdefault(t,v)==v
        rows.append((seen[a],seen[c],d,z,y))
    live=[o for op,_,o in trace if op=='GET' and o.get('immutable')]
    assert len(live)==4
    state=load27(i,'newall')[0]
    assert state['total']==state['y']
    ref=int(trace[0][2]['data']['x'])
    def observe(q):
        if q<2:return int(live[q+2]['data']['value'])
        return unpack(live[q-2],(p,b)[q-2])
    return (rows,state['x'],state['y'],ref,5,seen.get(p),seen.get(b)),observe,len(seen)

class Missing(Exception):pass

def factual28(i):
    f=load28(i,'ours')['features']
    def observe(q):
        assert q==0
        # In #28 the meter log shares a file with the twin. Never read its goal.
        for op,_,_,_,data,_ in load28(i,'twin')['meter']:
            if op=='GET':return int(data['demand'])
        raise Missing
    return (f['history'],f['rows'],f['ref'],f['cap']),observe,0
