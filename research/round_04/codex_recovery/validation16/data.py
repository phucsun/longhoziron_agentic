import json,sys,random
from pathlib import Path
F=Path(__file__).resolve().parent/'replay/codex_recovery/c16_decision'
sys.path.insert(0,str(F))
from acquire import episode,evalfn
from decision import build
from robust import choose
from guard import deadline
def dataset():
 for line in open(F/'extra.jsonl'):
    row=json.loads(line);i=row['i']
    g=random.Random(i);a,b=g.sample(range(1,5),2)
    u=[g.randint(1,4) for _ in range(g.randint(1,2))]
    h=tuple((g.randrange(8),g.choice([1,2,99])) for _ in u)
    x=episode('rep',i,a,b,u,h)
    yield x,row['R']
def sim(x,p,late=False):
 y=[p.get(j,w) for j,w in enumerate(x['v'])]
 def loss():return sum(a!=b for a,b in zip(y,x['truth']))
 mid=loss();ops=0
 for j,(k,d) in enumerate(x['hidden']):
    if not late and d<=2:
        z=evalfn(k,y[j],x['u'][j])
        ops+=z!=y[j+1];y[j+1]=z
 return mid,loss(),len(p)+ops
def fixed(x,b):
 Q=x['archive'];v=x['v'];root=x['root'];u=x['u'];read=x['answers'].__getitem__
 H,T,N,leaf,parts,search=build(root,v,u,Q)
 out={}
 for m in ['robust','entropy','ec2']:
    I=tuple(range(len(H)));A=[]
    if m=='robust':A=list(choose(root,v,u,Q,b,read)[2])
    for q in A:I=parts(I,q)[read(q)]
    while len(A)<b:
        if m=='ec2':
            # Uniform EC2. Remaining cross-target edges after each answer.
            from collections import Counter
            def key(q):
                return sum(len(J)*(len(J)**2-sum(t*t for t in Counter(T[i] for i in J).values())) for J in parts(I,q).values())
            q=min((q for q in range(6) if q not in A),key=key)
        else:q=search(I,1,'model')[1]
        if q is None:q=next(q for q in range(6) if q not in A)
        I=parts(I,q)[read(q)];A.append(q)
    p,c=deadline(T,I,v)
    out[m]=dict(p=p,a=A,c=c)
 return out
if __name__=='__main__':
 for x,R in dataset():
    out={}
    for m,a in R.items():
        p={int(j):z for j,z in a['p'].items()}
        assert all(sim(x,p,t)[1]==a[k] for t,k in enumerate(['stable','late']))
        out[m]=dict(a,mid=sim(x,p)[0],ops=sim(x,p)[2],strict=int(a['c']),partial=0<sim(x,p)[1]<sim(x,{})[1])
    for b in [0,1,2]:
        for m,z in fixed(x,b).items():
            p=z['p'];mid,stable,ops=sim(x,p)
            out[m+str(b)+'fixed']=dict(z,mid=mid,stable=stable,ops=ops,late=mid)
    print(json.dumps(dict(x=x,R=out)))
