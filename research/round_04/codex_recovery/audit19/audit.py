import sys,json,collections
from pathlib import Path
here=Path(__file__).resolve().parent
old=here.parent/'live18'
sys.path[:0]=[str(here),str(old)]
import verify,policy
from alternatives import rules
counts=collections.Counter()
times=[]
for folder in ('data','rights','joined'):
    for f in sorted((old/folder).glob('*.json')):
        r=json.loads(f.read_text())
        counts[folder,'total']+=1
        if r['arm'] not in ('proposed','incarnation'):continue
        counts[folder,r['arm'],'eligible']+=1
        refine=r['arm']=='proposed' and (folder!='data' or r['case'] in ('hot','quiet'))
        data=verify.stripped(r)
        original=verify.drd
        calls=[]
        def spy(*a,**kw):
            calls.append(len(a[0]))
            return original(*a,**kw)
        verify.drd=spy
        result=verify.replay(data,policy,refine)
        verify.drd=original
        assert (result==r.get('refusal') if isinstance(result,str) else result==(r['patch'],r['plan']))
        prev=policy.decide
        policy.decide=lambda b,p,l,rs,read,solver:rules(b,p,l,rs,read,policy)
        direct=verify.replay(data,policy,refine)
        policy.decide=prev
        counts[folder,r['arm'],'changed']+=int(direct!=result)
        counts[folder,r['arm'],'used']+=len(calls)
        counts[folder,r['arm'],'queries']+=len(r['queries'])
        print(folder,f.name,calls,len(r['queries']),result==direct)
        if folder=='data' and r['case']=='multi':
            start=r['decision']
            dur=r['finish']-start
            api=[x for x in r['api'] if x[0] in ('decision','execute','verify')]
            polling=[x for x in api if x[0]=='verify' and x[3][0]=='exec'][len(r['contracts']):]
            gap=len(polling)*2
            costs=[sum(x[2]-x[1] for x in api if x[0]==phase) for phase in ['decision','execute','verify']]
            residual=dur-gap-sum(costs)
            rollout=sum(x[2]-x[1] for x in api if x[3][0]=='rollout')
            times.append([dur,f.name,*costs,rollout,gap,residual])
print(dict(counts))
for t in sorted(times):print('seconds',t)
