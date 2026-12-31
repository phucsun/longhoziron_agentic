from data import *
from decision import answer,target
def case(seed,mode):
    g=random.Random(seed)
    a,b=g.sample(range(1,5),2)
    u=[g.randint(1,4) for _ in range(2)]
    h=[(g.randrange(8),g.choice([1,2,99])) for _ in u]
    if mode=='shared':h[1]=(h[0][0],h[1][1])
    def f(j,x,z,m):
        r=evalfn(h[j][0],x,z)
        if mode=='branch' and x==2:return 5-r
        if mode=='stateful':return max(r,m)
        if mode=='unseen':return 1+(x+z-2)%4
        return r
    mem=[g.randint(1,4) for _ in u]
    def replay(root):
        y=[root]
        for j,z in enumerate(u):y.append(f(j,y[0] if mode=='parent' else y[-1],z,mem[j]))
        return y
    v=replay(b);truth=replay(a)
    Q=[];Y=[]
    for j in [0,1,0,1,0,1]:
        x,w=g.sample(range(1,5),2);z=g.randint(1,4);d=g.randint(1,2)
        Q.append((j,x,w,z,d))
        observed=x if d<h[j][1] else w
        m=g.randint(1,4)
        alt=g.randint(1,4)
        Y.append(f(j,alt if mode=='parent' and j==1 else observed,z,m))
    if mode=='partial':Q=Q[:2];Y=Y[:2]
    return a,v,u,Q,Y,truth,h
def audit(a,v,u,Q,Y,truth,h,mode,seed):
    out=dict(seed=seed,mode=mode,asked=[],cert=False,alarm=False,wrong=False,extra=False,flag=False)
    if mode=='missing':
        out['missing']=True
        return out
    def read(q):out['asked'].append(q);return Y[q]
    try:p,c,_=choose(a,v,u,Q,2,read)
    except KeyError:
        out['alarm']=True;return out
    H,T,N,leaf,parts,_=build(a,v,u,Q)
    I=tuple(i for i,t in enumerate(H) if all(answer(t,Q[q])==Y[q] for q in out['asked']))
    assert I
    out['cert']=c
    if mode=='shared':
        J=[i for i in I if H[i][0][0]==H[i][1][0]]
        assert J and tuple(h) in [H[i] for i in J]
        out['tied']=len({T[i] for i in J})==1
    if mode in ('base','delay'):
        # Same available evidence, change only current reconciliation.
        old,risk=leaf(I)
        from decision import end
        old_y=end(h,u,v,old) if mode=='base' else tuple(old.get(j,x) for j,x in enumerate(v))
        out['old_wrong']=not risk[0] and list(old_y)!=truth
    if c:
        # Held-back observation: choose most recent unused record, no label in selection.
        hold=next((j for j in reversed(range(len(Q))) if j not in out['asked']),None)
        if hold is not None:
            out['extra']=True
            out['flag']=Y[hold] not in parts(I,hold)
        out['wrong']=any(p.get(j,x)!=truth[j] for j,x in enumerate(v))
    return out
if __name__=='__main__':
 for mode in 'base branch parent shared stateful unseen delay partial missing'.split():
    for seed in range(970000,970240):
        print(json.dumps(audit(*case(seed,mode),mode,seed)))
