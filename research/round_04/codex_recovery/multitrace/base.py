import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'feasible'))
from independent import compile_sample,tran
from c6 import *
F=Path(__file__).resolve().parents[1]/'feasible'
def full(s,t):return I.J(I.E.nw(I.M.rules(s)[0],t))
def visible(w):return {k:w[k] for k in ('s0','E','st')}
def prior(logs,s):
    d=None
    for w in logs:d=tran.rows(w['s0'],w['E'],d)
    p=tran.post(d);r=random.Random(s)
    return lambda:model(compile_sample(tran.draw(p,r)))
if __name__=='__main__':
 for a in sorted(rows(G/'noi_ct_dev.jsonl'),key=lambda a:(a['seed'],a['v'])):
    s,j=a['seed'],a['v'];w=full(s,10000+j)
    z={tuple(x[:3]):x[3] for x in a['out']['r']}
    assert a['can']==loss(w['st'],w['rt'])
    h=model(a['code']);h['__builtins__']['len']=len
    x=w['s0']
    for e in w['E']:
        if e['writer']!='agent':x=apply(x,call(h,x,e))
    assert flat(x)==z
    print(json.dumps(dict(s=s,j=j,damage=a['can'],calls=a['goi'],**report(0,x,w))))
