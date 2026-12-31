"""F6: chọn CAN THIỆP thay vì chọn ô. Mỗi ghi sai a của agent được bù tại thời điểm tau_a trong [t_a, bây giờ]. tau=t_a: như chưa từng ghi; tau=bây giờ: chỉ trả lại ô.
R(tau) là trạng thái thật sự đạt được của hệ thống. Tìm tau sớm nhất mà R(tau) được chứng nhận TRỌN (một trạng thái, không TOP)."""
exec(F4BSRC)
F4SRC=F4BSRC
exec(F5BSRC)
def val(s0,E,a,t):
    i=a['input'];v=s0[i['table']][i['id']][i['field']]
    for e in E[:t]:
        if e['writer']!='agent':
            for q in e['writes']:
                if q[0]==i['table'] and q[1]==i['id'] and q[2]==i['field']:v=q[3]
    return v
def world6(s0,E,tau):
    out=[];sk=set();ins=collections.defaultdict(list)
    for a,t in tau:
        p=next(n for n,e in enumerate(E) if e['id']==a)
        if t<=p:sk.add(a)
        else:i=E[p]['input'];ins[t].append(dict(id=f'C{a}',writer='user',input=dict(table=i['table'],id=i['id'],field=i['field'],value=val(s0,E,E[p],t)),writes=[]))
    for n,e in enumerate(E):out+=ins[n];out.append(e)
    return out+ins[len(E)],sk

