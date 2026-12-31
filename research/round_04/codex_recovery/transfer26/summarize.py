import csv,statistics
from collections import Counter
rows=list(csv.DictReader(open('metrics.csv')))
for r in rows:
    for k in ('case','ok','harm','preserve','commit','cost','budget'):
        r[k]=int(r[k])
    r['confidence']=float(r['confidence'])
def select(m,b=2,out=False):
    return [r for r in rows if r['budget']==b and r['method']==m and (r['group']=='violated')==out]
def counts(s):
    return tuple(sum(r[k] for r in s) for k in ('ok','commit','harm','cost'))
def med(s,k):
    return round(statistics.median(float(r[k]) for r in s),2) if s[0][k] else '-'
assert all(r['preserve'] for r in rows)
groups=list(dict.fromkeys(r['group'] for r in select('ours')))
print(groups)
for m in dict.fromkeys(r['method'] for r in rows):
    s=select(m)
    print(m,counts(s),med(s,'cpu_us'),med(s,'ms'),[sum(t['ok'] for t in s if t['group']==g) for g in groups],counts(select(m,2,True)))
for b in (0,1,2):
    for m in ['guard','key','path','newuniform','newfreq','ours','oracle']:
        print(b,m,counts(select(m,b)))
with open('curve.csv','w') as f:
    w=csv.writer(f)
    w.writerow('budget outside threshold coverage risk harm reads correct executions'.split())
    for b in range(3):
        for out in (False,True):
            s=select('prob',b,out)
            for t in sorted({r['confidence'] for r in s}|{0,.5,.75,.9,1}):
                a,c,h,_=counts([r for r in s if r['confidence']>=t])
                w.writerow([b,out,t,c/len(s),1-a/c if c else '',h/len(s),counts(s)[3],a,c])
                if t in (0,.5,.75,.9,1) and b==2: print(out,t,a,c,h)
