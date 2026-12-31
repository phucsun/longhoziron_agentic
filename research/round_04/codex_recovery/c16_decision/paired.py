from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'parent13'))
import recovery as r
from experiment import cases,truth
def run(log,ks,target,mode):
    pre,post,v,u,active,*_=log
    y=v.copy()
    edits=ops=0
    def err():return sum(a!=b for a,b in zip(y,target))
    def patch(p):
        nonlocal edits
        for j,b in p.items():
            if y[j]!=b:edits+=1
            y[j]=b
    def sweep():
        nonlocal ops
        for j,k in enumerate(ks):
            if active[j]:
                b=truth(k,y[j],u[j])
                if y[j+1]!=b:ops+=1
                y[j+1]=b
    def inv():
        return sum(active[j] and truth(k,y[j],u[j])!=y[j+1] for j,k in enumerate(ks))
    if mode=='project':p=r.project(log)[0]
    elif mode=='C15':p=r.plan(log,mode)[0]
    elif mode=='C13':p=r.plan(log,mode)[0]
    else:p=r.plan(log,'owner')[0]
    patch(p)
    path=[err()];bad=[inv()]
    sweep();path.append(err());bad.append(inv())
    if mode=='wait':
        patch(r.plan(log,'C13')[0]);bad.append(inv())
    else:bad.append(inv())
    path.append(err())
    sweep();path.append(err());bad.append(inv())
    return dict(edits=edits,total=ops+edits,path=path,inv=bad,
                finish=next((i for i in range(4) if not any(path[i:])),None))
if __name__=='__main__':
    for i,(L,k,n,log,v,t) in enumerate(cases()):
        a={m:run(log,k,t[:-1],m) for m in ['owner','wait','C13','C15','project']}
        assert a['C15']==a['project']
        print(json.dumps(dict(i=i,L=L,n=n,a=a)))
