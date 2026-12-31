"""After-the-fact diagnostics. No new calls, no imputation of probe outcomes."""
import csv,json
from collections import Counter,defaultdict
from pathlib import Path
from itertools import combinations
from stream import practice,snapshot,available
from evidence import factual27,load28,load27
from induction import fit,value,responses,vector_worlds
from policies import solve

def targets(m):return sorted(set(w[0] for w in m))

def quantitative27():
    with open('breakdown27.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('i group old_targets cache_targets redact_targets full_targets fit'.split())
        stats=Counter()
        old={int(r['id']):r for r in csv.DictReader(open('../consolidate27/drift.csv'))}
        for i in range(24,60):
            args,read,_=factual27(i)
            fs,m=vector_worlds(*args)
            rows,x,y,ref,cap,p,b=args
            assert all(s is None and all(value(e,(a,b,d))==a+b+d
                          for a in range(5) for b in range(3) for d in range(4)) for e,s in fs)
            a,d,v,c=[read(q) for q in range(4)]
            # prior GET cache intact. Redact only the new vector's reference cell.
            cache={k:n for k,n in m.items() if k[1][:2]==(a,d)}
            redact={k:n for k,n in cache.items() if k[1][3]==c and all(
                k[1][2][j]==v[j] for j in range(len(v)) if j!=ref-1)}
            full={k:n for k,n in redact.items() if k[1][2]==v}
            r=old[i]
            w.writerow([i,r['group'],r['y_options'],targets(cache),targets(redact),targets(full),len(fs)])
            for label,xs in [('cache',cache),('redacted',redact),('full',full)]:
                assert load27(i,'twin')[0]['y'] in targets(xs)
                stats[label]+=int(len(targets(xs))==1)
    print('27 support after all permitted reads',dict(stats))

def quantitative28():
    ids=set(map(int,Path('cases.txt').read_text().split()))
    stats=Counter()
    with open('breakdown28.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('id x y fits meter orig_worlds original original_plan goals_before goals_after distinguishing_queries'.split())
        for i,pool,rows,r,k,meter,paid,_ in practice('all'):
            assert all(j<i for j in paid)
            if i not in ids:continue
            entry=load28(i,'ours')
            measured=meter(0) if available(i) else None
            current=[(e,a,u) for e in pool for a,u in responses(e,rows,k)]
            def y(t,x):return min(k,value(t[0],(x,t[1],t[2])))
            def outcomes(ts):return sorted({y(t,r) for t in ts})
            left=[t for t in current if measured is None or t[2]==measured]
            assert left
            pairs=[(v,z) for v,z in combinations(left,2) if y(v,r)!=y(z,r)]
            queries=[x for x in range(5) if x!=r and all(y(v,x)!=y(z,x) for v,z in pairs)] if pairs else []
            original='empty' if entry['y'] is None else 'correct' if entry['y']==entry['initial']['y'] else 'harm'
            assert (original=='empty')==(entry['info']['worlds']==0)
            assert load28(i,'twin')['goal']['y']==entry['initial']['y']
            stats[original,len(outcomes(left))]+=1
            w.writerow([i,[x for x,y0,_ in rows],entry['initial']['y'],len(pool),measured,
                entry['info']['worlds'],original,entry['y'],outcomes(current),outcomes(left),queries])
    print('28 original outcome vs final ambiguity',dict(stats))
    print('surviving syntax',pool)

if __name__=='__main__':
    quantitative27()
    quantitative28()
