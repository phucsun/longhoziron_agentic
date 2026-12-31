from runner import here,old
from score import score
import json,collections,statistics
def rows(path):
    out={}
    for f in path.glob('*.json'):
        r=json.loads(f.read_text())
        assert 'error' not in r,f
        out[r['case'],r['arm'],r['block']]=r
    return out

def action(r):
    return (r.get('patch'),{r['roles'][n]:v for n,v in r['plan'].items()})
if __name__=='__main__':
    db=rows(here/'live')
    assert len(db)==len(set(r['namespace'] for r in db.values()))==108
    print('case arm n ok harm ext restarts reload queries down_s median_s drd linear direct learn')
    for c,a in sorted(set((c,a) for c,a,i in db)):
        rr=[db[c,a,i] for i in range(201,204)]
        ss=[score(r,db[c,'control',r['block']]) for r in rr]
        assert all(x['queries']<=2 for x in ss)
        print(c,a,len(rr),*[sum(x[k] for x in ss) for k in ('ok','harm','external','restart','reload','queries')],
              round(sum(x['down'] for x in ss),2) if all(x['down']!=None for x in ss) else 'NA',
              round(statistics.median(x['elapsed'] for x in ss),2),
              *[sum(r['counters'][k] for r in rr) for k in ('drd','linear','direct','learn')])
    for a in ('direct','noDRD','noLearn','readall'):
        print('plan differences',a,sum(action(r)!=action(db[c,a,i]) for (c,b,i),r in db.items() if b=='proposed'))
    print('solver excluding queries, ms', [round((z['solver_ns']-z['callback_ns'])/1e6,3)
          for (_,a,_),r in db.items() if a=='proposed' for z in [r['counters']] if z['drd']])
