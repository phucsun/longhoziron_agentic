from collections import Counter
from pathlib import Path
import csv,sys,time
import induction as learn
from policies import solve,direct
from evidence import factual27,factual28,Missing,base
sys.path.insert(0,str(base/'verify24'))
from decision import intervals

def bounds(rows,ref,cap,read,b):
    bands=intervals(cap,rows,ref)
    out={v for vs in bands.values() for v in vs}
    if len(out)>1 and b and any(a==z for a,z in bands.values()):
        out=set(bands.get(read(0),()))
    if len(out)==1:return next(iter(out))

def trial(i,kind,args,meter,cache):
    start=time.process_time_ns()
    if kind==27:
        rows,x,y,ref,cap,p,s=args
        fits,m=learn.vector_worlds(*args)
        counts=Counter(r[-1] for r in rows)
        rights={'cache':[0,1],'plus':[0,1]+[q for q,v in [(2,p),(3,s)] if v is None]}
    else:
        history,rows,ref,cap=args
        y=rows[-1][1]
        fits,m=learn.scalar_worlds(*args)
        counts=Counter(row[1] for h in history for row in h)
        rights={'meter':[0]}
    cost=time.process_time_ns()-start
    weighted={w:n*(1+counts[w[1][1] if kind==27 else w[0]]) for w,n in m.items()}
    if kind==27:
        other=learn.vector_worlds(*args,declared=True)[1]
    else:
        other=learn.scalar_worlds([],rows,ref,cap)[1]
    for access,qs in rights.items():
        for budget in range(3):
            for method in ['candidate','enum','frequency','ec2','targetMI','weighted','direct',
                           'declared' if kind==27 else 'fresh']:
                obs=[]
                def read(q):
                    assert q in qs and q not in obs and len(obs)<budget
                    obs.append(q)
                    return meter(q)
                missing=0
                pool=(other if method in ('declared','fresh') else weighted
                      if method in ('frequency','weighted') else m)
                start=time.process_time_ns()
                try:
                    if method=='direct':
                        plan=(direct(x,y,ref,cap,p,qs,read,budget) if kind==27 else
                              bounds(rows,ref,cap,read,budget))
                    else:
                        plan=solve(method,pool,y,qs,read,budget)
                except Missing:
                    missing=1
                    plan=None
                cpu=time.process_time_ns()-start
                yield dict(source=kind,i=i,rights=access,b=budget,method=method,plan=plan,
                           missing=missing,q=''.join(map(str,obs)),cache=cache,
                           fit=len(fits),support=len(m),targets=len({k[0] for k in m}),
                           fit_us=cost/1e3,policy_us=cpu/1e3)
if __name__=='__main__':
    with open(sys.argv[1],'x',newline='') as fp:
        writer=None
        for k,ids,get in [(27,range(24,60),factual27),
                          (28,list(map(int,Path('cases.txt').read_text().split())),factual28)]:
            for i in ids:
                for row in trial(i,k,*get(i)):
                    if writer is None:
                        writer=csv.DictWriter(fp,list(row),lineterminator='\n')
                        writer.writeheader()
                    writer.writerow(row)
                fp.flush()
