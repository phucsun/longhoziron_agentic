"""Reconstruct A/B input restrictions. No twin labels until the comparison stage."""
from active import *
from stream import practice,available
from run import bounds
from evidence import factual28,load28
import csv,json,random
from itertools import combinations
ids=set(map(int,(root/'discover29/cases.txt').read_text().split()))

def project(rows):
    return tuple((x,y,0) for x,y,_ in rows)

def contexts(mode='all'):
    for i,es,rows,r,k,meter,paid,stored in practice(mode):
        if i not in ids:continue
        h=factual28(i)[0][0]
        a=transfer(GRAMMAR,[(project(w),None) for w in h],k)
        yield i,es,a,project(rows),r,k,meter

def no_probe(es,rows,r,k,meter):
    # Direct one-sensor consensus with the same syntax and histories, no DRD.
    ws=compatible(es,rows,k)
    targets={v[r] for _,_,_,v in ws}
    if len(targets)==1:return str(targets.pop()),'-'
    blocks=defaultdict(set)
    for e,a,u,v in ws:blocks[u].add(v[r])
    if not any(len(g)==1 for g in blocks.values()):return 'abstain','-'
    from evidence import Missing
    try:u=meter()
    except Missing:return 'missing','?'
    t=blocks[u]
    return str(next(iter(t))) if len(t)==1 else 'abstain',str(u)

def audit():
    other={i:es for i,es,*_ in contexts('none')}
    saved={}
    for file,name in [('predictions','meter'),('sequential','all')]:
        for d in csv.DictReader(open(root/'discover29'/(file+'.csv'))):
            if d['rights']==name and d['method']=='candidate' and d['b']=='1':
                saved[name,int(d['i'])]=d['plan'] or ('missing' if int(d['missing']) else 'abstain')
    records=[]
    for i,es,a,rows,r,k,meter in contexts():
        def run(pool):return no_probe(pool,rows,r,k,lambda:meter(0))
        A,_=run(a)
        B,q=run(es)
        assert A==saved['meter',i] and B==saved['all',i]
        current=available(i)
        u=meter(0) if current else None
        def candidates(pool,known=None):return sorted({t for t,v in scalar(pool,rows,r,k,known)})
        m=scalar(es,rows,r,k,u)
        probes=[x for x in range(k+1) if x!=r and x not in [t[0] for t in rows]]
        def separate(x):
            return all(v[x]!=w[x] or t==s for (t,v),(s,w) in combinations(m,2))
        tests={x:sorted(set((v[x],t) for t,v in m)) for x in probes if separate(x)}
        before=candidates(es)
        after=candidates(es,u)
        selected,log=decide(m,[Query(x) for x in probes],lambda x:0,'passive',k,random.Random(0),ref=r)
        goal=load28(i,'twin')['goal']['y']
        f=load28(i,'ours')
        assert goal in after
        no_history=run(GRAMMAR)[0]
        records.append(dict(i=i,rows=[p[:2] for p in rows],goal=goal,A=A,B=B,
            Direct_fair=B,Direct_known=bounds([(x,y,None) for x,y,_ in rows],r,k,meter,1),used_meter=q,logged_meter=u,
            A_syntax=len(a),B_syntax=len(es),A_targets=candidates(a),B_targets=before,
            no_history=no_history,no_prior_meters=run(other[i])[0],
            no_current_meter=before[0] if len(before)==1 else 'abstain',
            fixed_parameter=f['y'] if f['y'] is not None else 'abstain',
            after_all_logged=after,one_test=tests if len(after)>1 else {}))
    with open('cases.csv','w',newline='') as f:
        writer=csv.DictWriter(f,list(records[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
    for arm in ('A','B','no_history','no_prior_meters','no_current_meter','fixed_parameter'):
        print(arm,Counter('ok' if str(d[arm])==str(d['goal']) else d[arm] if d[arm] in ('missing','abstain') else 'wrong' for d in records))
    print('paired',Counter((str(d['goal'])==d['A'],str(d['goal'])==d['B']) for d in records))
if __name__=='__main__':audit()
