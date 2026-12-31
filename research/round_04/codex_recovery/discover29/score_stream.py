import csv,sys,statistics
from pathlib import Path
from collections import Counter
from evidence import load27,load28
drift=set(map(int,Path('cases.txt').read_text().split()))
def report(path):
    rows=list(csv.DictReader(open(path)))
    pairs={}
    for r in rows:
        i=int(r['i'])
        if r['source']=='27':
            g=load27(i,'twin')[0]['y']
            y=load27(i,'newall')[0]['y']
        else:
            g=load28(i,'twin')['goal']['y']
            y=load28(i,'ours')['initial']['y']
        if r['method'] in ('candidate','enum'):
            key=(i,r['rights'],r['b'])
            assert pairs.setdefault(key,(r['q'],r['plan']))==(r['q'],r['plan'])
        ok=r['plan']==str(g)
        wrong=not ok and bool(r['plan'])
        r.update(ok=int(ok),wrong=int(wrong),harm=int(wrong and y==g),reads=len(r['q']))
    print('subset history B policy ok wrong harm abstain missing reads historical')
    for name in dict.fromkeys(r['rights'] for r in rows):
        data=[r for r in rows if r['rights']==name]
        maxb=max(r['b'] for r in data)
        for subset in (['27'] if name=='carry' else ['drift','full']):
            rs=[r for r in data if subset!='drift' or int(r['i']) in drift]
            for b in sorted(set(r['b'] for r in data)):
                for m in dict.fromkeys(r['method'] for r in data):
                    if m not in ('candidate','direct') and (subset=='full' or b!=maxb):continue
                    s=[r for r in rs if r['b']==b and r['method']==m]
                    def total(k):return sum(int(r[k]) for r in s)
                    print(subset,name,b,m,total('ok'),total('wrong'),total('harm'),len(s)-total('ok')-total('wrong')-total('missing'),total('missing'),total('reads'),max(int(r['cache']) for r in data))
            if subset=='drift':
                print('failed drift ids',[(r['i'],r['fit'],r['missing']) for r in rs if r['b']==maxb and r['method']=='candidate' and r['ok']==0])
        s=[r for r in data if r['b']==maxb and r['method']=='candidate']
        print('fits',[(r['i'],r['fit'],r['cache']) for i,r in enumerate(s) if not i or r['fit']!=s[i-1]['fit']])
        print('queries',dict(Counter(r['q'] for r in s)))
if __name__=='__main__':report(sys.argv[1])
