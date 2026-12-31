from recovery import *
import json,time
def truth(k,a,u):
    # separate generator/scorer
    return a if k==0 or (k==2 and a>=u) else u
def cases():
    for level in range(1,6):
        n=[0,0,0,0,1,2][level]
        for ks in product(range(3),repeat=n):
            for signals in product((1,2,3,4),repeat=n):
                for active in product((0,1),repeat=n):
                    for ext in ([2,3] if level==3 else [None]):
                        # additional legitimate field on root resource for L2,L4,L5
                        pre=[1]+[0]*n+[0];post=[3]+pre[1:]
                        live=post.copy();target=pre.copy()
                        if level in [2,4,5]:live[-1]=target[-1]=7
                        if ext is not None:live[0]=target[0]=ext
                        for j,k in enumerate(ks):
                            live[j+1]=truth(k,live[j],signals[j])
                            target[j+1]=truth(k,target[j],signals[j])
                        # L4/5 include matched null effects and masked dependencies
                        for count in [0,2]:
                            obs=[[(live[j],u,live[j+1])]+[(x,b,truth(k,x,b)) for x,b in [(1,3),(3,1)][:count]] for j,(k,u) in enumerate(zip(ks,signals))]
                            log=(pre[:-1],post[:-1],live[:-1],signals,active,obs,ext is None,level==1)
                            yield level,ks,count,log,live,target
def run():
 for i,(level,ks,count,log,live,target) in enumerate(cases()):
    _,_,_,signals,active,_,_,_=log
    result={}
    for m in ('snapshot','field','version','three','owner','conflict','C13','C14','first','C15'):
        start=time.perf_counter_ns()
        patch,cert=({0:1,len(live)-1:0},True) if m=='snapshot' else plan(log,m)
        dt=time.perf_counter_ns()-start
        y=[patch.get(j,x) for j,x in enumerate(live)]
        imm=sum(a!=b for a,b in zip(y,target))
        violations=sum(r and y[j+1]!=truth(k,y[j],signals[j]) for j,(k,r) in enumerate(zip(ks,active)))
        for j,k in enumerate(ks):
            if active[j]:y[j+1]=truth(k,y[j],signals[j])
        loss=sum(a!=b for a,b in zip(y,target))
        if m=='C15':assert loss<=result['owner']['loss']
        if m in ('C14','C15') and cert:assert not loss
        if m=='C14' and count:assert cert
        result[m]=dict(loss=loss,immediate=imm,bad=sum(x==b!=a for x,a,b in zip(live,y,target)),inv=violations,
          writes=len(patch),down=sum(0<j<=len(ks) for j in patch),ns=dt,accept=cert,kept=y[-1]==target[-1])
    print(json.dumps(dict(id=i,L=level,ks=ks,n=count,active=active,u=signals,live=live,target=target,R=result)))
if __name__=='__main__':run()
