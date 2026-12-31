from summary import risk
import json,statistics,random,sys,collections
def compare(rows,a,b):
    delta=[]
    for r in rows:
        v=r['arms']['h0']
        delta.append(statistics.mean(v[b])-statistics.mean(v[a]))
    rng=random.Random(42)
    ci=sorted(100*sum(delta[i] for i in ix)/sum(rows[i]['damage'] for i in ix) for ix in (rng.choices(range(len(rows)),k=len(rows)) for _ in range(2000)))
    print(a,b,*(round(t,2) for t in (100*sum(delta)/sum(r['damage'] for r in rows),ci[50],ci[1949])),{r['seed']:round(d,2) for r,d in zip(rows,delta) if d})
if __name__=='__main__':
    for f in sys.argv[1:]:
        rows=list(map(json.loads,open(f)))
        print(f,sum((collections.Counter(r['stats']) for r in rows),collections.Counter()))
        print('risk',risk(rows,2),risk(rows,3))
        for k in ('support','early','top','unit'):compare(rows,'cover',k)
