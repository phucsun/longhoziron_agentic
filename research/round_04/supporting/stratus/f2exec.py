"""F2 = chương trình P (ngưỡng tự do) + tối đa MỘT ngoại lệ có điều kiện cho mỗi bên ghi.
Ngoại lệ: nếu phi(x) >= c (hoặc <=) thì đơn vị này ghi theo mẫu A thay cho P. phi, c, A đều chưa biết và được giữ thành tập.
phi: trường số nối được từ khoá của đơn vị, input, số P định ghi; và hiệu a-b, 2a-b. A: mỗi ô là hằng, chuỗi input, a+k, hoặc ka*a+kb*b.
Đơn vị: sự kiện có input -> cả sự kiện; sự kiện không input -> từng dòng được duyệt."""
exec(SETEXEC)
def rows(s,seeds):
    out={};Q=[(k,0) for k in seeds]
    while Q:
        k,d=Q.pop()
        for t,R in s.items():
            if k in R and t not in('ord','po') and t not in out:
                out[t]=R[k]
                if d<2:Q+=[(v,d+1) for v in R[k].values() if isinstance(v,str)]
    return out
def units(s,e,W,tab):
    """[(khoá, atoms, chuỗi, ghi của P thuộc đơn vị)]"""
    I=e['input'];U=[]
    if I:U=[(None,[v for v in I.values() if isinstance(v,str)],W)]
    else:
        for t in tab:
            for k in s[t]:U.append((k,[k],[w for w in W if w[1]==k or str(w[1]).endswith('-'+k)]))
    O=[]
    for k,seeds,w in U:
        A={'in.'+a:v for a,v in I.items() if isinstance(v,int)};S={'in.'+a:v for a,v in I.items() if isinstance(v,str)}
        if k:S['key']=k
        for t,r in rows(s,seeds).items():
            for f,v in r.items():
                if isinstance(v,(int,float)):A[t+'.'+f]=v
        for q in w:
            if isinstance(q[3],(int,float)):A['P.'+q[2]]=q[3]
        O.append((k,A,S,w))
    return O
def pat(q,e,k):
    r=str(q[1]);r=r.replace(k,'<K>') if k else r;
    for a,v in e['input'].items():
        if v==q[1]:r='<'+a+'>'
    return (q[0],r.replace(str(e['id']),'<E>') if not r.startswith('<') else r,q[2])
def unpat(p,e,k):
    r=p[1]
    for a,v in e['input'].items():r=r.replace('<'+a+'>',str(v))
    return [p[0],r.replace('<K>',k or '').replace('<E>',str(e['id'])),p[2]]
def feats(A):
    F=dict(A);B=[a for a in A if not a.startswith('P.')]
    for a in B:
        for b in B:
            if a<b:F[a+'-'+b]=A[a]-A[b]
            if a!=b:F['2'+a+'-'+b]=2*A[a]-A[b]
    return F
def forms(v,A,S):
    L={('k',json.dumps(v))}|{('s',a) for a,x in S.items() if x==v}
    if isinstance(v,(int,float)):
        L|={('a',a,v-x) for a,x in A.items()};B=[a for a in A if not a.startswith('P.')]
        L|={('l',1,a,1,b) for a in B for b in B if a<b and A[a]+A[b]==v}|{('l',2,a,-1,b) for a in B for b in B if a!=b and 2*A[a]-A[b]==v}|{('l',1,a,-1,b) for a in B for b in B if a!=b and A[a]-A[b]==v}
        L|={('l',2,a,0,a) for a in B if 2*A[a]==v}
    return L
def ev(x,A,S):
    if x[0]=='k':return json.loads(x[1])
    if x[0]=='s':return S.get(x[1])
    if x[0]=='a':return A[x[1]]+x[2] if x[1] in A else None
    return x[1]*A[x[2]]+x[3]*A[x[4]] if x[2] in A and x[4] in A else None
