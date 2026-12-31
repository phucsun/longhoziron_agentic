import json,statistics
from pathlib import Path
root=Path('raw')
twins=sorted(root.glob('*-twin.json'))
assert len(twins)==60
print('method manual react new0 new1 drift ood | abstain harm preserve reads keys median_us')
check={}
for m in 'snapshot owner subtract passive cold ours always'.split():
    counts=dict.fromkeys('manual react new0 new1 drift ood'.split(),0)
    abstain=harm=preserve=reads=keys=0
    times=[]
    for t in twins:
        goal=json.loads(t.read_text())[0]
        group,u,l,_=t.stem.split('-')
        before,plan,n,delta,after,cpu,trace=json.loads(t.with_name(t.name.replace('twin',m)).read_text())
        rows=[obj['data'] for op,req,obj in trace if op=='PATCH' and 'tag' in req['data']][:int(l)]
        assert len(rows)==int(l) and check.setdefault(t,rows)==rows
        assert after==(before if plan is None else plan)
        counts[group]+=after==goal
        abstain+=plan is None
        harm+=any(before[k]==goal[k]!=after[k] for k in goal)
        preserve+=after['tag']==goal['tag']
        reads+=n
        keys+=len(delta)
        times.append(cpu/1000)
    print(m,*counts.values(),'|',abstain,harm,preserve,reads,keys,round(statistics.median(times),1))
