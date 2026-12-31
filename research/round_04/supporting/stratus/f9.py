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

import random
def concretes(G,ns,w,M,logs,tab,cap,K,rng,QF=()):
    """các cơ chế CỤ THỂ (ngưỡng điểm + 0/1 ngoại lệ cụ thể), mỗi cái được kiểm chạy lại đúng mọi đơn vị thật"""
    EV,_=W5(G,ns,w,logs,M['PB'],tab,cap);out=[];seen=set();X=[x for x in M['X'] if x[5]>=max(1,x[4])]
    nomU=[(e,s,ids,tr,units(s,e,outs(G,ns,e,s,M['PB'],1)[0][1] or [],tab)) for e,s,ids,tr in EV]
    # nhân chứng có hệ thống: với mỗi đơn vị phản thực, mỗi bộ ghi khác nhau mà một ngoại lệ khả thi có thể cho -> một cơ chế cụ thể
    WT=[]
    OUTC={}
    for F,A,S,qe,qs,qk in QF:
        # nhân chứng phía ngưỡng: ngoại lệ KHÔNG bắn ở đây nhưng gánh các quan sát khác, làm hộp ngưỡng nới ra
        gp={};bxs=[(None,0,M['B0'])] if M['b0'] else []
        for x in X:
            f,d,lv,C,lo,m,D=x
            if f not in F:continue
            z=min(sum(v>d*F[f] for v in lv),m)
            if z>=max(lo,1):bxs.append((x,z,M['fit'](D(z))))
        for x,z,b_ in bxs:
            if b_ is None:continue
            kb=(json.dumps([qe['id'],qk])+str(id(qs)),str(sorted(b_.items(),key=str)))
            if kb not in OUTC:
                try:OUTC[kb]=[(json.dumps(sorted(map(str,u[3]))),bb) for _,W_,bb in outs(G,ns,qe,qs,b_,cap) if W_ is not None for u in units(qs,qe,W_,tab) if u[0]==qk]
                except Over:OUTC[kb]=[]
            for o,bb in OUTC[kb]:
                if len(gp.setdefault(o,[]))<4 and all(g[2] is not x for g in gp[o]):gp[o].append((x,z,x,bb))
        if len(gp)>1:
            for o,L_ in gp.items():
                for x,z,_x,bb in L_:WT.append((x,z,x and x[2][z-1],x and {p:rng.choice(sorted(x[3][z][p],key=str)) for p in x[3][z]},bb))
        got={}
        for x in X:
            f,d,lv,C,lo,m,D=x
            if f not in F:continue
            j=max(sum(v>=d*F[f] for v in lv),lo)
            if not 1<=j<=m:continue
            P_=sorted(C[j],key=str);val=[{} for _ in P_]
            for n,p in enumerate(P_):
                for z in C[j][p]:val[n].setdefault(json.dumps(ev(z,A,S)),z)
            for r in range(max([len(v) for v in val] or [1])):
                pick_=[list(v.items())[min(r,len(v)-1)] for v in val];o=json.dumps([p for p,_ in pick_])+str(P_)
                if o not in got:got[o]=(x,j,min(lv[j-1],d*F[f]),{p:q[1] for p,q in zip(P_,pick_)})
        WT+=list(got.values())
    rng.shuffle(WT);NW[w]=len(WT);WT=WT[:MAXW]
    for _t in range(K*4+len(WT)):
        if _t>=len(WT) and len(out)>=len(WT)*0+K+NOK.get(w,0):break
        ex=None;bx=M['B0']
        if _t<len(WT):
            x,j,c,ct=WT[_t][:4]
            if x is None:ex=None
            else:ex=(x[0],x[1],c,ct)
            bx=WT[_t][4] if len(WT[_t])>4 else M['fit'](x[6](j))
        elif X and not(M['b0'] and rng.random()<.25):
            f,d,lv,C,lo,m,D=rng.choice(X);j=rng.randint(max(lo,1),m);c=lv[j-1] if j>=len(lv) or rng.random()<.5 else (lv[j]+1e-6)
            if QF and rng.random()<.8:      # đối nghịch: chọn ngoại lệ bắn được vào đúng một đơn vị phản thực
                q=rng.choice(QF)[0];R_=[(x,max(sum(v>=x[1]*q[x[0]] for v in x[2]),x[4])) for x in X if x[0] in q];R_=[z for z in R_ if 1<=z[1]<=z[0][5]]
                if R_:(f,d,lv,C,lo,m,D),j=rng.choice(R_);c=min(lv[j-1],d*q[f])
            bx=M['fit'](D(j))
            ex=(f,d,c,{p:rng.choice(sorted(C[j][p],key=str)) for p in C[j]})
        if bx is None:continue
        th={}
        for g,(lo,hi) in M['PB'].items():
            l,h=bx.get(g,(-INF,INF));n=hi;r=rng.random();v=n if l<n<=h and r<.5 else (h if h<INF and (r<.75 or l==-INF) else l+1e-6 if l>-INF else n);th[g]=(v-1e-7,v)
        kk=str((sorted(th.items(),key=str),ex and (ex[0],ex[1],ex[2],sorted(ex[3].items(),key=str))))
        if kk in seen:continue
        seen.add(kk);h=(th,ex);ok=1
        for e,s,ids,tr,NU in nomU:
            if any(eff(x)!=t for x,t in zip(unitw(G,ns,e,s,h,NU,tab),tr)):ok=0;break
        if ok:
            out.append(h)
            if _t<len(WT):NOK[w]=NOK.get(w,0)+1
    return out