same=lambda a,b:json.dumps(a)==json.dumps(b)
def shp(e,k,w):return json.dumps(sorted(pat(q,e,k) for q in w))   # nhánh kết quả của P mà ngoại lệ thay thế
def gsplit(g,F):
    """tách tập điều kiện theo việc có bắn tại điểm này không -> (tập bắn, tập không bắn). Khoá (phi,chiều): khoảng (lo,hi) của ngưỡng, bắn khi giá trị>=ngưỡng"""
    y={};n={}
    for (f,d),(lo,hi) in g.items():
        if f not in F:n[f,d]=(lo,hi);continue
        x=d*F[f]
        if x>lo:y[f,d]=(lo,min(hi,x))
        if x<hi:n[f,d]=(max(lo,x),hi)
    return y,n
def learn2(G,ns,logs,cap):
    box={};bad=0
    for s0,E in logs:box,b=learn(G,ns,s0,E,box,cap);bad+=b
    X={}                                       # bên ghi -> dict(tab, g=tập điều kiện, c={ô:tập biểu thức})
    if not bad:return box,X,0
    # lượt 1: thu các đơn vị mà không ngưỡng nào giải thích được; lượt 2: học lại toàn bộ khi biết mẫu nội dung
    tab={}
    for s0,E in logs:
        for e in E:
            if e['writer'] not in('user','agent') and not e['input']:tab[e['writer']]=['item']
    for lap in(1,2):
        box={};lab={}
        for s0,E in logs:
            s=copy.deepcopy(s0)
            for e in E:
                w=e['writer']
                if w in('user','agent'):put(s,e['writes']);continue
                T=eff(e['writes']);C=[]
                for _,W,b in outs(G,ns,e,s,box,cap):
                    if W is None:continue
                    mis=[];U=units(s,e,W,tab.get(w));TU=units(s,e,e['writes'],tab.get(w))
                    for u,t in zip(U,TU):mis.append(eff(u[3])!=eff(t[3]))
                    if sum(len(t[3]) for t in TU)!=len(e['writes']):return box,X,1
                    C.append((sum(mis),mis,U,TU,b))
                m=min(c[0] for c in C);good=[c for c in C if c[0]==m]
                box=hull([c[4] for c in good])
                for i in range(len(good[0][1])):
                    z={c[1][i] for c in good};u,t=good[0][2][i],good[0][3][i]
                    if z=={True}:lab.setdefault(w,[]).append((1,e,u,t))
                    elif z=={False}:lab.setdefault(w,[]).append((0,e,u,t))
                put(s,e['writes'])
        X={}
        for w,L in lab.items():
            pos=[l for l in L if l[0]]
            if not pos:continue
            c=None
            for _,e,u,t in pos:
                d={pat(q,e,u[0]):forms(q[3],u[1],u[2]) for q in t[3]}
                if c is None:c=d
                elif set(c)!=set(d):return box,X,1
                else:c={k:c[k]&d[k] for k in c}
            if any(not v for v in c.values()):return box,X,1
            g=None;SH=sorted({shp(e,u[0],u[3]) for _,e,u,t in pos})
            for y,e,u,t in L:
                if shp(e,u[0],u[3]) not in SH:continue
                F=feats(u[1])
                if not y:   # nhãn 0 chỉ chắc khi mẫu ngoại lệ không thể cho đúng cùng kết quả
                    d={pat(q,e,u[0]):q[3] for q in t[3]}
                    if set(d)==set(c) and all(any(same(ev(x,u[1],u[2]),d[k]) for x in c[k]) for k in c):continue
                if g is None:g={(f,h):(-INF,INF) for f in feats(pos[0][2][1]) for h in(1,-1)}
                a,b=gsplit(g,F);g=a if y else b
            if not g:return box,X,1
            X[w]=dict(g=g,c=c,n=len(pos),sh=SH)
    return box,dict(X=X,tab=tab),0
