from worlds import *
import random,json,sys
def sample(i,mode):
    g=random.Random(i)
    root,a=g.sample(list(V),2)
    f=tuple(g.choices(list(V),k=3));h=tuple(g.choices(list(V),k=3))
    if mode=='simple':f=(0,1,2);h=(0,1,2)
    def last(x,y):
        if mode=='wrong_parent':return h[x]
        if mode=='pair':return h[(x+y)%3]
        return h[y]
    b=f[a];c=last(a,b)
    t=(f[root],last(root,f[root]))
    if mode=='memory':t=(t[0],(t[1]+1)%3)
    delay=g.choice([1,2,3,8,13])
    if mode=='shift':delay+=9
    done=delay<=5
    live=(t[0] if done else b,c)
    Q=[(0,x,None) for x in g.sample(list(V),2)]+[(1,x,y) for x,y in g.sample(list(itertools.product(V,V)),4)]
    g.shuffle(Q)
    answers=[f[x] if j==0 else last(x,y) for j,x,y in Q]
    return root,(a,b,c),live,Q,done,answers,t,delay

def run(i,mode):
    root,old,live,Q,done,Y,t,delay=sample(i,mode)
    out={}
    for key in ['nominal','table','parent','no_receipt','assume_fast','read_only','only1','no_query']:
        kind=key if key in ('nominal','table') else 'parent'
        receipt=done and key!='no_receipt'
        observed=live
        if key=='assume_fast':
            # Expect B to reconcile; actions considered correct by the planner in its predicted schedule.
            receipt=False
        B=project(root,old,observed,Q,receipt,kind)
        if key=='assume_fast':
            Z=Counter()
            for ((x,y),ans),w in B.items():Z[((live[0],y),ans)]+=w
            B=Z
        p,calls,n=drd(B,observed,Y.__getitem__,budget=0 if key=='no_query' else 2,cap=1 if key=='only1' else 2,can_write=key!='read_only')
        y=tuple((p or {}).get(j,x) for j,x in enumerate(live))
        loss=sum(a!=b for a,b in zip(y,t))
        out[key]=dict(cert=p!=None,loss=loss,edits=len(p or {}),q=calls,worlds=n)
    return dict(i=i,mode=mode,done=done,delay=delay,root=root,old=old,live=live,target=t,Q=Q,Y=Y,out=out)
if __name__=='__main__':
 for mode in ['simple','tables','wrong_parent','pair','memory','shift']:
    for i in range(1010000,1010240):print(json.dumps(run(i,mode)))
