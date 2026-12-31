"""Máy suy luận trên không gian GHÉP. Chạy trong sandbox, đọc JSON từ stdin.
Mỗi bên ghi w: SPACE[w] = {lỗ: [giá trị]}, w_units(state,event) -> [x], w_rule(x,h) -> [[bảng,id,trường,giá trị]].
Hộp = {lỗ: tập con giá trị}. So sánh có lỗ thì tách hộp; phép tính có lỗ giữ dạng ký hiệu; nên tập nghiệm là CHÍNH XÁC trên không gian đã khai."""
import json,sys,copy,operator,time
class Tran(Exception):pass
class Ctx:
    def __init__(s,dom,pre):s.dom=dict(dom);s.pre=pre;s.i=0;s.new=[]
    def fork(s,opts):
        """opts: danh sách (nhãn, {lỗ: tập con})"""
        if len(opts)==1:return opts[0][0]
        if s.i<len(s.pre):j=s.pre[s.i]
        else:
            j=0;s.new.append((s.i,len(opts)));s.pre=s.pre+[0]
        s.i+=1;l,r=opts[j];s.dom.update(r);return l
class Sym:
    __slots__=('c','n','m')
    def __init__(s,c,n,m):s.c,s.n,s.m=c,n,m
    def val(s):
        """tách theo giá trị kết quả"""
        g={}
        for v in s.c.dom[s.n]:g.setdefault((type(s.m[v]).__name__,s.m[v]),[]).append(v)
        return s.c.fork([(k[1],{s.n:tuple(q)}) for k,q in g.items()])
    def op(s,f,o,r=0):
        if isinstance(o,Sym):
            if o.n==s.n:return Sym(s.c,s.n,{v:(f(o.m[v],s.m[v]) if r else f(s.m[v],o.m[v])) for v in s.c.dom[s.n]})
            if len(s.c.dom[o.n])<=len(s.c.dom[s.n]):o=o.val()
            else:
                a=s.val();return f(o,a) if r else f(a,o)
        return Sym(s.c,s.n,{v:(f(o,s.m[v]) if r else f(s.m[v],o)) for v in s.c.dom[s.n]})
    def __bool__(s):
        g={}
        for v in s.c.dom[s.n]:g.setdefault(bool(s.m[v]),[]).append(v)
        return s.c.fork([(k,{s.n:tuple(q)}) for k,q in g.items()])
    def __int__(s):return int(s.val())
    def __float__(s):return float(s.val())
    def __index__(s):return operator.index(s.val())
    def __hash__(s):return hash(s.val())
    def __str__(s):return str(s.val())
    def __iter__(s):return iter(s.val())
    def __getitem__(s,k):return s.val()[k]
    def __round__(s,n=None):return Sym(s.c,s.n,{v:round(s.m[v],n) if n is not None else round(s.m[v]) for v in s.c.dom[s.n]})
    def __neg__(s):return Sym(s.c,s.n,{v:-s.m[v] for v in s.c.dom[s.n]})
    def __abs__(s):return Sym(s.c,s.n,{v:abs(s.m[v]) for v in s.c.dom[s.n]})
for n in('add','sub','mul','floordiv','truediv','mod','pow'):
    f=getattr(operator,n);setattr(Sym,f'__{n}__',lambda s,o,f=f:s.op(f,o));setattr(Sym,f'__r{n}__',lambda s,o,f=f:s.op(f,o,1))
for n in('lt','le','gt','ge','eq','ne'):
    f=getattr(operator,n);setattr(Sym,f'__{n}__',lambda s,o,f=f:s.op(f,o))
class Holes:
    def __init__(s,c):object.__setattr__(s,'_c',c)
    def __getattr__(s,n):
        c=object.__getattribute__(s,'_c');d=c.dom[n];return d[0] if len(d)==1 else Sym(c,n,{v:v for v in d})
    __getitem__=__getattr__
def leaves(f,x,box,after,cap=20000):
    """mọi nhánh của f(x,h) với h trong hộp; after(out) có thể tách tiếp. trả (hộp con, kết quả)"""
    st=[[]];n=0
    while st:
        p=st.pop();c=Ctx(box,p);n+=1
        if n>cap:raise Tran
        try:r=after(f(copy.deepcopy(x),Holes(c)))
        finally:
            for i,k in c.new:
                for j in range(1,k):st.append((p+[0]*len(c.new))[:i]+[j])
        yield c.dom,r
def merge(B):
    """gộp hai hộp chỉ khác nhau ở một lỗ"""
    ch=1
    while ch and len(B)>1:
        ch=0
        for n in list(B[0]):
            g={}
            for b in B:g.setdefault(tuple((k,v) for k,v in b.items() if k!=n),[]).append(b)
            if len(g)<len(B):
                ch=1;R=[]
                for L in g.values():
                    if len(L)==1:R.append(L[0]);continue
                    u=set()
                    for b in L:u|=set(b[n])
                    z=dict(L[0]);z[n]=tuple(sorted(u,key=str));R.append(z)
                B=R
    return B
