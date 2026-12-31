from pathlib import Path
import statistics,csv,json
from policy import methods
def rows():
    for i in range(16):
        def load(m):return json.loads(Path(f'native/run-{i}-{m}.json').read_text())
        params,twin=load('twin')
        H,L,gap,rich=params
        goal=twin['after']
        expected=sum(twin['events'])
        assert expected==min(4,H-2-gap) and goal[2]==expected+2+gap
        for m in methods:
            p,r=load(m)
            assert params==p and sum(r['events'])==max(0,L-2-gap)
            s=r['after']
            plan=r['plan']
            committed=plan is not None
            predicted=committed and plan[2] is not None
            # Compare every protected field and each initially correct request membership.
            before={f'req-{j}' for j,ok in enumerate(r['events']) if ok}
            actual={k for k in s[3] if k.startswith('req-')}
            want={k for k in goal[3] if k.startswith('req-')}
            preserve=all(s[3].get(k)==v for k,v in goal[3].items() if not k.startswith('req-'))
            harm=not preserve or bool((actual^want)-(before^want))
            ok=s==goal
            yield dict(case=i,rich=int(rich),method=m,ok=int(ok),commit=int(committed),harm=int(harm),
                preserve=int(preserve),predict=int(predicted),wrong_pred=int(predicted and plan[2]!=expected),
                gets=len(r['probes']),retries=len(r['retries']),denied=r['retries'].count(0),
                requests=len(r['trace'])-1-next(a for a,q in enumerate(r['trace']) if q[1]=='POST' and q[2]=='configmaps' and q[3]['metadata']['name']=='req-3'),
                cpu_us=r['cpu']/1000,ms=r['ms'])
if __name__=='__main__':
    data=list(rows())
    with open('native.csv','w') as fp:
        w=csv.DictWriter(fp,data[0].keys())
        w.writeheader()
        w.writerows(data)
    for rich in [1,0]:
        print('rich',rich,'ok commit harm preserve predicted wrong probes retry denied HTTP cpu_us ms')
        for m in methods:
            a=[r for r in data if r['method']==m and r['rich']==rich]
            print(m,*[sum(r[k] for r in a) for k in list(a[0])[3:-2]],*[round(statistics.median(r[k] for r in a),2) for k in ('cpu_us','ms')])