def apply(e,s,W,x,tab,cap):
    """một nhánh ngưỡng của P -> mọi (ghi, tập điều kiện, tập nội dung)"""
    st=[([],x['g'],x['c'])]
    for k,A,S,w in units(s,e,W,tab):
        F=feats(A);N=[]
        if shp(e,k,w) not in x['sh']:st=[(o+w,g,c) for o,g,c in st];continue
        for out,g,c in st:
            y,n=gsplit(g,F)
            if n:N.append((out+w,n,c))
            if y:
                opt=[([],{})]
                for p,V in c.items():
                    by={}
                    for f in V:by.setdefault(json.dumps(ev(f,A,S)),set()).add(f)
                    opt=[(o+[unpat(p,e,k)+[json.loads(v)]],{**cc,p:fs}) for o,cc in opt for v,fs in by.items()]
                    if len(opt)>cap:raise Over
                N+=[(out+o,y,cc) for o,cc in opt]
        # gộp theo ghi
        D={}
        for o,g,c in N:D.setdefault(json.dumps(o),[]).append((o,g,c))
        st=[(L[0][0],{f:(min(l[1][f][0] for l in L if f in l[1]),max(l[1][f][1] for l in L if f in l[1])) for f in set().union(*[l[1] for l in L])},{p:set().union(*[l[2][p] for l in L]) for p in L[0][2]}) for L in D.values()]
        if len(st)>cap:raise Over
    return st
def query2(G,ns,s0,E,skip,box,Z,cap,width):
    X,tab=Z.get('X',{}),Z.get('tab',{});F=[(copy.deepcopy(s0),box,X)]
    for e in E:
        if e['id'] in skip:continue
        w=e['writer'];N={}
        for s,b,x in F:
            if w in('user','agent'):i=e['input'];R=[([[i['table'],i['id'],i['field'],i['value']]],b,x)]
            else:
                R=[];seen={}
                for k,W,bb in outs(G,ns,e,s,b,cap):
                    if W is None:raise Over
                    seen.setdefault(k,[W,[]])[1].append(bb)
                for W,bs in seen.values():
                    if w in x:R+=[(o,hull(bs),{**x,w:dict(g=g,c=c,sh=x[w]['sh'])}) for o,g,c in apply(e,s,W,x[w],tab.get(w),cap)]
                    else:R.append((W,hull(bs),x))
            for W,bb,xx in R:
                t={a:{i:dict(r) for i,r in y.items()} for a,y in s.items()};put(t,W);kk=json.dumps(t,sort_keys=True)
                if kk in N:
                    o=N[kk];m={}
                    for q in xx:
                        L=[o[2][q],xx[q]];m[q]=dict(sh=xx[q]['sh'],g={f:(min(l['g'][f][0] for l in L if f in l['g']),max(l['g'][f][1] for l in L if f in l['g'])) for f in set(L[0]['g'])|set(L[1]['g'])},c={p:L[0]['c'][p]|L[1]['c'][p] for p in L[0]['c']})
                    N[kk]=(t,hull([o[1],bb]),m)
                else:N[kk]=(t,bb,xx)
        if len(N)>width:raise Over
        F=list(N.values())
    return [f[0] for f in F]
def occam(Z,box,ops):
    """đối chứng một nghiệm cho F2: điều kiện đơn giản nhất còn sống, ngưỡng giữa khoảng, nội dung đơn giản nhất"""
    X={}
    for w,x in Z.get('X',{}).items():
        f=min(x['g'],key=lambda q:(len(q[0].replace('2','').split('-')),q[0].startswith('2'),not q[0].startswith('P.'),q));lo,hi=x['g'][f];t=(lo+hi)/2 if lo>-INF and hi<INF else (hi if hi<INF else lo+.5)
        X[w]=dict(sh=x['sh'],g={f:(t-1e-7,t)},c={p:{min(v,key=lambda z:({'k':0,'s':0,'a':1,'l':2}[z[0]],str(z)))} for p,v in x['c'].items()})
    return dict(X=X,tab=Z.get('tab',{}))
