import random,itertools,sys
def graph(r,share,skew,L=4,W=3):
    """tầng 0 = nguồn; nút: list cách dẫn xuất (tuple con, chi phí)"""
    c=lambda:r.choice([1,1,2,20]) if skew else r.choice([1,2]);N={};lay=[[]]
    for i in range(W+2):N[('s',0,i)]=dict(src=1,cost=c(),size=r.choice([1,2,3]));lay[0].append(('s',0,i))
    for l in range(1,L):
        lay.append([]);w=1 if l==L-1 else W
        for i in range(w):
            alt=[]
            for a in range(2 if r.random()<.7 else 1):
                pool=lay[l-1]+(lay[l-2] if l>1 and share else [])
                k=min(len(pool),r.choice([1,2,2]))
                if share:ch=tuple(r.sample(pool,k))
                else:
                    ch=[]
                    for _ in range(k):
                        x=('s',l,i,a,len(ch));N[x]=dict(src=1,cost=c(),size=r.choice([1,2,3]));ch.append(x)
                    if a==0 and i<len(lay[l-1]):ch.append(lay[l-1][i])
                    ch=tuple(ch)
                alt.append((ch,c()))
            v=('n',l,i);N[v]=dict(src=0,alt=alt,size=1);lay[l].append(v)
    return N,lay[-1][0]
def resolve(N,F):
    """chọn cách dẫn xuất hạng cao nhất còn sống; trả choice{v:idx|None}"""
    ch={}
    def f(v):
        if v in ch:return ch[v] is not None
        n=N[v]
        if n['src']:ch[v]=None if v in F else 0
        else:
            ch[v]=None
            for i,(k,_) in enumerate(n['alt']):
                if all([f(x) for x in k]):ch[v]=i;break
        return ch[v] is not None
    for v in N:f(v)
    return ch
def sig(N,ch,v,M):
    if v in M:return M[v]
    M[v]=None if ch[v] is None else (v,) if N[v]['src'] else (v,ch[v],tuple(sig(N,ch,x,M) for x in N[v]['alt'][ch[v]][0]))
    return M[v]
def need(N,ch,g,have):
    seen=set();t=0;st=[g]
    while st:
        v=st.pop()
        if v in seen or v in have:continue
        seen.add(v);n=N[v]
        if n['src']:t+=n['cost']
        else:
            k,c=n['alt'][ch[v]];t+=c;st+=k
    return t
def used(N,ch,g):
    S=set();st=[g]
    while st:
        v=st.pop()
        if v in S:continue
        S.add(v)
        if not N[v]['src']:st+=N[v]['alt'][ch[v]][0]
    return S
def inst(r,share,skew):
    while 1:
        N,g=graph(r,share,skew);c0=resolve(N,set())
        if c0[g] is None:continue
        U=used(N,c0,g);s0={};[sig(N,c0,v,s0) for v in N];sc=[]
        for s in sorted(v for v in U if N[v]['src']):
            c=resolve(N,{s})
            if c[g] is None:continue
            m={};val={v for v in N if sig(N,c,v,m) is not None and m[v]==s0[v]};sc.append((c,val))
        cand=set(U)
        for c,_ in sc:cand|=used(N,c,g)
        cand=sorted(v for v in cand if c0[v] is not None)
        if len(sc)>=2 and 6<=len(cand)<=15:return N,g,c0,U,sc,cand
def run(n,share,skew,frac,seed=0):
    r=random.Random(f'{seed}{share}{skew}{frac}');G={k:[] for k in('TOP2','COST','GREEDY','RAND')};full=[]
    for _ in range(n):
        N,g,c0,U,sc,cand=inst(r,share,skew);sz=lambda S:sum(N[v]['size'] for v in S);B=max(1,int(frac*sz(cand)));C=lambda S:sum(need(N,c,g,S&val) for c,val in sc)/len(sc)
        best=C(set())
        for k in range(1,len(cand)+1):
            for T in itertools.combinations(cand,k):
                if sz(T)<=B:best=min(best,C(set(T)))
        def fill(order):
            S=set()
            for v in order:
                if sz(S)+N[v]['size']<=B:S.add(v)
            return S
        # TOP2: duyệt từ đáp án xuống, mỗi khoá lấy con của hai cách đầu
        o=[];q=[g]
        while q:
            v=q.pop(0)
            if v in o:continue
            o.append(v)
            if not N[v]['src']:
                for k,_ in N[v]['alt'][:2]:q+=k
        G['TOP2'].append((C(fill([v for v in o if v in cand])),best))
        own=lambda v:need(N,c0,v,set()) if c0[v] is not None else 0
        G['COST'].append((C(fill(sorted(cand,key=lambda v:-own(v)/N[v]['size']))),best))
        S=set()
        while 1:
            b=C(S);x=[((b-C(S|{v}))/N[v]['size'],v) for v in cand if v not in S and sz(S)+N[v]['size']<=B];x=[z for z in x if z[0]>1e-9]
            if not x:break
            S.add(max(x)[1])
        G['GREEDY'].append((C(S),best));z=cand[:];r.shuffle(z);G['RAND'].append((C(fill(z)),best));full.append(C(set()))
    print(f'chia sẻ={share} lệch={skew} ngân sách={frac:.0%} | OPT {sum(b for _,b in G["RAND"])/n:.1f}, không giữ gì {sum(full)/n:.1f}',end=' ')
    q=random.Random(1)
    for k,L in G.items():
        f=lambda I:100*(sum(L[i][0] for i in I)/max(1e-9,sum(L[i][1] for i in I))-1);b=sorted(f(q.choices(range(n),k=n)) for _ in range(500));print(f'| {k} +{f(range(n)):.0f}% [{b[12]:.0f};{b[487]:.0f}]',end=' ')
        assert all(a>=b-1e-9 for a,b in L)
    print()
if __name__=='__main__':
    for sh in(1,0):
        for sk in(1,0):
            for fr in(.25,.5):run(int(sys.argv[1]),sh,sk,fr)