def unitw(G,ns,e,s,h,NU,tab):
    W=outs(G,ns,e,s,h[0],1)[0][1]
    if W is None:return [[['?','?','?',0]]]*len(NU)
    R=[]
    for u,n in zip(units(s,e,W,tab),NU):
        x=h[1]
        if x and feats(n[1]).get(x[0]) is not None and x[1]*feats(n[1])[x[0]]>=x[2]:R.append([unpat(p,e,u[0])+[ev(z,n[1],n[2])] for p,z in x[3].items()])
        else:R.append(u[3])
    return R
def sim(G,ns,s0,E,sk,hh,M,tab,O,foot):
    s=copy.deepcopy(s0);pre=copy.deepcopy(s0)
    for e in E:
        w=e['writer']
        if e['id'] not in sk_(sk):
            if w in('user','agent'):i=e['input'];put(s,[[i['table'],i['id'],i['field'],i['value']]])
            else:
                fix=[];top=set();div={};U0=units(s,e,[],tab.get(w))
                for n,(k,_,_,_) in enumerate(U0):
                    r=rb(s,e,k)
                    if json.dumps(TOP) in r:top|={(p,k) for p in foot[w]}
                    elif O.get((e['id'],k),(0,))[0]==r:fix+=O[e['id'],k][1]
                    elif w not in hh:top|={(p,k) for p in foot[w]}
                    else:div[n]=k
                new=[]
                if div:
                    ss={t:{i:{f:(pre.get(t,{}).get(i,{}).get(f) if v==TOP else v) for f,v in r.items()} for i,r in q.items()} for t,q in s.items()}
                    NU=units(ss,e,outs(G,ns,e,ss,M[w]['PB'],1)[0][1] or [],tab.get(w));RW=unitw(G,ns,e,ss,hh[w],NU,tab.get(w));[QFS.setdefault(w,{}).setdefault(json.dumps([NU[n][1],NU[n][2],shp(e,NU[n][0],NU[n][3])],sort_keys=True),(feats(NU[n][1]),NU[n][1],NU[n][2],e,copy.deepcopy(ss),NU[n][0])) for n in div]
                    for n,k in div.items():
                        F=feats(NU[n][1])
                        if any(x[4]==0 and x[0] in F and x[2] and x[1]*F[x[0]]>x[2][0] for x in M[w]['X']):top|={(p,k) for p in foot[w]}
                        elif any(q[0]=='?' or q[3] is None for q in RW[n]):top|={(p,k) for p in foot[w]}
                        else:new+=RW[n]
                put(s,fix+new+[unpat(p,e,k)+[TOP] for p,k in top])
        put(pre,e['writes'])
    return s
sk_=lambda x:x
QFS={};NW={};NOK={};MAXW=400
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
        rng=random.Random(j['seed_']);H_={}
        for w in M:
            if M[w]['ok']:
                c=concretes(G,ns,w,M[w],logs,tab.get(w),3000,j['K'],rng)
                if c:H_[w]=c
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
        sk={e['id'] for e in E if e['writer']=='agent'};Y=[];t0=time.time();QFS.clear();NW.clear()
        for lap in range(2):       # vòng 1 tìm đơn vị phản thực, vòng 2 lấy mẫu nhắm vào chúng, lặp một lần nữa
            for n in range(8 if lap==0 else 25):
                if H_:sim(G,ns,j['s0'],E,sk,{w:rng.choice(c) for w,c in H_.items()},M,tab,O5,foot)
            NOK.clear()
            for w in H_:
                c=concretes(G,ns,w,M[w],logs,tab.get(w),3000,j['K'],rng,list(QFS.get(w,{}).values()))
                H_[w]=c or H_[w]
        # mỗi nhân chứng đi trong một thế giới: các bên khác lấy cơ chế ngẫu nhiên; rồi thêm K thế giới ngẫu nhiên
        WL=[{w:h} for w in H_ for h in H_[w][:NOK.get(w,0)]]+[{} for _ in range(j['K'])]
        for z in WL:
            hh={w:rng.choice(c) for w,c in H_.items()}|z;q=fl(sim(G,ns,j['s0'],E,sk,hh,M,tab,O5,foot));Y.append([[*k,q.get(k,'∅')] for k in set(q)|set(kc) if not same(q.get(k,'∅'),kc.get(k,'∅'))])
        # f5c + thời điểm bù theo thành phần
        n0=ag[0][0];pick={}
        for t in [x for x in range(n0,N) if x==n0 or x>ag[-1][0] and E[x-1]['writer']!='user']+[N]:
            try:C=fl(states([(a,max(n,t) if t>n0 else n) for n,a in ag],'f5b')[0])
            except Over:continue
            K=set(C)|set(kc);B={fd(k) for k in K if C.get(k,'∅')==TOP}
            for k in K:
                g=fd(k)
                if g not in B and pick.setdefault(g,(t,))[0]==t:pick[g]+=((*k,C.get(k,'∅')),) if not same(C.get(k,'∅'),kc.get(k,'∅')) else ()
        print(json.dumps(dict(Y=Y,comp=[[list(k),list(fd(k))] for k in list(par)],pick=[[list(g),p[0],[list(x) for x in p[1:]]] for g,p in pick.items()],nh={w:[len(c),NW.get(w),NOK.get(w,0)] for w,c in H_.items()},ms=round(1000*(time.time()-t0)))),flush=True)
main7()
