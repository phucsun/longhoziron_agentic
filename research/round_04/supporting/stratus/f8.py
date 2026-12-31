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
        par={}
        def fd(x):
            par.setdefault(x,x)
            while par[x]!=x:par[x]=par[par[x]];x=par[x]
            return x
        for e in E:
            if e['writer'] in('user','agent'):continue
            for k,_,_,_ in units(j['s0'],e,[],tab.get(e['writer'])):
                F=[tuple(unpat(p,e,k)) for p in foot[e['writer']]]
                for z in F[1:]:par[fd(z)]=fd(F[0])
        n0=ag[0][0];T=[x for x in range(n0,N) if x==n0 or x>ag[-1][0] and E[x-1]['writer']!='user']+[N];r['T']=T;r['ms']={}
        for m in j.get('modes',('f5b','mien','mot')):
            t0=time.time();o=[]
            for t in T:
                LOG.clear()
                try:C=[fl(q) for q in states([(a,max(n,t) if t>n0 else n) for n,a in ag],m)]
                except Over:o.append(None);continue
                K=set().union(*C)|set(kc);NC=[k for k in K if C[0].get(k,'∅')==TOP or any(not same(c.get(k,'∅'),C[0].get(k,'∅')) for c in C)];nc=set(NC)
                L=None
                if m=='f5b':
                    L=[]
                    for ei,k,w,ly,ct in LOG:
                        e=next(e for e in E if e['id']==ei);cs={fd(tuple(unpat(p,e,k))) for p in foot[w]};L.append([ei,w,ly,ct,[list(c) for c in cs]])
                o.append([[[*k,C[0].get(k,'∅')] for k in K if k not in nc and not same(C[0].get(k,'∅'),kc.get(k,'∅'))],[list(k) for k in NC],L])
            r[m]=o;r['ms'][m]=round(1000*(time.time()-t0))
        r['comp']=[[list(k),list(fd(k))] for k in list(par)];r['foot']={w:[list(p) for p in f] for w,f in foot.items()}
        print(json.dumps(r),flush=True)
main7()
