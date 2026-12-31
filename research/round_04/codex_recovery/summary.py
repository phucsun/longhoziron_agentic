import json,collections,statistics,random,sys
def risk(rows,index,cov=.75):
    groups=collections.defaultdict(list)
    for r in rows:
        for x in r['cells']:
            if x[1]:groups[x[index]].append(x[0])
    left=total=cov*sum(map(len,groups.values()))
    err=0
    for k in sorted(groups,reverse=True):
        size=min(len(groups[k]),left)
        err+=size*statistics.mean(groups[k])
        left-=size
    return 100*err/total
def summarize(rows):
    print(sum((collections.Counter(r['stats']) for r in rows),collections.Counter()))
    print('wrong, flagged, found, false alarms, edits, wrong edits, support risk, model risk')
    cells=[x for r in rows for x in r['cells']]
    print(sum(x[0] for x in cells),sum(x[0] and x[3]<1 for x in cells),sum(x[0] and x[4] for x in cells),sum(not x[0] and x[3]<1 for x in cells),sum(x[1] for x in cells),sum(x[0] and x[1] for x in cells),risk(rows,2),risk(rows,3))
    for a,b in [('joint','support'),('D','support')]:
        diff=[statistics.mean(r['arms']['DIV'][b])-statistics.mean(r['arms']['DIV'][a]) for r in rows]
        rng=random.Random(42)
        ci=sorted(100*sum(diff[i] for i in ix)/sum(rows[i]['damage'] for i in ix) for ix in (rng.choices(range(12),k=12) for _ in range(2000)))
        print(a,b,100*sum(diff)/sum(r['damage'] for r in rows),ci[50],ci[1949],{1300+i:round(d,3) for i,d in enumerate(diff) if d})
if __name__=='__main__':summarize(list(map(json.loads,open(sys.argv[1]))))