dg=lambda v:v.val() if isinstance(v,Sym) else v
cell=lambda q:(dg(q[0]),dg(q[1]),dg(q[2]))
gt=lambda v:json.dumps(v)
def put(s,W):
    for t,i,f,v in W:s.setdefault(t,{}).setdefault(i,{})[f]=v
def norm(W):return [[q[0],q[1],q[2],q[3]] for q in (W or [])]
def foot(rule,x,sp):
    """(tập ô mà luật có thể ghi, đã duyệt hết chưa)"""
    o=set()
    try:
        for i,(_,r) in enumerate(leaves(rule,x,sp,lambda W:[cell(q) for q in norm(W)],4000)):
            o|=set(r)
            if i>600:return o,0
    except Tran:return o,0
    return o,1
def quan_sat(g,w,logs,sp):
    O=[];thua=[];seen=set()
    for li,(s0,E) in enumerate(logs):
        s=copy.deepcopy(s0)
        for e in E:
            if e['writer']==w:
                X=g[w+'_units'](copy.deepcopy(s),dict(id=e['id'],writer=w,input=copy.deepcopy(e['input'])));L={cell(q):q[3] for q in e['writes']};co=set()
                FF=[foot(g[w+'_rule'],x,sp) for x in X];du=all(d for _,d in FF);nhom=[]
                if not du:nhom=[(list(X),None)]
                else:
                    for x,(F,_) in zip(X,FF):
                        tr=[q for q in nhom if q[1]&F];nhom=[q for q in nhom if not(q[1]&F)]+[(sum((q[0] for q in tr),[])+[x],set(F).union(*[q[1] for q in tr]))]
                for xs,F in nhom:
                    ex=dict(L) if F is None else {c:v for c,v in L.items() if c in F};co|=set(L) if F is None else F;x=xs[0] if len(xs)==1 else xs;k=json.dumps(x,sort_keys=True)
                    if (k,str(ex)) not in seen:seen.add((k,str(ex)));O.append((li,e['id'],x,ex))
                if len(L)!=len(e['writes']):thua.append([li,e['id'],w,'duplicate write in log'])
                if set(L)-co:thua.append([li,e['id'],w,'no rule can write',[list(c) for c in sorted(set(L)-co)][:4]])
            put(s,e['writes'])
    return O,thua
def bang(v,e):
    """ký hiệu v bằng e (đúng kiểu JSON)? tách hộp theo đáp án"""
    g={}
    for a in v.c.dom[v.n]:g.setdefault(gt(v.m[a])==gt(e),[]).append(a)
    return v.c.fork([(k,{v.n:tuple(q)}) for k,q in g.items()])
def nhieu_dv(rule):return lambda x,h:rule(x,h) if isinstance(x,dict) else [q for y in x for q in (rule(y,h) or [])]
def khop(rule,O,sp,cap=6000,gio=40,B0=None):
    """trả (hộp khớp mọi quan sát, chỉ số quan sát làm rỗng)"""
    B=B0 or [sp];t0=time.time();rule=nhieu_dv(rule)
    for n,(li,i,x,ex) in enumerate(O):
        N=[]
        def ck(W):
            W=norm(W);D={cell(q):q[3] for q in W}
            if len(D)!=len(W) or set(D)!=set(ex):return 0
            for c,v in D.items():
                if isinstance(v,Sym):v=bang(v,ex[c])
                elif gt(v)!=gt(ex[c]):return 0
                if v is False:return 0
            return 1
        for b in B:N+=[d for d,ok in leaves(rule,x,b,ck) if ok]
        if not N:return [],n,B
        B=merge(N)
        if len(B)>cap or time.time()-t0>gio:raise Tran
    return B,None,None
def vol(b,sp):
    p=1.0
    for n,d in b.items():p*=len(d)/len(sp[n])
    return p