C_=lambda s:json.dumps(s,sort_keys=True)
def factual(G,ns,s0,E,box,Z,cap):
    """một nghiệm cụ thể có tái tạo đúng mọi ghi của nhật ký không"""
    s=copy.deepcopy(s0);X,tab=Z.get('X',{}),Z.get('tab',{})
    for e in E:
        w=e['writer']
        if w not in('user','agent'):
            W=outs(G,ns,e,s,box,1)[0][1]
            if W is not None and w in X:W=apply(e,s,W,X[w],tab.get(w),cap)[0][0]
            if W is None or eff(W)!=eff(e['writes']):return 0
        put(s,e['writes'])
    return 1
def unseen(G,ns,logs,s0,E,skip,box,Z,tab0,cap):
    """truy vấn có đi qua đơn vị nào nằm NGOÀI miền mọi đặc trưng đã thấy (cùng bên ghi, cùng nhánh kết quả) không: chỗ một ngoại lệ chưa từng thấy có thể bắn"""
    H={};X,tab=Z.get('X',{}),{**tab0,**Z.get('tab',{})}
    def walk(a,L,sk,test):
        s=copy.deepcopy(a)
        for e in L:
            if e['id'] in sk:continue
            w=e['writer']
            if w in('user','agent'):i=e['input'];put(s,[[i['table'],i['id'],i['field'],i['value']]]);continue
            W=outs(G,ns,e,s,box,1)[0][1]
            for k,A,S,q in units(s,e,W,tab.get(w)):
                h=H.setdefault((w,shp(e,k,q)),{})
                for f,v in feats(A).items():
                    if test:
                        if f not in h or not h[f][0]<=v<=h[f][1]:return 1
                    else:h[f]=(min(h[f][0],v),max(h[f][1],v)) if f in h else (v,v)
            put(s,apply(e,s,W,X[w],tab.get(w),cap)[0][0] if w in X else W)
        return 0
    for a,L in logs:walk(a,L,(),0)
    return walk(s0,E,skip,1)
def main2():
    import time
    for j in json.load(sys.stdin):
        r=dict(n=None);T=C_(j['rt']);t0=time.time();r['nho']=None
        try:
            G,ns=build(j['code']);box,Z,ref=learn2(G,ns,j['hist']+[[j['s0'],j['E']]],3000);r['bac']=ref
            if not ref:
                r['ngoai']={w:[len(x['g']),x.get('n')] for w,x in Z.get('X',{}).items()} if Z else {}
                Z=Z or {}
                try:
                    PB,PZ=point(box,j['ops'],'gan'),occam(Z,box,j['ops']);r['nc']=int(all(factual(G,ns,a,L,PB,PZ,j['cap']) for a,L in j['hist']+[[j['s0'],j['E']]]))
                    q=query2(G,ns,j['s0'],j['E'],set(j['skip']),PB,PZ,j['cap'],2);r['mot']=int(len(q)==1 and C_(q[0])==T)
                except Over:r['mot']=0
                r['ngoaimien']=unseen(G,ns,j['hist']+[[j['s0'],j['E']]],j['s0'],j['E'],set(j['skip']),PB,PZ,{'repricer':['item'],'reorder':['item']},j['cap'])
                Q=query2(G,ns,j['s0'],j['E'],set(j['skip']),box,Z,j['cap'],j['width']);S={C_(s) for s in Q};r['n']=len(S);r['chua']=int(T in S);r['ok']=int(S=={T})
                cells=[{(t,i,f):v for t in s for i in s[t] for f,v in s[t][i].items()} for s in Q];K=set().union(*cells);TT={(t,i,f):v for t in j['rt'] for i in j['rt'][t] for f,v in j['rt'][t][i].items()}
                ce=[k for k in K if all(c.get(k,'∅')==cells[0].get(k,'∅') for c in cells)];r['K']=len(K);r['cert']=len(ce);r['cells']=[[*k,cells[0].get(k,'∅')] for k in ce] if len(S)>1 else None;r['csai']=sum(cells[0].get(k,'∅')!=TT.get(k,'∅') for k in ce)
        except Over:r['n']=-1
        r['ms']=round(1000*(time.time()-t0));print(json.dumps(r),flush=True)
main2()
