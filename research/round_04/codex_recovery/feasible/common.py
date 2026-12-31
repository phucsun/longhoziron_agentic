from pathlib import Path
import sys,itertools,collections,json,random,statistics,time,inspect
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dev import I,model,load,G
from replay import Graph,loss,flat,apply,call,check
from mutate import source,evidence
from witness import influence,select
import exec21
C=collections.Counter
def rows(name):
    return list(map(json.loads,Path(name).read_text().splitlines()))
def world(seed,t):
    w=I.J(I.E.nw(I.M.rules(seed)[0],t))
    s=w['s0']
    for j,e in enumerate(w['E']):
        if e['writer']=='agent':break
        s=apply(s,e['writes'])
    return dict(s0=s,E=w['E'][j:],st=w['st'],rt=w['rt'])
def obs(w):
    x=w['s0']
    for e in w['E']:
        if e['writer'] not in ('agent','user'):yield x,e,sorted(map(tuple,e['writes']))
        x=apply(x,e['writes'])
    assert x==w['st']
def ci(rows,f):
    rng=random.Random(42)
    def stat(a):return 100*sum(f(r) for r in a)/sum(r['damage'] for r in a)
    bs=sorted(stat(rng.choices(rows,k=len(rows))) for _ in range(2000))
    return [round(x,3) for x in (stat(rows),bs[50],bs[1949])]
def report(m,s,w):
    # Rebase stock conservation: old orders and purchase orders are already in s0.
    a,b,c=map(flat,(s,w['st'],w['rt']))
    null=object()
    keys=a.keys()|b.keys()|c.keys()
    def val(d,k):return d.get(k,null)
    good={k for k in keys if val(b,k)==val(c,k)}
    legitimate={k for k in good if val(b,k)!=val(flat(w['s0']),k)}
    clean=I.J(s)
    for table in ('ord','po'):
        for k in w['s0'][table]:clean[table].pop(k,None)
    return dict(loss=loss(s,w['rt']),bad=sum(val(a,k)!=val(b,k) and val(a,k)!=val(c,k) for k in keys),
      broken=sum(val(a,k)!=val(c,k) for k in good),legit=len(legitimate),
      lost=sum(val(a,k)!=val(c,k) for k in legitimate),inv=int(exec21.inv(clean,w['s0'],w['E'])>0),
      edits=loss(s,w['st']),queries=m)
