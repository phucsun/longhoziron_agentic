import json,csv,sys
from pathlib import Path
sys.path.insert(0,'../causal24')
from core import decide,learn
root=Path('../causal24/raw')
train=json.loads((root/'train.json').read_text())[0]
F=[lambda x,u,a=a:min(4,a*x+u) for a in range(3)]
S=range(5)
def cases():
    for p in sorted(root.glob('*-always.json')):
        g,d,l,_=p.stem.split('-')
        b,_,_,_,_,_,trace=json.loads(p.read_text())
        u=int(next(o['data']['demand'] for op,_,o in trace if 'demand' in o['data']))
        rows=[(int(o['data']['x']),int(o['data']['y']),None) for op,r,o in trace if op=='PATCH' and 'y' in r['data'] and 'x' not in r['data']]
        assert len(rows)==int(l)
        hist=[train[{'manual':0,'react':1,'drift':1}[g]]] if g in ('manual','react','drift') else []
        yield p,b,u,rows,hist
if __name__=='__main__':
    w=csv.writer(sys.stdout)
    w.writerow('case observed target factual24 restore_support forced_sensor expand_only reveal_model failures_all'.split())
    for p,b,u,r,h in cases():
        def run(fs,force=False):
            return decide(fs,S,[(x,y,u if force else None) for x,y,_ in r],1,lambda:u)[0]
        a={'manual':0,'react':1,'new0':0,'new1':1,'drift':0,'ood':2}[p.name.split('-')[0]]
        fits=learn(F[:2],S,h)
        def get(m):return json.loads(p.with_name(p.name.replace('always',m)).read_text())
        t=get('twin')[0]
        def code(v):return 'abstain' if v is None else 'ok' if v==t['y'] else 'harm' if b['y']==t['y'] else 'wrong'
        for m,fs in [('ours',fits),('cold',F[:2])]:
            plan=get(m)[1]
            assert run(fs)==(plan and plan['y'])
        w.writerow([p.stem[:-7],b['y'],t['y'],*[code(x) for x in (run(fits),run(F[:2]),run(fits,True),run(F),run([F[a]]))],
                    ' '.join(m for m in 'owner ours cold always subtract snapshot passive'.split() if get(m)[4]!=t)])
