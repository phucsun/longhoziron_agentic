import json,sys,random,statistics
def report(path):
    rows=sorted(map(json.loads,open(path)),key=lambda r:r['seed'])
    assert [r['seed'] for r in rows]==list(range(1300,1312))
    damage=sum(r['damage'] for r in rows)
    print('damage',damage,'base',sum(r['base'] for r in rows),'oracle',[sum(r['oracle'][i] for r in rows) for i in range(3)])
    for arm in rows[0]['arms']:
        print(arm)
        a=[r['arms'][arm] for r in rows]
        for k in a[0]:
            totals=[round(sum(x[k][i] for x in a),3) for i in range(3)]
            print(k,totals,round(100*(1-statistics.mean(totals)/damage),3))
        for meth,vs in [('joint','D'),('joint','V'),('joint','rotated'),('adaptive','joint'),('adaptive','D'),('adaptive','V'),('adaptive','support')]:
            if meth not in a[0] or vs not in a[0]:continue
            diff=[statistics.mean(x[vs])-statistics.mean(x[meth]) for x in a]
            rng=random.Random(42)
            ratios=sorted(100*sum(diff[i] for i in ix)/sum(rows[i]['damage'] for i in ix) for ix in (rng.choices(range(12),k=12) for _ in range(2000)))
            print(meth,vs,*[round(x,2) for x in (100*sum(diff)/damage,ratios[50],ratios[1949])],{i+1300:round(x,2) for i,x in enumerate(diff) if abs(x)>1e-8})
if __name__=='__main__':report(sys.argv[1])
