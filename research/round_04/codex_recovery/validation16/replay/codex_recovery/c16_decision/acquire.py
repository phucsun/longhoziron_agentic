from decision import *
import random,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'parent13'))
from experiment import cases
from itertools import combinations
def evalfn(k,x,u):
    if k>3:return k-3
    if k==0:return x
    if k==1:return u
    return x if (x>=u)==(k==2) else u
def generate():
    for i,(l,k,n,log,_,_) in enumerate(cases()):
        if l>=4 and not n:yield 'dev',i,1,3,log[3],tuple((a,1 if b else 99) for a,b in zip(k,log[4]))
    for i in range(932000,932360):
        g=random.Random(i)
        root,wrong=g.sample(range(1,5),2)
        u=[g.randint(1,4) for _ in range(g.randint(1,2))]
        yield 'fresh',i,root,wrong,u,tuple((g.randrange(8),g.choice([1,2,99])) for _ in u)
def episode(split,i,root,wrong,u,hidden):
    g=random.Random(i+123456)
    v=[wrong];true=[root]
    for b,(k,d) in zip(u,hidden):
        v.append(evalfn(k,v[-1],b));true.append(evalfn(k,true[-1],b))
    Q=[(j,*g.sample(range(1,5),2),g.randint(1,4),g.randint(1,2)) for j in range(len(u)) for _ in range(6//len(u))]
    g.shuffle(Q)
    def read(q):
        j,x,z,b,t=Q[q];k,d=hidden[j]
        return evalfn(k,x if t<d else z,b)
    H,T,N,leaf,parts,search=build(root,v,u,Q)
    full=tuple(range(len(H)))
    assert hidden in H and T[H.index(hidden)]==tuple(true)
    def measure(I,p):
        y=[p.get(j,b) for j,b in enumerate(v)]
        for j,(k,d) in enumerate(hidden):
            if d<=2:y[j+1]=evalfn(k,y[j],u[j])
        loss=sum(a!=b for a,b in zip(y,true))
        return loss
    rand=g.sample(range(6),2)
    diverse=[]
    while len(diverse)<2:
        def distance(q):
            return min(sum(a!=b for a,b in zip(Q[q],w)) for w in ([Q[j] for j in diverse] or [(j,v[j],v[j],u[j],0) for j in range(len(u))]))
        diverse.append(max((j for j in range(6) if j not in diverse),key=distance))
    row=dict(split=split,i=i,u=u,v=v,root=root,archive=Q,answers=[read(q) for q in range(6)],hidden=hidden,truth=true,arms={})
    def restrict(I,q):return parts(I,q)[read(q)]
    for b in (0,1,2):
        for m in (['none'] if b==0 else ['random','recent','diverse','model','necessity','decision','oracle']):
            I=full;asked=[]
            if m=='oracle':
                def best():
                    for c in range(b+1):
                        for queries in combinations(range(6),c):
                            J=full
                            for q in queries:J=restrict(J,q)
                            yield (leaf(J)[1][0]>0,leaf(J)[1][0]/len(J),c),queries,J
                _,asked,I=min(best())
            else:
                for t in range(b):
                    if m in ['random','recent','diverse']:q={'random':rand,'recent':[5,4],'diverse':diverse}[m][t]
                    else:q=search(I,b-t,m)[1]
                    if q is None:break
                    asked.append(q);I=restrict(I,q)
            p,risk=leaf(I);loss=measure(I,p)
            assert risk[0] or loss==0
            row['arms'][m+str(b)]=dict(loss=loss,cert=not risk[0],edits=len(p),asked=asked,model=len(I)==1,state=len({T[a] for a in I})==1,
              exact=len({N[a] for a in I})==1,need=len({tuple(k for k,b in N[a]) for a in I})==1)
    row['rootloss']=measure(full,{0:root})
    return row
if __name__=='__main__':
 for args in generate():print(json.dumps(episode(*args)))
