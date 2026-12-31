"""Read outcomes only after the complete predictions file has closed."""
from evidence import load27,load28
import csv,statistics,sys
from collections import Counter
from pathlib import Path
def score(path):
    rows=list(csv.DictReader(open(path)))
    assert len(rows)==2208
    seen={}
    for r in rows:
        i=int(r['i'])
        if r['source']=='27':
            goal=load27(i,'twin')[0]
            assert goal['total']==goal['y']
            live=load27(i,'newall')[0]['y']
        else:
            goal=load28(i,'twin')['goal']
            live=load28(i,'ours')['initial']['y']
        pred=r['plan']
        r.update(ok=int(pred==str(goal['y'])),wrong=int(bool(pred) and pred!=str(goal['y'])),
                 reads=len(r['q']),harm=int(bool(pred) and pred!=str(goal['y']) and live==goal['y']))
        assert r['reads']<=int(r['b'])
        if r['method'] in ('candidate','enum'):
            key=(i,r['rights'],r['b'])
            assert seen.setdefault(key,(pred,r['q']))==(pred,r['q'])
    for access in ('cache','plus','meter'):
        subset=[r for r in rows if r['rights']==access]
        print(access,'B method ok wrong harm abstain missing reads cache medFit_us medPolicy_us')
        for b in '012':
            for method in dict.fromkeys(r['method'] for r in subset):
                rs=[r for r in subset if r['b']==b and r['method']==method]
                if b=='0' and method not in ('candidate','direct','declared','fresh'):continue
                if access=='meter' and b=='2':continue
                def total(k):return sum(int(r[k]) for r in rs)
                print(b,method,total('ok'),total('wrong'),total('harm'),len(rs)-total('ok')-total('wrong')-total('missing'),
                      total('missing'),total('reads'),total('cache'),
                      '-' if method in ('direct','fresh','declared') else round(statistics.median(float(r['fit_us']) for r in rs)),
                      round(statistics.median(float(r['policy_us']) for r in rs)))
        targets=[r for r in subset if r['method']=='candidate' and r['b']=='2']
        print('fit counts',dict(Counter(r['fit'] for r in targets)),'queries',dict(Counter(r['q'] for r in targets)))
        print('unsolved',[(r['i'],r['q'],r['fit']) for r in targets if not r['ok']])
    return rows
if __name__=='__main__':score(sys.argv[1])
