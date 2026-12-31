"""Exact finite relational variable elimination for robust (all can stall) targets."""
from itertools import product
import random
def table(scope,rows):
    assert len(scope)==len(set(scope))
    return tuple(scope),set(rows)
def join(A,B):
    s,a=A;t,b=B
    ix=[i for i,k in enumerate(t) if k in s]
    jx=[s.index(t[i]) for i in ix]
    add=[i for i,k in enumerate(t) if k not in s]
    d={}
    for v in b:d.setdefault(tuple(v[i] for i in ix),[]).append(tuple(v[i] for i in add))
    return table(s+tuple(t[i] for i in add),(v+w for v in a for w in d.get(tuple(v[i] for i in jx),())))
def marginal(factors,key):
    F=list(factors);V=set().union(*(s for s,_ in F))
    V.remove(key);peak=max(len(a) for _,a in F)
    while V:
        x=min(V,key=lambda x:(len(set().union(*(s for s,_ in F if x in s))),x))
        V.remove(x)
        B=sorted([f for f in F if x in f[0]],key=lambda f:len(f[1]))
        F=[f for f in F if x not in f[0]]
        s,a=B[0]
        for f in B[1:]:
            s,a=join((s,a),f);peak=max(peak,len(a))
        j=s.index(x)
        F.append(table(s[:j]+s[j+1:],(v[:j]+v[j+1:] for v in a)))
    R=((),{()})
    for f in F:R=join(R,f)
    return {v[0] for v in R[1]},peak
def binary(inputs,out,fn):
    return table((*inputs,out),[(*x,fn(*x)) for x in product((0,1),repeat=len(inputs))])
def common(F,live):
    patch={}
    for k,b in live.items():
        vals,_=marginal(F,k)
        if len(vals)!=1:return None
        if b not in vals:patch[k]=next(iter(vals))
    return patch
if __name__=='__main__':
    g=random.Random(1123);tests=0
    for t in range(120):
        # Same parameters reused in multiple equations and factual observations.
        F=[];vars=['h0','h1','h2','h3'];net=[]
        for j in range(6):
            a,b=g.sample(vars,2);k='v'+str(j);mask=g.randrange(16)
            F.append(binary((a,b),k,lambda x,y:(mask>>(2*x+y))&1))
            vars.append(k);net.append((a,b,k,mask))
        F.append(table(('h0','h1'),[(0,1),(1,0)]))
        F.append(table(('v3',),[(t%2,)]))
        D=[]
        for h in product((0,1),repeat=4):
            r=dict(zip(vars,h))
            for a,b,k,z in net:r[k]=(z>>(r[a]*2+r[b]))&1
            if r['h0']!=r['h1'] and r['v3']==t%2:D.append(r)
        for v in vars[4:]:
            assert marginal(F,v)[0]=={r[v] for r in D}
            tests+=1
    print('brute marginal checks',tests)
    F=[table(('y0',),[(0,)])]
    for j in range(36):
        bit='h'+str(j);a='a'+str(j);b='b'+str(j);c='c'+str(j)
        F.extend([binary((bit,),a,lambda x:x),binary((bit,),b,lambda x:x),
                  binary((a,b),c,lambda x,y:x^y),binary(('y'+str(j),c),'y'+str(j+1),lambda x,y:x^y)])
    vals,peak=marginal(F,'y36')
    assert common(F,{'y36':1})=={'y36':0}
    print('worlds',2**36,'peak rows',peak,'output',vals)
