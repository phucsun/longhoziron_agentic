import json,random,sys
from witness import I,model,evidence,influence,select
from mutate import source,load
from replay import Graph,loss
from paired import compare

def probe(s,w,arms,mask):
    src=source(s)
    start=w['s0']
    events=I.J(w['E'])
    agent=[e for e in events if e['writer']=='agent']
    assert len(agent)==3
    for j,e in enumerate(agent):
        if not (mask>>j)&1:e['writer']='user'
    scores,_,base=evidence(src,start,events)
    W,stats,peak=influence(src,start,events,scores,base)
    ids=list(scores)
    perms=random.Random(s)
    orders=[perms.sample(ids,len(ids)) for _ in range(20)]
    ranks={'support':lambda i:(-scores[i],),'early':lambda i:(-scores[i],-i),
           'constrained':lambda i:(-scores[i],peak[i])}
    if mask==7:
        for arm in ['DIV','TGTA']:
            graph=Graph(start,events,[h for h,r in arms[arm]])
            D={q:sum(z!=v[0] for z in v[1:]) for q,v in graph.writes.items()}
            ranks[arm]=lambda i,d=D:d[i]
            ranks[arm+'-S']=lambda i,d=D:(d[i],-scores[i])
            ranks['S-'+arm]=lambda i,d=D:(-scores[i],d[i])
            ranks[arm+'-P']=lambda i,d=D:(d[i],peak[i])
            ranks['S-'+arm+'-P']=lambda i,d=D:(-scores[i],d[i],peak[i])
    opts={k:[sorted(p,key=f,reverse=True) for p in orders] for k,f in ranks.items()}
    true=I.M.rules(s)[0]
    lab=Graph(start,events,[model(src),true])
    assert lab.states[lab.base]==base
    target=I.J(I.X.replay(start,events,true,('agent',))[0])
    assert lab.states[lab.targets[1]]==target
    def error(q):return lab.distance(lab.run(1,q),lab.targets[1])
    m={n:[sum(error(q[:b]) for q in rr)/20 for b in (1,2,3)] for n,rr in opts.items()}
    return dict(seed=s,mask=mask,n=len(ids),damage=loss(w['st'],target),base=error(()),arms={'h0':m})

def show(rows):
    damage=sum(r['damage'] for r in rows)
    print('n, damage, base, minimum eligible',len(rows),damage,sum(r['base'] for r in rows),min(r['n'] for r in rows))
    for k in rows[0]['arms']['h0']:
        print(k,round(100*(1-sum(sum(r['arms']['h0'][k]) for r in rows)/(3*damage)),3))
    groups=[]
    for seed in sorted(set(r['seed'] for r in rows)):
        a=[r for r in rows if r['seed']==seed]
        m={k:[sum(r['arms']['h0'][k][i] for r in a) for i in range(3)] for k in a[0]['arms']['h0']}
        groups.append(dict(seed=seed,damage=sum(r['damage'] for r in a),arms={'h0':m}))
    for b in ('support','early'):compare(groups,'constrained',b)
    if 'DIV' in m:
        for k in ('DIV','TGTA'):
            compare(groups,k+'-P',k)
            compare(groups,'S-'+k+'-P','S-'+k)
if __name__=='__main__':
    if len(sys.argv)>1:
        rows=list(map(json.loads,open(sys.argv[1])))
        for full in (True,False):show([r for r in rows if (r['mask']==7)==full])
    else:
        for args in load():
            for mask in range(1,8):print(json.dumps(probe(*args,mask)),flush=True)
