"""Unit admissions. q0 cached earlier with no completeness attestation across the gap."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'transfer26'))
from graph import project
from collections import Counter
methods='owner lookup map90 exact path frequency direct fused retry graph26 graphread plan27'.split()

def possible(cap,limit,events,used):
    bounds=[('zero',0,0,cap)]
    for t,ok in enumerate(events):
        bounds.append((t,t+1,ok,ok))
        bounds.append(('zero',t,0,limit-1) if ok else ('zero',t,limit,cap))
    if used is not None:
        bounds.append(('zero',len(events),used,used))
    d=project(bounds,['zero',0])
    if d is None: return []
    return list(range(-d[0,'zero'],d['zero',0]+1))

def choose(method,cap,limit,old,same_uid,events,used,probe):
    """Return authorized retry length, whether to stop at a denial, predicted final prefix."""
    a=sum(events)
    size=len(events)
    def fixed(k):return max(0,k-a),False,k
    if method=='owner':return fixed(a)
    if method=='lookup':return fixed(min(size,cap-old))
    if method=='retry':return size-a,True,None
    if method=='fused':return 0,False,None
    if method=='direct':
        n=used if used is not None else probe()
        return fixed(min(size,a+cap-n))
    if method=='exact':
        if not same_uid:return None
        if used is not None and old!=used-a:return None
        return fixed(min(size,cap-old))
    if method=='path':
        n=used if used is not None else limit if 0<a<size else None
        return fixed(min(size,a+cap-n)) if n is not None else None
    if method in ('map90','frequency'):
        # Independent tabulation using the same admission law. One vote per cached usage record.
        counts=Counter()
        for base in range(cap+1):
            if tuple(int(base+j<limit) for j in range(size))!=events:continue
            if used is not None and base+a!=used:continue
            counts[min(size,cap-base)]+=1+int(base==old and same_uid)
        if not counts:return None
        k,n=counts.most_common(1)[0]
        if method=='map90':
            return fixed(k) if n/sum(counts.values())>=.9 else None
        if len(counts)>1:k=min(size,a+cap-probe())
        return fixed(k)
    ks={min(size,cap-n) for n in possible(cap,limit,events,used)}
    if len(ks)==1:return fixed(next(iter(ks)))
    if not ks or method=='graph26':return None
    if method=='graphread':
        fresh={min(size,cap-n) for n in possible(cap,limit,events,probe())}
        return fixed(next(iter(fresh))) if len(fresh)==1 else None
    # Closed-loop plan. The admission response is evidence and execution in one step.
    return max(ks)-a,True,None
