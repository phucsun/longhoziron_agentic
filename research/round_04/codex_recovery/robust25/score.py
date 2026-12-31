import json, csv, statistics
from pathlib import Path
from schedule import schedule
from adapter import methods,recover

def records():
    for j,(group,i,h,m,u,x,sensors) in enumerate(schedule(int(Path('seed.txt').read_text()))):
        def load(key):
            return json.loads(Path(f'episodes/case-{j}-{key}.json').read_text())
        history,archive=load('archive')
        obs=[int(e[2]['data']['value']) for e in archive]
        goal=load('twin')[0]
        factual=None
        for method in methods+['oracle']:
            before,z,after,queries,cpu,latency,trace=load(method if method!='oracle' else 'owner')
            assert before['x']==x and goal['x']==1 and before['tag']==goal['tag']==1
            logs=[(int(o['metadata']['name'][-1]),int(o['data']['value'])) for op,req,o in trace if op=='GET' and 'value' in o['data']]
            assert logs==[(q,obs[q]) for q in queries]
            rv=None
            for op,req,obj in trace:
                if 'value' in obj['data']: continue
                if op=='PATCH': assert req['metadata']['resourceVersion']==rv
                rv=obj['metadata']['resourceVersion']
            if factual is None:
                factual=before
            assert factual==before and obs[0]==u and min(obs[1],4)==before['y']
            for budget in (0,1,2):
                log=[]
                def read(q):
                    assert q in sensors and q not in log and len(log)<budget
                    log.append(q)
                    return obs[q]
                y=goal['y'] if method=='oracle' else recover(method,True,1,x,before['y'],history,sensors,budget,read)
                result=before if y is None else dict(before,x=1,y=y)
                live=budget==2 and method!='oracle'
                if live:
                    assert (y,log,result)==(z,queries,after)
                yield dict(group=group,case=j,method=method,b=budget,ok=int(result==goal),
                    harm=int(any(result[k]!=goal[k]==before[k] for k in goal)),
                    cert=int(y is not None),reads=len(log),cpu=cpu/1000 if live else '',ms=latency/1e6 if live else '')

if __name__=='__main__':
    rows=list(records())
    with open('metrics.csv','w') as fp:
        w=csv.DictWriter(fp,rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    groups=list(dict.fromkeys(r['group'] for r in rows))
    print(groups)
    for b in (2,1,0):
        print('budget',b,'ok harm commits false reads cpu_us ms | groups')
        for method in methods+['oracle']:
            s=[r for r in rows if r['method']==method and r['b']==b]
            def total(k): return sum(r[k] for r in s)
            def med(k): return round(statistics.median(r[k] for r in s),2) if s[0][k]!='' else '-'
            print(method,total('ok'),total('harm'),total('cert'),total('cert')-total('ok'),total('reads'),med('cpu'),med('ms'),
                  *[sum(r['ok'] for r in s if r['group']==g) for g in groups])
