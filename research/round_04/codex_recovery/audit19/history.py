"""Shadow activation of #0014 minimum-key learning on real decision-time query logs.
No labels from evaluation readback or from no-fault controls."""
from pathlib import Path
import sys,json,collections
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'transfer14'))
from model import signature
from learn import key

def traces(folder):
    rows=[]
    for path in folder.glob('*.json'):
        r=json.loads(path.read_text())
        if r['arm']!='proposed':continue
        for n,v,t in r['queries']:
            _,k,kind,continuous,_=next(x for x in r['contracts'] if x[0]==n)
            b,p,l=[r[z]['data'][k] for z in ('before','post','live')]
            assert b!=p and v in (b,p)
            rows.append((t,(kind,continuous,l==p),int(v==p)))
    return [(x,y) for t,x,y in sorted(rows)]

def fit(history):
    # Reject contradictory observations, do not silently replace them.
    d=collections.defaultdict(set)
    for x,y in history:d[x].add(y)
    unsafe={x for x,s in d.items() if len(s)>1}
    return d,unsafe,signature([(x,y) for x,y in history if x not in unsafe]) if d.keys()-unsafe else []
if __name__=='__main__':
    h=traces(here.parent/'live18/data')
    test=traces(here/'live')
    print('history',collections.Counter(h),'new',collections.Counter(test))
    for n in [0,5,10,20,len(h)]:
        d,unsafe,models=fit(h[:n])
        predicted=[]
        for x,y in test:
            if x not in d or x in unsafe:continue
            out={table[key(s,x)] for s,table in models}
            if len(out)==1:predicted.append(int(y in out))
        print('prefix',n,'keys',[s for s,t in models],'conflict',unsafe,'matched',len(predicted),'wrong',predicted.count(0))
    print('all-history deterministic keys',signature(h))
    print('naive first response errors',sum(y!=next(v for z,v in h if z==x) for x,y in test if x in d))
    # Compose a cold product of possible queried responses with learned support.
    # No environment attestation here. The learned set is scored in shadow only.
    from itertools import product
    learned=fit(h)
    def combine(xs,attested):
        d,unsafe,models=learned
        cold=set(product((0,1),repeat=len(xs)))
        if not attested:return cold
        # One common structure per putative deployment, never mix individual
        # predictions from different structures in the same candidate row.
        supported=set()
        for s,table in models:
            supported.update(y for y in cold if all(
                x in unsafe or x not in d or table[key(s,x)]==bit
                for x,bit in zip(xs,y)))
        return supported
    for shadow in (False,True):
        queries=bad=0
        for f in sorted((here/'live').glob('*-proposed-*.json')):
            r=json.loads(f.read_text())
            active=[(name,k,(kind,continuous,r['live']['data'][k]==r['post']['data'][k]))
                    for name,k,kind,continuous,_ in r['contracts']
                    if r['before']['data'][k]!=r['post']['data'][k] and kind!='follow'
                    and not (kind=='env' and continuous)]
            domain=combine([x for _,_,x in active],shadow)
            if not domain:raise RuntimeError('abstain')
            inferred=[set(row[i] for row in domain) for i in range(len(active))]
            # Only now reveal logged responses for unresolved queries and scoring.
            actual={n:v for n,v,_ in r['queries']}
            for (name,k,_),possible in zip(active,inferred):
                queries+=int(len(possible)>1)
                bad+=int(int(actual[name]==r['post']['data'][k]) not in possible)
        print('trusted live' if not shadow else 'hypothetical shadow only',queries,'unresolved,',bad,'excluded responses')
