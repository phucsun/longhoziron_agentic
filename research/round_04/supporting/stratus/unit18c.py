"""So F5 và F2 với liệt kê vét cạn trên miền nhỏ, dùng đúng mã f2exec/f5exec. Lớp: ngưỡng tự do x (0/1 ngoại lệ trên mọi đặc trưng). Chỉ một bên ghi, một ô."""
import sys,exec18c as Z,random,json,collections
src=Z.SRC5.replace('\nmain5()\n','\n');exec(src)
import exec13b as B,exec11 as Y,inspect
RAW="def w(s,e):\n    i=e['input']\n    return [('o','A','y',int(i['x']>=2))]\n"
def mk():
    import exec13 as E
    return Y.inst(RAW)
code=mk()
try:G,ns=build(code)
except Exception as x:print('build',x);print(code[:600]);raise
ns['w']=ns.get('w');ops=B.ops(code);PB=point({},ops,'gan')
def ev_(i,x,z,y):return dict(id=i,writer='w',input=dict(x=x,z=z),writes=[['o','A','y',y]])
S0={'o':{'A':{'y':0}}}
def P(t,x):return int(x>=t)
def brute(H,q):
    T=[(dict(x=x,z=z),y) for x,z,y in H];ans=set();anw=set();free=False
    def U(x,z):
        A={'in.x':x,'in.z':z,'P.y':int(x>=2)};return A
    us=[(U(x,z),y) for x,z,y in H];qa=U(*q);qf=feats(qa);qa_=qa
    for t in range(-1,8):
        py=P(t,q[0])
        if all(P(t,x)==y for x,z,y in H):ans.add(py);anw.add(py)
        for f in qf:
            for d in(1,-1):
                vals=sorted({d*feats(a)[f] for a,_ in us}|{d*qf[f]})
                for c in vals:
                    fired=[i for i,(a,_) in enumerate(us) if d*feats(a)[f]>=c]
                    if any(P(t,H[i][0])!=H[i][2] for i in range(len(H)) if i not in fired):continue
                    hit=d*qf[f]>=c
                    if not fired:
                        if hit:free=True
                        else:ans.add(py)
                        continue
                    C=None
                    for i in fired:
                        g=forms(us[i][1],us[i][0],{});C=g if C is None else C&g
                    if not C:continue
                    for o in ({ev(v,qa_,{}) for v in C} if hit else {py}):ans.add(o);anw.add(o)
    return ans,anw,free
r=random.Random(1);R=collections.Counter();N=1500;r=random.Random(int(sys.argv[1]))
def f2(H,q):
    E=[ev_(i,x,z,y) for i,(x,z,y) in enumerate(H)]
    box,X,b=learn2(G,ns,[[S0,E]],400)
    if b:return None
    e=ev_(99,*q,0);Q=query2(G,ns,S0,[e],set(),box,X or {},400,60);return {s['o']['A']['y'] for s in Q}
def f5(H,q,mode):
    E=[ev_(i,x,z,y) for i,(x,z,y) in enumerate(H)];M={'w':learn5(G,ns,'w',[[S0,E]],PB,None,400)}
    if not M['w']['ok']:return None
    s,_=query5(G,ns,S0,[ev_(99,*q,0)],set(),M,{},{},{'w':{('o','A','y')}},400,mode);v=s['o']['A']['y'];return v
# phản ví dụ của Codex
H=[(1,1,0),(2,0,1)];print('Codex L87: F2',f2(H,(1,0)),'F5',f5(H,(1,0),'rong'),'vét cạn',brute(H,(1,0)))
for n in(3,6,12,24):
    R=collections.Counter()
    for _ in range(N//(4 if n<20 else 8)):
        t=r.randrange(1,6);k=r.choice(['khong','co']);f,d,c,v=r.choice('xz'),r.choice((1,-1)),r.randrange(1,6),r.choice([0,1,2])
        tr=lambda x,z:v if k=='co' and d*dict(x=x,z=z)[f]>=d*c else P(t,x)
        H=[];[H.append((x,z,tr(x,z))) for x,z in((r.randrange(7),r.randrange(7)) for _ in range(n))];q=(r.randrange(7),r.randrange(7))
        a,w,free=brute(H,q);T=tr(*q);R['n']+=1
        ex=len(w)==1;exf=ex and not free;R['vét cạn chứng nhận (có nhân chứng)']+=ex;R['  sai']+=ex and w!={T};R['vét cạn chứng nhận (cả chưa thấy)']+=exf;R['  sai (cả chưa thấy)']+=exf and a!={T}
        x=f2(H,q);R['F2 nhận']+=x is not None and len(x)==1;R['F2 sai']+=x is not None and len(x)==1 and x!={T};R['F2 loại mất luật thật']+=x is not None and T not in x
        for m,A in(('rong',exf),):
            y=f5(H,q,m);cert=y is not None and y!=TOP;R[f'F5 {m} nhận']+=cert;R[f'F5 {m} sai']+=cert and y!=T;R[f'F5 {m} nhận mà vét cạn bất đồng']+=cert and not A
    print(n,dict(R))