def xung_dot(rule,O,sp,n):
    """tập quan sát nhỏ (tối thiểu theo phép bỏ dần) không có nghiệm"""
    S=O[:n+1];k=0;t0=time.time()
    while k<len(S) and len(S)>1 and time.time()-t0<25:
        c=max(1,(len(S)-k)//2)
        while c:
            T=S[:k]+S[k+c:]
            try:e=not khop(rule,T,sp,gio=6)[0]
            except Tran:e=0
            if T and e:S=T;break
            c//=2
        else:k+=1
    return S
def suy(g,logs):
    V={};info={}
    for w in('shop','repricer','reorder'):
        sp={k:tuple(dict.fromkeys(v)) for k,v in g['SPACE'][w].items()};info[w]=dict(lo=len(sp))
        try:
            O,th=quan_sat(g,w,logs,sp);O.sort(key=lambda o:-len(o[3]));B,n,cu=khop(g[w+'_rule'],O,sp) if not th else ([],None,None)
            info[w]|=dict(nq=len(O),hop=len(B),thua=th[:4]);V[w]=B
            if not B and not th:info[w]['xd']=[[o[0],o[1],o[2],[list(c)+[v] for c,v in o[3].items()]] for o in xung_dot(g[w+'_rule'],O,sp,n)]
        except Tran:V[w]=None;info[w]['tran']=1
        except Exception as ex:V[w]=None;info[w]['loi']=repr(ex)[:300]
    return V,info
def the_gioi(g,V,s0,E,skip,cap=400,gio=30):
    """mọi R_h(0), h trong tích các tập nghiệm; mỗi thế giới giữ phần tập nghiệm còn khớp với nhánh của nó"""
    SP={w:{k:tuple(dict.fromkeys(v)) for k,v in g['SPACE'][w].items()} for w in V};W=[(copy.deepcopy(s0),V)];memo={};t0=time.time()
    def con(W_):
        W_=norm(W_);return json.dumps([[q[0],q[1],q[2],q[3].val() if isinstance(q[3],Sym) else q[3]] for q in W_])
    for e in E:
        w=e['writer']
        if e['id'] in skip:continue
        N=[]
        for s,v in W:
            if w in('user','agent'):i=e['input'];put(s,[[i['table'],i['id'],i['field'],i['value']]]);N.append((s,v));continue
            X=g[w+'_units'](copy.deepcopy(s),dict(id=e['id'],writer=w,input=copy.deepcopy(e['input'])));cur=[([],v[w])]
            for x in X:
                nx=[]
                for ws,B in cur:
                    k=(w,json.dumps(x,sort_keys=True),id(B))
                    if k not in memo:
                        G={}
                        for b in B:
                            for d,o in leaves(g[w+'_rule'],x,b,con):G.setdefault(o,[]).append(d)
                        memo[k]=([(json.loads(o),B if len(G)==1 else merge(L)) for o,L in G.items()],B)
                    nx+=[(ws+o,B2) for o,B2 in memo[k][0]]
                cur=nx
                if len(cur)*len(W)>cap*4:raise Tran
            for j,(ws,B) in enumerate(cur):
                s2=s if j==len(cur)-1 else copy.deepcopy(s);put(s2,ws);N.append((s2,v if B is v[w] else {**v,w:B}))
        W=N
        if len(W)>cap or time.time()-t0>gio:raise Tran
    R={}
    for s,v in W:
        p=1.0
        for w,B in v.items():p*=sum(vol(b,SP[w]) for b in B)
        k=json.dumps(s,sort_keys=True);R[k]=R.get(k,0)+p
    z=sum(R.values());return [(json.loads(k),p/z) for k,p in sorted(R.items(),key=lambda q:-q[1])]
def chay(j):
    g={};exec(j['code'],g);logs=j['logs'];V,info=suy(g,logs);out=dict(info=info)
    if j.get('s0') is not None and all(V.values()):
        try:out['R']=the_gioi(g,V,j['s0'],j['E'],set(j['skip']))
        except Tran:out['tran']=1
        except Exception as ex:out['loi']=repr(ex)[:300]
    return out
def nhieu(j):
    """một thư viện, một lịch sử, nhiều vết hiện tại: tập nghiệm của lịch sử tính một lần (cùng kết quả, vì tập nghiệm là giao)"""
    g={};exec(j['code'],g);t0=time.time();V0,i0=suy(g,[j['hist']]);out=[]
    for s0,E,skip in j['vet']:
        V={};info={}
        for w in V0:
            info[w]=dict(i0[w]);info[w].pop('xd',None);V[w]=V0[w]
            if not V0[w]:continue
            sp={k:tuple(dict.fromkeys(v)) for k,v in g['SPACE'][w].items()}
            try:
                O,th=quan_sat(g,w,[[s0,E]],sp);B,n,_=khop(g[w+'_rule'],O,sp,B0=V0[w],gio=8) if not th else ([],None,None);V[w]=B;info[w]['hop']=len(B);info[w]['thua']=th[:4]
                if n is not None:info[w]['vuong']=[O[n][1],O[n][2],[list(c)+[v] for c,v in O[n][3].items()]]
            except Tran:V[w]=None;info[w]['tran']=1;info[w]['hop']=0
            except Exception as ex:V[w]=None;info[w]['loi']=repr(ex)[:300];info[w]['hop']=0
        o=dict(info=info)
        if all(V.values()):
            try:o['R']=the_gioi(g,V,s0,E,set(skip),gio=8)
            except Tran:o['tran']=1
            except Exception as ex:o['loi']=repr(ex)[:300]
        out.append(o)
    return dict(ra=out,giay=round(time.time()-t0,1))
if __name__=='__main__':print(json.dumps(chay(json.load(sys.stdin))))
