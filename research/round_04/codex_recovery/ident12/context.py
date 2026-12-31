"""Decision-sufficient observations for arbitrary finite deterministic tables.
No lookup fallback across distinct argument tuples."""
from worlds import V,drd
from collections import Counter
import itertools
def match(root,old,live,Q,receipt,read,budget=2,cap=2,writable=True,side=None):
    a,b,c=old
    facts={(0,a,None):b,(1,a,b):c}
    calls=[]
    if receipt:facts[0,root,None]=live[0]
    if side is not None:
        for k,value in side:
            if k in facts and facts[k]!=value:return None,calls
            facts[k]=value
    def get(key):
        if key in facts:return facts[key]
        if key not in Q or len(calls)>=budget:return None
        q=Q.index(key);calls.append(q)
        facts[key]=read(q)
        return facts[key]
    if not any(j==1 and x==root for j,x,y in list(facts)+list(Q)):return None,calls
    if (0,root,None) not in facts and budget<2:return None,calls
    first=get((0,root,None))
    if first is None or (not writable and first!=live[0]):return None,calls
    if first!=live[0] and cap<1:return None,calls
    last=get((1,root,first))
    if last is None:return None,calls
    p={j:x for j,x in enumerate([first,last]) if x!=live[j]}
    return (p if len(p)<=cap else None),calls

def reference(root,old,live,Q,receipt,read,budget=2,cap=2,writable=True):
    # Sufficient quotient for b<=2: irrelevant archive labels independent of required entries.
    # Retain all second-stage labels at root, including those that may turn out irrelevant.
    a,b,c=old;B=Counter()
    for first in ([live[0]] if receipt else V):
        for row in itertools.product(V,repeat=len(V)):
            t=(first,row[first])
            ans=tuple(first if j==0 else row[y] for j,x,y in Q if x==root)
            B[t,ans]+=1
    ix=[q for q,(_,x,_) in enumerate(Q) if x==root]
    p,calls,_=drd(B,live,lambda j:read(ix[j]),budget,cap,writable)
    return p,[ix[j] for j in calls]