STOP=False
def main7():
    import time
    fl=lambda s:{(t,i,f):v for t in s for i in s[t] for f,v in s[t][i].items()}
    def patch(cur,cert):
        s=copy.deepcopy(cur)
        for (t,i,f),v in cert.items():
            if v=='∅':
                if i in s[t]:s[t][i].pop(f,None)
                if i in s[t] and not s[t][i]:s[t].pop(i)
            else:s[t].setdefault(i,{})[f]=v
        return s
    for j in json.load(sys.stdin):
        r={};E=j['E'];tab,G,ns,logs,foot,O5=prep(j);PB0=point({},j['ops'],'gan');M={}
        for w in foot:
            try:M[w]=learn5(G,ns,w,logs,PB0,tab.get(w),3000)
            except Over:M[w]=dict(ok=False,box={},X=[],b0=False,n=-1)
        box,Z,rf=learn3(G,ns,logs,3000);O4=obs(j['s0'],E,tab);box=box or {}
        L=[(a,[e if e['writer'] not in rf else dict(e,writer='user') for e in EE]) for a,EE in logs];PB,PZ=point(box,j['ops'],'gan'),occam(Z,box,j['ops']);H=dom(G,ns,L,PB,Z,tab,j['cap'],rf) if '*' not in rf else {}
        ag=[(n,e['id']) for n,e in enumerate(E) if e['writer']=='agent'];N=len(E);kc=fl(j['cur'])
        def states(tau,m):
            EE,sk=world6(j['s0'],E,tau)
            if m in('khong','f5b'):return [query5(G,ns,j['s0'],EE,sk,M,tab,O5,foot,j['cap'],'khong' if m=='khong' else 'rong')[0]]
            g=m=='mot';return query4(G,ns,j['s0'],EE,sk,PB if g else box,PZ if g else Z,tab,rf,O4,H,foot,j['cap'],2 if g else j['width'],m)
        def whole(tau,m):
            try:Q=states(tau,m)
            except Over:return None
            if len({json.dumps(q,sort_keys=True) for q in Q})>1 or any(v==TOP for t in Q[0].values() for x in t.values() for v in x.values()):return None
            return Q[0]
        full=[(a,n) for n,a in ag]
        r['nay']=dict(tau=[[a,N,n] for n,a in ag],s=whole([(a,N) for _,a in ag],'mot'),nq=1,ms=0)
        for m in('f5b','mien'):
            try:
                C=[fl(q) for q in states(full,m)];K=set().union(*C)|set(kc);ce={k:C[0].get(k,'∅') for k in K if all(same(c.get(k,'∅'),C[0].get(k,'∅')) for c in C) and C[0].get(k,'∅')!=TOP}
            except Over:ce={};K=set(kc)
            ch={k:v for k,v in ce.items() if not same(v,kc.get(k,'∅'))};r[m+'-o']=dict(s=patch(j['cur'],ch))
            if m in('mien','f5b'):      # nhóm đồng ghi: mọi ô trong dấu chân của cùng một đơn vị. g1: trực tiếp; gt: bắc cầu
                NC=K-set(ce);GR=[{tuple(unpat(p,e,k)) for p in foot[e['writer']]} for e in E if e['writer'] not in('user','agent') for k,_,_,_ in units(j['s0'],e,[],tab.get(e['writer']))]
                bad=set(NC)
                for x in GR:
                    if x&NC:bad|=x
                r[m+'-g1']=dict(s=patch(j['cur'],{k:v for k,v in ch.items() if k not in bad}));n0=-1
                while len(bad)!=n0:
                    n0=len(bad)
                    for x in GR:
                        if x&bad:bad|=x
                r[m+'-gt']=dict(s=patch(j['cur'],{k:v for k,v in ch.items() if k not in bad}))
            if m in('mien','f5b','mot'):
                # thời điểm bù theo THÀNH PHẦN: thành phần = các ô nối nhau qua dấu chân ghi chung. Với mỗi thành phần lấy t sớm nhất mà mọi ô của nó được chứng nhận trong thế giới R(t)
                t2=time.time();par={}
                def fd(x):
                    par.setdefault(x,x)
                    while par[x]!=x:par[x]=par[par[x]];x=par[x]
                    return x
                for e in E:
                    if e['writer'] in('user','agent'):continue
                    for k,_,_,_ in units(j['s0'],e,[],tab.get(e['writer'])):
                        F=[tuple(unpat(p,e,k)) for p in foot[e['writer']]]
                        for z in F[1:]:par[fd(z)]=fd(F[0])
                left=None;ce2={};pick={};n0=ag[0][0]
                for t in [x for x in range(n0,N) if x<=ag[-1][0] or E[x-1]['writer']!='user']+[N]:
                    if n0<t<=ag[-1][0]:continue
                    try:C=[fl(q) for q in states([(a,max(n,t) if t>n0 else n) for n,a in ag],m)]
                    except Over:continue
                    K=set().union(*C)|set(kc);NC={k for k in K if C[0].get(k,'∅')==TOP or any(not same(c.get(k,'∅'),C[0].get(k,'∅')) for c in C)};B={fd(k) for k in NC};GG={fd(k) for k in K}|set(left or ())
                    if left is None:left=set(GG)
                    left|={g for g in GG if g not in pick}
                    for g in list(left):
                        if g not in B:pick[g]=t;left.discard(g);ce2.update({k:C[0].get(k,'∅') for k in K if fd(k)==g})
                    if not left:break
                r[m+'-c']=dict(s=patch(j['cur'],{k:v for k,v in ce2.items() if not same(v,kc.get(k,'∅'))}),pick=sorted(pick.values()),ct=[[list(k),pick[fd(k)]] for k in ce2],con=len(left),ms2=round(1000*(time.time()-t2)))
            t1=time.time();tau={a:N for _,a in ag};best=whole(list(tau.items()),m);nq=1
            for n,a in ag:
                for t in range(n,N):
                    if t>n and E[t-1]['writer']=='user':continue      # chỉ bù ngay trước một bên ghi tự động, hoặc cuối
                    q=whole(list({**tau,a:t}.items()),m);nq+=1
                    if q is not None:tau[a]=t;best=q;break
            r[m+'-t']=dict(tau=[[a,tau[a],n] for n,a in ag],s=best,nq=nq,ms=round(1000*(time.time()-t1)))
        print(json.dumps(r),flush=True)
main7()
