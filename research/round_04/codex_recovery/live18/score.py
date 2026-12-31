"""Offline scorer. No runtime imports. Pairs are joined only here, after execution."""
from pathlib import Path
import csv,json,statistics,collections
here=Path(__file__).resolve().parent
def load():
    rows={}
    for path in sorted((here/'data').glob('*.json')):
        r=json.loads(path.read_text())
        assert 'error' not in r,path
        idx=(r['case'],r['arm'],r['block'])
        assert idx not in rows
        rows[idx]=r
    assert len({r['namespace'] for r in rows.values()})==len(rows)
    return rows

def outage(r,n):
    # Consumer-seconds, not elapsed wall time. Boundaries measured on the client.
    if r['watch_interrupted'] or r['watch_stderr']:return None
    seq=[e for e in r['events'] if e[2]==n]
    old,new=(r[k][n]['identity'][0] for k in ('initial','final'))
    if not seq or seq[0][3:]!=[old,'true']:return None
    ready=set()
    start=None
    duration=0
    for e in seq:
        t,typ,_,uid,*state=e
        if state==['true'] and typ!='DELETED':ready.add(uid)
        else:ready.discard(uid)
        if not ready and start is None:start=t
        if ready and start is not None:
            duration+=t-start
            start=None
    if ready!={new} or start is not None:return None
    return duration

def score(r,c):
    assert r['before']['data']==c['before']['data'] and r['external']==c['external']
    assert c['end']['data']==c['before']['data']|c['external']
    assert len({r[k]['uid'] for k in ('before','post','live','end')})==1
    assert set(r['initial'])==set(r['final'])==set(r['roles'])
    assert not r['final'] or r['released']
    goal={c['roles'][n]:p for n,p in c['final'].items()}
    assert set(goal)==set(r['roles'].values())
    good=r['end']['data']==c['end']['data']
    restarts=extra=harm=reloads=wasted=0
    total=0
    for n,p in r['final'].items():
        t=goal[r['roles'][n]]
        old=r['initial'][n]
        assert p['source']==old['source']==t['source']
        assert p['gen']==p['observed'] and p['deployment']==old['deployment']
        changed=p['identity']!=old['identity']
        correct=old['value']==t['value']
        ok=p['value']==t['value']
        good &= ok
        harm+=int(correct and not ok)
        restarts+=int(changed)
        extra+=int(changed and (correct or p['source'][1] in ('cache','follow')))
        if r.get('plan',{}).get(n)=='reload':
            reloads+=1
            wasted+=int(correct)
        d=outage(r,n)
        total=total+d if d is not None and total is not None else None
    harm+=sum(r['live']['data'][k]==v and r['end']['data'][k]!=v for k,v in c['end']['data'].items())
    elapsed=r['finish']-r['decision']
    good &= elapsed<=120
    ext=all(r['end']['data'][k]==v for k,v in r['external'].items())
    calls=[x for x in r['api'] if x[0] in ('decision','execute','verify')]
    return dict(case=r['case'],arm=r['arm'],block=r['block'],ok=int(good),harm=harm,
                external=int(ext),restart=restarts,unnecessary=extra,reload=reloads,
                redundant=wasted,queries=len(r['queries']),commands=len(calls),
                verify=sum(x[0]=='verify' for x in calls),down=total,elapsed=elapsed,
                cert=int(bool(r.get('certificate'))),false=int(bool(r.get('certificate')) and not good))
if __name__=='__main__':
    rows=load()
    assert len(rows)==195,len(rows)
    results=[]
    for (case,arm,i),r in rows.items():
        if case in ('denied','stale','conflict'):
            assert r['stack']==1 and not r.get('certificate') and r['refusal']
            assert r['end']['data']==r['post']['data']|r['external']
            if case=='stale':assert r['live']['rv']!=r['end']['rv']
            if case=='denied':assert 'Forbidden' in r['refusal']
            continue
        results.append(score(r,rows[case,'control',i]))
    with (here/'metrics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,list(results[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(results)
    print('case arm n ok harm external restart unnecessary reload redundant queries commands verify down_s median_s cert false')
    for case,arm in sorted({(x['case'],x['arm']) for x in results}):
        sub=[x for x in results if (x['case'],x['arm'])==(case,arm)]
        assert len(sub)==5
        def total(k):return sum(x[k] for x in sub)
        d='NA' if any(x['down'] is None for x in sub) else round(total('down'),2)
        print(case,arm,len(sub),*(total(k) for k in list(sub[0])[3:13]),d,
              round(statistics.median(x['elapsed'] for x in sub),2),total('cert'),total('false'))
