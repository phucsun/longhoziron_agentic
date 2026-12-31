from base import *
from math import log2
def units(s,e):
 a=e['input']
 for i in ([a['item']] if 'item' in a else s['item']):
    b=s['item'][i];c=s['cat'][b['cat']]
    p,q,v,r,m,d=b['price'],a.get('qty',0),b['stock'],c['reorder_point'],c['margin'],b['cost']
    yield i,(b['active'],q,v,r,m,d,p,v-r,v-q,p*q,d*(100+m)//100)
def target(k,i,x,y):
 if k=='shop':
    a={f:v for t,r,f,v in y}
    return (a['status'],a.get('stock',x[2])-x[2],'stock' in a),a['total']
 if k=='repricer':return (),next((v for t,r,f,v in y if r==i),x[6])
 qty=next((v-x[2] for t,r,f,v in y if t=='item' and r==i),None)
 return (qty is not None,),qty or 0
def terms(x):
 # generic integer bases and first differences
 return (0,*x,*(2*x[j]-x[2] for j in range(7)))
def candidates(x,a,b,mode):
 if mode==10:return [(a,0,100,b)]
 if len(a)==3 and a[2] and a[1]==-x[1]:a=(a[0],None,True)
 z=[]
 for j,v in enumerate(terms(x)):
    z.append((a,j,100,b-v))
    if v>0 and b>0:
        for l in range((100*b+v-1)//v,min(151,(100*b+99+v)//v)):
            if v*l//100==b:z.append((a,j,l,0))
 return set(z)
def cost(h):
 a,j,l,d=h
 return (int(d!=0)*2+int(l!=100),int(j>11),abs(d),abs(l-100),j,str(a))
def fit(data,mode,side):
 # minimum-description greedy cover then exact partition
 cover=collections.defaultdict(set)
 for x,(a,b) in data.items():
    for h in candidates(x,a,b,mode):cover[h].add(x)
 if mode>=12:
    # Multi-label partition. Never commit an ambiguous observation to a
    # single program before learning a region with a common witness.
    X=sorted(data)
    masks={}
    for j,x in enumerate(X):
        for h in candidates(x,*data[x],mode):
            masks[h]=masks.get(h,0)|(1<<j)
    tests=[]
    for j in range(11):
        m=0;last=None
        for i in sorted(range(len(X)),key=lambda i:X[i][j]):
            v=X[i][j]
            if m and last!=v:tests.append((m,j,v,last+1))
            m|=1<<i;last=v
    def split(U,H):
        ok=[h for h in H if U&masks[h]==U]
        if ok:return min(ok,key=cost)
        # prefer cuts separating two large compatible subsets
        H=sorted(H,key=lambda h:(-(masks[h]&U).bit_count(),cost(h)))
        sets=list(dict.fromkeys(masks[h]&U for h in H))
        def hit(V):
            best=0
            for m in sets:
                if m.bit_count()<=best:break
                best=max(best,(V&m).bit_count())
                if best==V.bit_count():break
            return best
        seen=set();best=None
        for m,j,b,a in tests:
            L=m&U;R=U^L
            if not L or not R or L in seen:continue
            seen.add(L)
            key=(-(hit(L)+hit(R)),abs(L.bit_count()-R.bit_count()),j)
            if best is None or key<best[0]:best=key,j,L,R
        _,j,L,R=best
        low=max(x[j] for i,x in enumerate(X) if (L>>i)&1)
        high=min(x[j] for i,x in enumerate(X) if (R>>i)&1)
        def sub(V):return split(V,[h for h in H if masks[h]&V])
        return [j,low+1 if side else high,sub(L),sub(R)]
    return split((1<<len(X))-1,list(masks))
 lab={};left=set(data)
 while left:
    h=min(cover,key=lambda h:(-len(cover[h]&left),cost(h)))
    for x in cover[h]&left:lab[x]=h
    left-=cover[h]
 def tree(X):
    R=C(lab[x] for x in X)
    if len(R)==1:return next(iter(R))
    best=None
    for j in range(7 if mode==10 else 11):
        A=sorted(X,key=lambda x:x[j]);L=C();T=R.copy();u=0;v=sum(n*n for n in T.values())
        for n,x in enumerate(A[:-1],1):
            l=lab[x];u+=2*L[l]+1;v-=2*T[l]-1;L[l]+=1;T[l]-=1
            if x[j]==A[n][j]:continue
            key=(-(u/n+v/(len(A)-n)),j,n)
            if best is None or key<best[0]:best=(key,A)
    (_,j,n),A=best
    return [j,A[n-1][j]+1 if side else A[n][j],tree(A[:n]),tree(A[n:])]
 return tree(sorted(data))
def pred(t,x):
 while isinstance(t,list):
    j,b,L,R=t;t=L if x[j]<b else R
 a,j,l,d=t
 return a,terms(x)[j]*l//100+d
def emit(k,i,x,e,a,b):
 if k=='repricer':return [('item',i,'price',b)] if b!=x[6] else []
 if k=='shop':
    o=e['input']['order'];status,delta,on=a
    return [('ord',o,f,v) for f,v in zip(('item','qty','status','total'),(i,x[1],status,b))]+([('item',i,'stock',x[2]+(-x[1] if delta is None else delta))] if on else [])
 p='P%s-%s'%(e['id'],i)
 return [('po',p,'item',i),('po',p,'qty',b),('item',i,'stock',x[2]+b)] if a[0] else []
def train(logs,mode=11,side=0):
 D={k:{} for k in names}
 for w in logs:
    for s,e,y in obs(w):
        k=e['writer']
        for i,x in units(s,e):
            z=target(k,i,x,y)
            assert D[k].setdefault(x,z)==z
 def wrap(t):
    def f(s,e):
        return [w for i,x in units(s,e) for w in emit(e['writer'],i,x,e,*pred(t,x))]
    return f
 return {k:wrap(fit(d,mode,side)) if d else lambda s,e:[] for k,d in D.items()}
